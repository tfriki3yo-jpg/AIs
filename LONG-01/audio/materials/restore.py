"""Verify audio and join split WAVs. Python 3.8+; no dependencies."""
import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
files=json.loads((root/'manifest.json').read_text())
for name, item in files.items():
    dest=root/name
    if dest.exists():
        data=dest.read_bytes()
    else:
        data=b''.join((root/p).read_bytes() for p in item['sources'])
    if hashlib.sha256(data).hexdigest()!=item['sha256']:
        raise SystemExit('Checksum mismatch: '+name)
    if not dest.exists():
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open('xb') as f:
            f.write(data)
print('Verified',len(files),'files')
