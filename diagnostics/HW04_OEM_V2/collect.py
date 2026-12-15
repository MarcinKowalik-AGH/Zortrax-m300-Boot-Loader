#!/usr/bin/env python3
"""HW04 UART read-only audit. No arbitrary addresses or boot/flash/reset commands."""
import argparse, datetime, hashlib, json, os, re, struct, sys, time, zipfile, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
READY=b'HW04AUDIT/0.1.0 READY'
FIXED={'SIZE':2,'UID':12,'OPTIONS':16,'BOOT':32768,'DATA':8192,'TOP':8192}
HEX8=re.compile(rb'[0-9A-F]{8}')
def sha(b):return hashlib.sha256(b).hexdigest()
def decode_frame(line,off,n):
    fields=line.split(b' ')
    if len(fields)!=4 or fields[0]!=b'D' or not HEX8.fullmatch(fields[1]) or not HEX8.fullmatch(fields[2]):
        raise ValueError('Malformed frame header')
    if int(fields[1],16)!=off:raise ValueError('Frame offset mismatch')
    if len(fields[3])!=2*n or not re.fullmatch(rb'[0-9A-F]+',fields[3]):raise ValueError('Frame payload length/encoding mismatch')
    data=bytes.fromhex(fields[3].decode('ascii'))
    if zlib.crc32(data)&0xffffffff!=int(fields[2],16):raise ValueError('Frame CRC32 mismatch')
    return data

class Link:
    def __init__(self,serial,raw,log):
        self.serial=serial;self.raw=raw;self.log=log;self.buf=bytearray();self.identified=False
    def line(self,deadline):
        while time.monotonic()<deadline:
            pos=self.buf.find(b'\n')
            if pos>=0:
                if pos>1024:raise ValueError('Oversized line')
                line=bytes(self.buf[:pos]).rstrip(b'\r');del self.buf[:pos+1]
                self.log.write('RX '+repr(line)+'\n');self.log.flush()
                return line
            if len(self.buf)>1024:raise ValueError('Unbounded UART line')
            b=self.serial.read(max(1,min(4096,getattr(self.serial,'in_waiting',0))))
            if b:self.raw.write(b);self.raw.flush();self.buf.extend(b)
        raise TimeoutError('No complete line before timeout')
    def identify(self,seconds):
        # Passive only until exact identity; ignore/log unrelated lines.
        deadline=time.monotonic()+seconds
        while time.monotonic()<deadline:
            if self.line(deadline)==READY:self.identified=True;return
        raise TimeoutError('Diagnostic banner not seen')
    def send(self,s):
        if not self.identified:raise RuntimeError('No exact diagnostic identity')
        if s!='INFO' and s not in {'READ '+k for k in [*FIXED,'FLASH']}:raise ValueError('Forbidden command')
        self.log.write('TX '+s+'\n');self.log.flush()
        for b in (s+'\n').encode():
            if self.serial.write(bytes([b]))!=1:raise OSError('Partial UART TX')
            self.serial.flush();time.sleep(.002)
    def response(self,seconds=15):
        deadline=time.monotonic()+seconds
        while True:
            l=self.line(deadline)
            if l!=READY:return l
    def finish(self):
        if self.line(time.monotonic()+15)!=READY:raise ValueError('Missing end READY')
    def info(self):
        self.send('INFO');l=self.response()
        p=l.split(b' ')
        if len(p)!=5 or p[0]!=b'INFO' or any(not HEX8.fullmatch(v) for v in p[1:]):raise ValueError('Bad INFO')
        cp,dev,kib,obr=(int(v,16) for v in p[1:]);self.finish()
        if cp&0xff0ffff0!=0x410fc230 or dev not in (0,0x414,0x430) or kib not in (256,512):raise ValueError('Unsupported MCU/size')
        return {'cpuid':cp,'dev_id':dev,'size_kib':kib,'flash_obr':obr}
    def read(self,kind,n,path):
        if kind!='FLASH' and FIXED.get(kind)!=n:raise ValueError('Invalid fixed range')
        if kind=='FLASH' and n not in (262144,524288):raise ValueError('Invalid flash capacity')
        self.send('READ '+kind)
        expected=lambda prefix:f'{prefix} {kind} {n:08X}'.encode()
        if self.response()!=expected('BEGIN'):raise ValueError('Wrong BEGIN range')
        tmp=path.with_suffix('.partial')
        with tmp.open('xb') as f:
            for off in range(0,n,128):
                l=self.line(time.monotonic()+20)
                f.write(decode_frame(l,off,min(128,n-off)))
                if off%32768==0:print(f'{path.name}: {off}/{n}',flush=True)
            if self.line(time.monotonic()+20)!=expected('END'):raise ValueError('Wrong END range')
            self.finish()
        tmp.rename(path)

