import hashlib,importlib.util,io,json,struct,sys,tempfile,unittest,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import collect,prepare_cards
def sha(x):return hashlib.sha256(x).hexdigest()
class Kit(unittest.TestCase):
    def test_artifact(self):
        m=json.loads((ROOT/'MANIFEST.json').read_text());b=(ROOT/'Update.bin').read_bytes()
        self.assertEqual(len(b),m['update_bytes'])
        self.assertEqual(sha(b),m['update_sha256'])
        self.assertEqual(b[:13],b'ZRTXUPDT9.9.5')
        self.assertEqual(struct.unpack_from('<I',b,17)[0],len(b)-21)
        self.assertFalse(m['hardware_tested'])
    def test_recovery_header_and_hash(self):
        a=b'ZRTXUPDT9.9.5'+bytes(64);r=b'ZRTXUPDT1.3.0'+bytes(64)
        m={'update_bytes':len(a),'update_sha256':sha(a),'known_working_recovery_bytes':len(r),'known_working_recovery_sha256':sha(r)}
        prepare_cards.validate(m,a,r)
        for bad in (r[:-1],r[:-1]+b'x',a):
            with self.assertRaises(ValueError):prepare_cards.validate(m,a,bad)
    def test_frames(self):
        b=bytes(range(128));l=f'D 00000080 {zlib.crc32(b):08X} {b.hex().upper()}'.encode()
        self.assertEqual(collect.decode_frame(l,128,128),b)
        for wrong in (l[:-1],l.replace(b'00000080',b'00000081'),l[:-2]+b'FF',b'WRITE'):
            with self.assertRaises(ValueError):collect.decode_frame(wrong,128,128)
    def test_send_requires_banner_and_whitelist(self):
        class Fake:
            def write(self,b):raise AssertionError('No bytes may be sent')
        link=collect.Link(Fake(),io.BytesIO(),io.StringIO())
        with self.assertRaises(RuntimeError):link.send('INFO')
        link.identified=True
        for cmd in ('WRITE FLASH','READ 08000000','UNLOCK','ERASE','RESET','READ TOP 1234'):
            with self.assertRaises(ValueError):link.send(cmd)
    def make_capture(self,d,kib):
        f=bytearray(b'\xff'*(kib*1024));struct.pack_into('<II',f,0,0x20004000,0x08000101)
        app=b'fictional app bytes';payload=app+b'fictional verified tail'
        f[0x8000:0x8000+len(payload)]=payload
        files={'SIZE':kib.to_bytes(2,'little'),'UID':bytes(range(1,13)),'OPTIONS':bytes(range(16)),'BOOT':f[:32768],'DATA':f[0x3e000:0x40000],'TOP':f[-8192:],'FLASH':f}
        for k,b in files.items():
            for a in 'AB':(d/f'{k}_{a}.bin').write_bytes(b)
        return {'application_bytes':len(app),'application_sha256':sha(app),'signed_payload_bytes':len(payload),'signed_payload_sha256':sha(payload)}
    def test_full_and_overlap(self):
        for kib in (256,512):
            with tempfile.TemporaryDirectory() as td:
                d=Path(td);m=self.make_capture(d,kib)
                self.assertEqual(collect.verify_pairs(d,m,{'size_kib':kib})['status'],f'PASS_HW04_FULL_AUDIT_{kib}K_X2')
                p=d/'BOOT_B.bin';p.write_bytes(b'\0'+p.read_bytes()[1:])
                # first byte of MSP initially 0; flip a different byte instead
                b=bytearray(p.read_bytes());b[5]^=1;p.write_bytes(b)
                with self.assertRaises(ValueError):collect.verify_pairs(d,m,{'size_kib':kib})
    def test_reject_same_wrong_overlap_and_payload(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);m=self.make_capture(d,256)
            for a in 'AB':
                p=d/f'DATA_{a}.bin';p.write_bytes(b'\0'+p.read_bytes()[1:])
            with self.assertRaises(ValueError):collect.verify_pairs(d,m,{'size_kib':256})
            m=self.make_capture(d,256);m['signed_payload_sha256']='00'*32
            with self.assertRaises(ValueError):collect.verify_pairs(d,m,{'size_kib':256})
if __name__=='__main__':unittest.main()
