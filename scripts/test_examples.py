#!/usr/bin/env python3
"""Run both optional real-parser suites; missing dependencies fail, never silently skip."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--python', default=sys.executable, help='Python interpreter with pinned gpxpy installed')
args = parser.parse_args()
package = json.loads((ROOT / 'examples/javascript/package.json').read_text())
for name, expected_version in package['devDependencies'].items():
    installed = ROOT / 'examples/javascript/node_modules' / name / 'package.json'
    if not installed.is_file() or json.loads(installed.read_text())['version'] != expected_version:
        parser.error('Install the pinned JavaScript dependencies: npm ci --prefix examples/javascript --ignore-scripts --no-audit --no-fund')
subprocess.run([args.python, '-m', 'unittest', 'discover', '-s', 'examples/python', '-v'], cwd=ROOT, check=True)
subprocess.run(['npm', 'test', '--prefix', 'examples/javascript'], cwd=ROOT, check=True)
print('PASS: both real-parser example suites completed without skips', flush=True)
