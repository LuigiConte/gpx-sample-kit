#!/usr/bin/env python3
"""Validate and create a deterministic source/data release. No git or network operation."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--python', default=sys.executable, help='Python interpreter with the example requirements installed')
args = parser.parse_args()
subprocess.run([sys.executable, str(ROOT/'scripts/test_examples.py'), '--python', args.python], cwd=ROOT, check=True)
for command in (['validate.py'],['build.py','--check'],['check_links.py']):
    subprocess.run([sys.executable,str(ROOT/'scripts'/command[0]),*command[1:]],check=True)
version=json.loads((ROOT/'manifest.json').read_text())['kit_version']
name='gpx-sample-kit-'+version
out=ROOT/'dist';out.mkdir(exist_ok=True)
archive=out/(name+'.zip')
allowed_dirs={'samples','scripts','gallery','assets','licenses','.github','examples'}
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and
             not any(part in {'__pycache__', 'node_modules', '.venv', '.cache'} for part in p.relative_to(ROOT).parts) and
             ((p.parent==ROOT and (p.suffix in {'.md','.json'} or p.name in {'LICENSE','.gitignore'}))
              or (p.relative_to(ROOT).parts[0] in allowed_dirs and p.suffix not in {'.pyc','.DS_Store'})))
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for path in files:
        info=zipfile.ZipInfo(name+'/'+str(path.relative_to(ROOT)),date_time=(2026,1,1,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.external_attr=0o100644 << 16
        z.writestr(info,path.read_bytes(),compresslevel=9)
checksum=hashlib.sha256(archive.read_bytes()).hexdigest()
(out/(name+'.zip.sha256')).write_text(checksum+'  '+archive.name+'\n')
print(f'Created {archive.name}: {len(files)} files, {archive.stat().st_size} bytes, SHA-256 {checksum}')
