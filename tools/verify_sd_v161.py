#!/usr/bin/env python3
"""Read-only card/backup verifier. No serial, ST-Link, deletion or writes."""
from __future__ import annotations
import argparse,hashlib,json,struct,sys,zlib
from pathlib import Path
# The package manifest and source hashes are fixed; unit identity is checked between A/B, not against a reference printer.
CARD_MANIFEST = {'01_SD_FACTORY_OEMV3': {'M3FLASH.BIN': {'bytes': 262144, 'sha256': 'b9b8561490d31103a2783ddcbf67ffcb6aa02b1aa71a9800aad615aeb20c8c55'}, 'M3INFO.BIN': {'bytes': 1024, 'sha256': 'e75809e0d15667ce44e6aa5c64689a4917b245eb0920094ff0b017dc0612a17a'}, 'RESTORE.BIN': {'bytes': 146496, 'sha256': '350d7f9235dedc813ea3d005d51a24f5b0e56a74465a6e14d728e5e4e3d15916'}, 'Update.bin': {'bytes': 102613, 'sha256': '90b0ae7e6f4c414f000cad83ac1de904474ef260ec8bd3ae71ea16d9029d9593'}, 'ZBACK2.BIN': {'bytes': 262144, 'sha256': 'b9b8561490d31103a2783ddcbf67ffcb6aa02b1aa71a9800aad615aeb20c8c55'}, 'ZINFO2.DAT': {'bytes': 1024, 'sha256': 'e75809e0d15667ce44e6aa5c64689a4917b245eb0920094ff0b017dc0612a17a'}}, '02_SD_UPGRADE_M300BOOT': {'M300APP.M3B': {'bytes': 102600, 'sha256': '6a0708b407672da0610f84906f0e082189a9d97027bf0816c59d1bc8e99a9345'}, 'M3FLASH.BIN': {'bytes': 262144, 'sha256': 'b9b8561490d31103a2783ddcbf67ffcb6aa02b1aa71a9800aad615aeb20c8c55'}, 'M3INFO.BIN': {'bytes': 1024, 'sha256': 'e75809e0d15667ce44e6aa5c64689a4917b245eb0920094ff0b017dc0612a17a'}, 'RESTORE.BIN': {'bytes': 146496, 'sha256': '350d7f9235dedc813ea3d005d51a24f5b0e56a74465a6e14d728e5e4e3d15916'}, 'ZBACK2.BIN': {'bytes': 262144, 'sha256': 'b9b8561490d31103a2783ddcbf67ffcb6aa02b1aa71a9800aad615aeb20c8c55'}, 'ZINFO2.DAT': {'bytes': 1024, 'sha256': 'e75809e0d15667ce44e6aa5c64689a4917b245eb0920094ff0b017dc0612a17a'}}}
BOOT_ALLOWLIST = [{'version': '1.0-rc1', 'stage_sha256': 'c069d7f77a791b061188319a13a3ae4a902493bfbb161bdfd133a29d6209c9a7', 'assets_sha256': '207e936e8ec128804a62270599e59c10b4cc219e25b9898e806dd70302f69f36', 'source_archive': 'M300Boot_v1.0-rc1_KOMPLET_2026-10-27.zip', 'source_archive_sha256': 'be63cc7f68bc2c3eae58e1ef28f485125084c2a0cfff7794c8a6ff4e825b7558'}, {'version': '1.0-rc2', 'stage_sha256': 'd499c24cb17103957bd4451e65319b2487014d7a532c9b3b4d597870ad698624', 'assets_sha256': 'e8ee4a4e59c3b3b1665d2278de287cd6710c135c288270cbe4524f5f721e4d47', 'source_archive': 'M300Boot_v1.0-rc2_KOMPLET_2026-10-27.zip', 'source_archive_sha256': '5f751e463e262e74a195708c749f6adf6082af40a97df11d419a6b1f3eb60bed'}, {'version': '1.0-rc3', 'stage_sha256': 'de33ad5b02eada3c61743a2b3582615091d47ba45d2db322ed5ec5f9b2d46e87', 'assets_sha256': '1b7386fc8d23205ffb211a5e812b6d05d6fd5dee93d8a8fbb9ad9ea725face7e', 'source_archive': 'M300Boot_v1.0-rc3_KOMPLET_2026-10-28.zip', 'source_archive_sha256': '61df4e7f119a331624f9aa6cc4e52c4b479bd4004345673479a8af58d1517e08'}, {'version': '1.1', 'stage_sha256': 'f475e62a3941a8e4d0f0f78b376b2f55c5dd3196033fb5f1e40089bd9b3dd74e', 'assets_sha256': 'c12148a90fc69a3dc2dae133962dbd9abca0f23547adada53a685ef4339917c1', 'source': 'Built from included source/build/FULL'}, {'version': '1.1-u1', 'stage_sha256': '17f3f12162b5054534d42a2a3d305bd1a06773f1e72954b9c437f7b9893d70ec', 'assets_sha256': '53d5470c416c97bafbeba5d09333e1f9fed7910c9097f05e8a07c270a31f30ce', 'source': 'UARTFIX target built from included source/build/FULL'}, {'version': '1.2', 'stage_sha256': '8a77c5917b8a4b9e27298da01d0d5f93563622a41344282bf0b07c659c37244d', 'assets_sha256': '8774a7cfb12f9ae3ca6513c853138ec935d1ecb4586ba45a28b09563399a87f0', 'source': 'M300Boot 1.3 target built from included source/build/FULL'}, {'version': '1.2.1', 'stage_sha256': '231946727aa5aa69243a2fdbf50906963cc3d4c35446956ea0a23be9efbb241c', 'assets_sha256': '4d61b5f81cb15dc705754ae350cf7d6c341ca4f5e339648b7609f1eb01204de9', 'source': 'M300Boot 1.3 target built from included source/build/FULL'}, {'version': '1.3', 'stage_sha256': '8e9031a01d876b28bd25780d3bbacff6b40d1cbec2bc6b570aafc744e302c2ab', 'assets_sha256': 'ec07dde4b1f4c8e5923b993f8cba49828526cfd0694ab74969b9233460e4dc91', 'bootwait_journal': True, 'source': 'M300Boot 1.3 target built from included source/build/FULL'}, {'version': '1.3.1', 'stage_sha256': '26dbb8bb63bb30f77b8cff8f506d9a612b0dc69abd41f86ef4e25b0eb7fd02f5', 'assets_sha256': '9cfd25014c85cf9f0b7d9099efc33c69355558f3a63ab12c807c2aeb89ae1d6e', 'bootwait_journal': True, 'source': 'M300Boot 1.3 target built from included source/build/FULL'}, {'version': '1.4', 'stage_sha256': 'faa278235c20a7507d8d1d2306d1208ed89d2fa0fab6de6f273da7f9b3dbf598', 'assets_sha256': '9519fb00f591d62383c5e5faea71e923ff5ea071dae89116916b2ee7b6cd9c5c', 'bootwait_journal': True, 'source': 'M300Boot 1.4 target built from included source/build/FULL'}, {'version': '1.4.1', 'stage_sha256': 'c4dbbc6a1bc013aaa4c7bc1a0f05f50b1d6b4e133c9b4eae5456f7c0dfe81bc6', 'assets_sha256': '4bd51e13ed757b5bfad9e0e6b9e8d7dc272557d9dbe6d2f0408d99e41453967d', 'bootwait_journal': True, 'source': 'M300Boot 1.4.1 target built from included source/build/FULL'}, {'version': '1.5', 'stage_sha256': '2dd2b0c101b2b2aa6860d965d2c667a7e086fb1a2f31a693bd28916ac2dfb2b5', 'assets_sha256': 'bf9936ff0575c3bbad0f555f356a201cf5cc2b825db80fc0a6d26a724ca5eec8', 'bootwait_journal': True, 'source': 'M300Boot 1.5 target built from included source/build/FULL'}, {'version': '1.6', 'stage_sha256': 'f5a81d8371bdfc7660caa8415c9d8248a3de37a2d2646ee67e049d1d1400f7c7', 'assets_sha256': 'ff3da428d981a1676a2a213c3d28d2053cb5a463ec2f5d78f851a2c2ec3f5608', 'bootwait_journal': True}]
PREFIX_SHA = '710e50741e1aac5e6338c29bb49e06b452d72053ea78e4267d839863891d58b6'
OEM_SHA = 'dcc69ce6ad7d4ca46ba9363239f1f39863559e286fa3e53abfeb5eb47c82de3a'

