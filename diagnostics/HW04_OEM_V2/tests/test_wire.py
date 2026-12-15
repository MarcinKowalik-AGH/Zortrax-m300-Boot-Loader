import io,sys,tempfile,unittest,zlib
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import collect
class Device:
    def __init__(self,body):
        self.body=body;self.buf=bytearray(collect.READY+b'\n');self.cmd=bytearray();self.sent=[]
    @property
    def in_waiting(self):return min(23,len(self.buf))
    def read(self,n):
        b=bytes(self.buf[:n]);del self.buf[:n];return b
    def write(self,b):
        self.cmd.extend(b)
        if b==b'\n':
            c=self.cmd.decode().strip();self.cmd.clear();self.sent.append(c)
            if c=='INFO':self.buf.extend(b'INFO 411FC231 00000414 00000100 00000000\n')
            elif c=='READ FLASH':
                self.buf.extend(f'BEGIN FLASH {len(self.body):08X}\n'.encode())
                for off in range(0,len(self.body),128):
                    v=self.body[off:off+128]
                    self.buf.extend(f'D {off:08X} {zlib.crc32(v):08X} {v.hex().upper()}\n'.encode())
                self.buf.extend(f'END FLASH {len(self.body):08X}\n'.encode())
            else:raise AssertionError(c)
            self.buf.extend(collect.READY+b'\n')
        return len(b)
    def flush(self):pass
class Wire(unittest.TestCase):
    def test_fragmented_full_wire_capture_twice(self):
        data=bytes(range(256))*1024;s=Device(data)
        log=io.StringIO();raw=io.BytesIO()
        l=collect.Link(s,raw,log)
        with tempfile.TemporaryDirectory() as td,patch.object(collect.time,'sleep'):
            d=Path(td);l.identify(1);self.assertEqual(l.info()['size_kib'],256)
            for x in 'AB':l.read('FLASH',262144,d/f'FLASH_{x}.bin')
            self.assertEqual((d/'FLASH_A.bin').read_bytes(),data)
            self.assertEqual((d/'FLASH_B.bin').read_bytes(),data)
            self.assertEqual(s.sent,['INFO','READ FLASH','READ FLASH'])
            self.assertEqual(raw.getvalue().count(b'BEGIN FLASH'),2)
    def test_passive_wrong_banner_no_transmission(self):
        s=Device(b'');s.buf=bytearray(b'Zortrax bootloader v2\n')
        l=collect.Link(s,io.BytesIO(),io.StringIO())
        with self.assertRaises(TimeoutError):l.identify(.005)
        self.assertEqual(s.sent,[])
        with self.assertRaises(RuntimeError):l.send('INFO')
if __name__=='__main__':unittest.main()
