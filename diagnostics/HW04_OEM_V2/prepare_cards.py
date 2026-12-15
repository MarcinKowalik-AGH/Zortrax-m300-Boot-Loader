#!/usr/bin/env python3
"""Offline only: verify Nikita's previously working OEM rollback and stage separate card trees."""
import argparse, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def sha(b): return hashlib.sha256(b).hexdigest()

def validate(m, diagnostic, recovery):
    if (len(diagnostic), sha(diagnostic), diagnostic[:13]) != (
        m['update_bytes'], m['update_sha256'], b'ZRTXUPDT9.9.5'):
        raise ValueError('Diagnostic Update.bin is not the pinned candidate')
    if (len(recovery), sha(recovery), recovery[:13]) != (
        m['known_working_recovery_bytes'], m['known_working_recovery_sha256'], b'ZRTXUPDT1.3.0'):
        raise ValueError('Not the exact previously working HW04 OEM recovery image; STOP and contact maintainer')

def prepare(recovery_path, out):
    if out.exists(): raise ValueError('Output exists; choose a fresh local directory')
    m=json.loads((ROOT/'MANIFEST.json').read_text())
    diag=(ROOT/'Update.bin').read_bytes(); recovery=recovery_path.read_bytes()
    validate(m,diag,recovery)
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,payload in [('01_DIAGNOSTIC_CARD',diag),('02_RECOVERY_CARD',recovery)]:
        d=out/name;d.mkdir(mode=0o700);(d/'Update.bin').write_bytes(payload)
        if (d/'Update.bin').read_bytes()!=payload:raise OSError('Stage file readback differs')
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(b)}  {n}/Update.bin\n' for n,b in [('01_DIAGNOSTIC_CARD',diag),('02_RECOVERY_CARD',recovery)]))
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--recovery',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    try:
        p=prepare(a.recovery,a.out);print('PASS_HW04_CARDS_STAGED',p)
        print('Copy each Update.bin to the root of its own labelled FAT32 SD card. No formatting or MCU access was performed.')
    except (ValueError,OSError,KeyError) as e: print('STOP:',e,file=sys.stderr);sys.exit(1)