def sha(b):return hashlib.sha256(b).hexdigest()
def read(directory:Path,name:str,size:int)->bytes:
 p=directory/name
 if not p.is_file() or p.is_symlink():raise ValueError('Brak zwyklego pliku: '+str(p))
 if p.stat().st_size!=size:raise ValueError('Nieprawidlowy rozmiar: '+name)
 return p.read_bytes()
def verify_card(directory:Path,route:str)->dict:
 key={'factory':'01_SD_FACTORY_OEMV3','upgrade':'02_SD_UPGRADE_M300BOOT'}[route]
 wrong='M300APP.M3B' if route=='factory' else 'Update.bin'
 if (directory/wrong).exists():raise ValueError('Pomieszane sciezki: usun z karty niewlasciwy plik '+wrong+' po zachowaniu jego kopii. Ten skrypt niczego nie usuwa.')
 for name,m in CARD_MANIFEST[key].items():
  b=read(directory,name,m['bytes'])
  if sha(b)!=m['sha256']:raise ValueError('SHA-256 inny niz swiezy zestaw: '+name+'. Dla zapisanych kopii uzyj --backups, nie zastepuj ich szablonami.')
 return {'status':'PASS_SD_V161_CARD_FILES','route':route,'files':6,'fat_cluster_separation':'Not checked by host file API; checked by actual installer before writes.'}
