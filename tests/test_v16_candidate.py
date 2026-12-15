"""Public v1.6 regression with synthetic factory/UID; no personal dumps/devices."""
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import verify_sd_v16 as sd
import check_backup_profile_v16 as profile
import stlink_preflight_v16 as st
FW=ROOT/'firmware/v1.6'
def stock(rev):
    b=bytearray(b'\xff'*262144)
    b[:32768]=(ROOT/'firmware/original/OEM_BOOT_V3.bin').read_bytes()
    with zipfile.ZipFile(FW/'M300Boot_v1.6_SD_FACTORY_OEMV3.zip') as z:
        app=z.read('RESTORE.BIN')[64:]
    b[0x8000:0x8000+len(app)]=app
    struct.pack_into('<I',b,0x3f818,0xaabb0401)
    b[0x3f81c:0x3f820]=bytes([23,45,67,89])
    struct.pack_into('<I',b,0x3f848,0xaabb0103)
    b[0x3f84c]=rev
    b[0x3e800]=0x71 # synthetic retained NVM
    return bytes(b)
def info(b,uid,options):
    i=bytearray(1024)
    i[:8]=b'M3BACK01'
    struct.pack_into('<III',i,8,0x10001,262144,0x08000000)
    i[20:32]=uid
    i[32:64]=hashlib.sha256(b).digest()
    i[64:66]=b'\0\1'
    i[592:608]=options
    struct.pack_into('<I',i,1020,zlib.crc32(i[:1020]))
    return bytes(i)
def paired(d,b,uid,other=None):
    v=info(b,uid,st.OPTIONS_RDP0)
    for n,x in [('M3FLASH.BIN',b),('ZBACK2.BIN',b),('M3INFO.BIN',v),
                ('ZINFO2.DAT',v if other is None else info(b,other,st.OPTIONS_RDP0))]:
        (d/n).write_bytes(x)
class Candidate(unittest.TestCase):
    def test_artifacts(self):
        manifest=json.loads((FW/'RELEASE_MANIFEST.json').read_text())
        self.assertFalse(manifest['hardware_tested'])
        for a in manifest['assets']:
            b=(FW/a['name']).read_bytes()
            self.assertEqual(len(b),a['bytes'])
            self.assertEqual(hashlib.sha256(b).hexdigest(),a['sha256'])
        for mode,filename in [('factory','SD_FACTORY_OEMV3'),('upgrade','SD_UPGRADE')]:
            with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(FW/('M300Boot_v1.6_'+filename+'.zip')) as z:
                self.assertEqual(len(z.namelist()),6);z.extractall(td)
                self.assertEqual(sd.verify_card(Path(td),mode)['status'],'PASS_SD_V16_CARD_FILES')
                with self.assertRaises(ValueError):sd.verify_backups(Path(td))
        with zipfile.ZipFile(FW/'M300Boot_v1.6_SD_UPGRADE.zip') as z:
            m3b=z.read('M300APP.M3B')
            self.assertEqual(m3b[:8],b'M3BOOT1\0')
            self.assertEqual(m3b[32:64],hashlib.sha256(m3b[64:]).digest())
            self.assertIn(b'M300INSTALL 1.6',m3b)
            self.assertIn(b'SD installer 1.6',m3b)
    def test_multiple_units(self):
        for rev in (0xe4,0xe5):
            for uid in (bytes(range(1,13)),bytes(range(50,62))):
                with self.subTest(rev=rev,uid=uid):
                    with tempfile.TemporaryDirectory() as td:
                        d=Path(td);paired(d,stock(rev),uid)
                        r=sd.verify_backups(d)
                        self.assertEqual(r['hardware_revision'],rev-0xe0)
                        self.assertEqual(profile.inspect(profile.load(d))['status'],'PASS_V16_OFFLINE_SOURCE_PROFILE')
    def test_refusals(self):
        uid=bytes(range(1,13))
        for rev,wrong in [(0xe6,False),(0xe5,True)]:
            with tempfile.TemporaryDirectory() as td:
                b=bytearray(stock(rev))
                if wrong:b[17]^=1
                d=Path(td);paired(d,bytes(b),uid)
                with self.assertRaises(ValueError):sd.verify_backups(d)
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);paired(d,stock(0xe4),uid,bytes(range(42,54)))
            with self.assertRaises(ValueError):sd.verify_backups(d)
    def test_stlink_offline_diff(self):
        with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(FW/'M300Boot_v1.6_STLINK.zip') as z:
            z.extractall(td);p=Path(td)/'03_TARGET_FULL'
            uid=bytes(range(1,13))
            for rev in (0xe4,0xe5):
                b=stock(rev)
                out,plan=st.construct(b,b,uid,st.OPTIONS_RDP0,p)
                self.assertEqual(out[:4096],b[:4096])
                self.assertEqual(out[0x8000:0x3a000],b[0x8000:0x3a000])
                self.assertEqual(out[0x3d000:],b[0x3d000:])
                self.assertEqual(st.verify(plan,b,out,uid,st.OPTIONS_RDP0,p)['status'],'PASS_STLINK_READBACK_ALL_256K')
                with self.assertRaises(ValueError):st.verify(plan,b,out,bytes(range(20,32)),st.OPTIONS_RDP0,p)
                with self.assertRaises(ValueError):st.construct(b,b,uid,b'\xff'*16,p)
if __name__=='__main__':unittest.main()