def verify_pairs(out,manifest,info):
    b={}
    for k in [*FIXED,'FLASH']:
        a=(out/f'{k}_A.bin').read_bytes();z=(out/f'{k}_B.bin').read_bytes()
        n=info['size_kib']*1024 if k=='FLASH' else FIXED[k]
        if len(a)!=n or a!=z:raise ValueError('A/B mismatch or wrong size: '+k)
        b[k]=a
    f=b['FLASH'];size=int.from_bytes(b['SIZE'],'little')
    if size!=info['size_kib'] or b['UID'] in (bytes(12),b'\xff'*12):raise ValueError('Size/UID invalid')
    if (b['BOOT'],b['DATA'],b['TOP'])!=(f[:32768],f[0x3e000:0x40000],f[-8192:]):raise ValueError('Region/full overlap mismatch')
    if sha(f[0x8000:0x8000+manifest['application_bytes']])!=manifest['application_sha256']:raise ValueError('Installed diagnostic executable hash mismatch')
    if sha(f[0x8000:0x8000+manifest['signed_payload_bytes']])!=manifest['signed_payload_sha256']:raise ValueError('Signed application payload hash mismatch')
    msp,reset=struct.unpack_from('<II',b['BOOT'])
    if not (0x20000000<=msp<=0x20010000 and 0x08000000<=reset-1<0x08008000 and reset&1):raise ValueError('Unrecognized BOOT vector: preserve captures for review')
    # For 512 KiB the conventional M300 factory region is still only a hypothesis; retain the physical top too.
    for n,start in [('NVM_A',0x3e800),('NVM_B',0x3f000),('FACTORY',0x3f800)]:
        (out/(n+'.bin')).write_bytes(f[start:start+2048])
    return {'status':f'PASS_HW04_FULL_AUDIT_{size}K_X2','flash_bytes':len(f),'boot_sha256':sha(b['BOOT']),'flash_sha256':sha(f),'data_sha256':sha(b['DATA']),'physical_top_sha256':sha(b['TOP']),'scope':'post OEM diagnostic application update, not pristine original stock; source boot not yet qualified'}

def capture(args):
    import serial
    root=args.out.resolve()
    if root.exists():raise ValueError('Output already exists; choose a new path')
    root.mkdir(mode=0o700,parents=True,exist_ok=False)
    report={'kit':'HW04_OEM_V2_UART_AUDIT_0.1.0','status':'FAIL_OR_INCOMPLETE','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'port':args.port}
    err=None
    try:
        manifest=json.loads((ROOT/'MANIFEST.json').read_text())
        if sha((ROOT/'Update.bin').read_bytes())!=manifest['update_sha256']:raise ValueError('Update.bin hash mismatch')
        with (root/'UART_RX.raw').open('wb') as raw, (root/'UART.log').open('w',encoding='utf-8') as log:
            # No flow control, GPIO UART; do not wire RTS/DTR/BOOT0/NRST.
            with serial.Serial(args.port,250000,bytesize=8,parity='N',stopbits=1,timeout=.1,write_timeout=2,xonxoff=False,rtscts=False,dsrdtr=False,exclusive=True) as s:
                link=Link(s,raw,log);print('UART open; waiting passively for '+READY.decode(),flush=True)
                link.identify(args.wait_seconds);print('PASS_HW04_DIAGNOSTIC_BANNER',flush=True)
                if args.probe_only:report['status']='PASS_HW04_DIAGNOSTIC_BANNER'
                else:
                    info=link.info();report['info']=info
                    for k in ('SIZE','UID','OPTIONS'):
                        for a in 'AB':link.read(k,FIXED[k],root/f'{k}_{a}.bin')
                    for a in 'AB':
                        if int.from_bytes((root/f'SIZE_{a}.bin').read_bytes(),'little')!=info['size_kib']:raise ValueError('SIZE mismatch before full read')
                    for k in ('BOOT','DATA','TOP','FLASH'):
                        for a in 'AB':link.read(k,info['size_kib']*1024 if k=='FLASH' else FIXED[k],root/f'{k}_{a}.bin')
                    if link.info()!=info:raise ValueError('MCU INFO changed during capture')
                    report.update(verify_pairs(root,manifest,info))
    except (Exception,KeyboardInterrupt) as e:
        err=e;report['error']=str(e) or type(e).__name__
    (root/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    files=sorted(p for p in root.iterdir() if p.is_file() and p.name!='SHA256SUMS.txt')
    (root/'SHA256SUMS.txt').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in files))
    archive=root.with_name(root.name+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(root.iterdir()):
            if p.is_file():z.write(p,root.name+'/'+p.name)
    os.chmod(archive,0o600)
    print(report['status'],archive,flush=True)
    if err:print('STOP:',report['error'],file=sys.stderr);return 1
    return 0

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',required=True);p.add_argument('--out',required=True,type=Path);p.add_argument('--wait-seconds',type=int,default=90);p.add_argument('--probe-only',action='store_true');a=p.parse_args()
    try:
        if not 1<=a.wait_seconds<=300:raise ValueError('Wait must be 1..300 seconds')
        return capture(a)
    except (OSError,ValueError) as e:print('STOP:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