def verify_backups(directory:Path)->dict:
 snapshots=[];infos=[]
 for fn,info in [('M3FLASH.BIN','M3INFO.BIN'),('ZBACK2.BIN','ZINFO2.DAT')]:
  b=read(directory,fn,262144);i=read(directory,info,1024)
  if i[:8]!=b'M3BACK01' or struct.unpack_from('<III',i,8)!=(0x10001,262144,0x08000000):raise ValueError('Nieprawidlowy naglowek '+info)
  if zlib.crc32(i[:1020])!=int.from_bytes(i[1020:],'little'):raise ValueError('Nieprawidlowe CRC '+info)
  if i[32:64]!=hashlib.sha256(b).digest():raise ValueError('Nieprawidlowy hash kopii '+fn)
  if int.from_bytes(i[64:66],'little')!=256:raise ValueError('Nieprawidlowa pojemnosc')
  if i[20:32] in (bytes(12),bytes([255])*12):raise ValueError('Missing/erased UID')
  if struct.unpack_from('<I',b,0x3f818)[0]!=0xaabb0401 or struct.unpack_from('<I',b,0x3f848)[0]!=0xaabb0103 or b[0x3f84c] not in (0xe4,0xe5):raise ValueError('Unknown factory profile')
  if sha(b[:4096])!=PREFIX_SHA:raise ValueError('Niezgodny chroniony poczatek OEM')
  snapshots.append(b);infos.append(i)
 if snapshots[0]!=snapshots[1] or infos[0]!=infos[1]:raise ValueError('Kopie A/B roznia sie')
 b=snapshots[0];source='UNKNOWN'
 if sha(b[:32768])==OEM_SHA:source='OEM_V3'
 else:
  for v in BOOT_ALLOWLIST:
   if sha(b[0x1000:0x8000])==v['stage_sha256'] and sha(b[0x3a000:0x3d000])==v['assets_sha256']:source=v['version'];break
 if source=='UNKNOWN':raise ValueError('Nieznany bootloader w kopii')
 return {'status':'PASS_SD_V161_BACKUPS_X2','flash_bytes_each':262144,'flash_sha256':sha(b),'source_boot':source,'hardware_revision':b[0x3f84c]-0xe0,'options_sha256':sha(infos[0][592:608]),'uid_sha256':sha(infos[0][20:32]),'scope':'Snapshot AFTER installing intermediary, BEFORE replacing boot; not pre-update stock. No restore-to-MCU test.'}
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
 g.add_argument('--card',type=Path);g.add_argument('--backups',type=Path);p.add_argument('--route',choices=['factory','upgrade'],default='upgrade');a=p.parse_args(argv)
 try:
  result=verify_card(a.card,a.route) if a.card else verify_backups(a.backups)
  print(json.dumps(result,ensure_ascii=False,indent=2));return 0
 except (ValueError,OSError) as e:print('FAIL:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
