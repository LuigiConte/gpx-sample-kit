#!/usr/bin/env python3
"""Validate the bundled fixtures and their declared expectations; not a general GPX parser."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

if not __debug__:
    raise SystemExit('Validation requires assertions; rerun Python without -O / PYTHONOPTIMIZE.')

ROOT = Path(__file__).resolve().parents[1]
NS = {'g': 'http://www.topografix.com/GPX/1/1'}
SCHEMA_SHA256 = '9e4d1988b862edbe556305b130f8f6f1b29864fefd0dc02d5dab04ccdd1f34d6'


def load_sample(item):
    path = (ROOT / item['file']).resolve()
    assert path.parent == ROOT / 'samples' and path.suffix == '.gpx', 'Unexpected sample path'
    assert path.stat().st_size <= 20000, 'Fixture exceeds 20 KB budget'
    data = path.read_bytes()
    assert b'<!DOCTYPE' not in data.upper() and b'<!ENTITY' not in data.upper(), 'DTD/entities forbidden'
    assert len(data) == item['bytes'], 'Byte count drift'
    assert hashlib.sha256(data).hexdigest() == item['sha256'], 'Content drift'
    return ET.fromstring(data)


def point_sets(root):
    """Independent paths, keeping even empty segments. Never join separate objects."""
    return ([root.findall('g:wpt', NS)] +
            [r.findall('g:rtept', NS) for r in root.findall('g:rte', NS)] +
            [s.findall('g:trkpt', NS) for t in root.findall('g:trk', NS)
             for s in t.findall('g:trkseg', NS)])


def verify(item, schema=None):
    root = load_sample(item)
    assert root.tag == '{' + NS['g'] + '}gpx' and root.get('version') == '1.1'
    assert root.get('creator')
    w = root.findall('g:wpt', NS)
    routes = root.findall('g:rte', NS)
    tracks = root.findall('g:trk', NS)
    pts = w + [p for r in routes for p in r.findall('g:rtept', NS)] + [
        p for t in tracks for s in t.findall('g:trkseg', NS) for p in s.findall('g:trkpt', NS)]
    for p in pts:
        assert -90 <= float(p.get('lat')) <= 90
        assert -180 <= float(p.get('lon')) < 180
    expected = item['expected']
    actual = dict(waypoints=len(w), routes=len(routes), tracks=len(tracks),
                  track_segment_lengths=[[len(s.findall('g:trkpt', NS)) for s in t.findall('g:trkseg', NS)] for t in tracks],
                  route_point_lengths=[len(r.findall('g:rtept', NS)) for r in routes], points=len(pts),
                  elevations=[None if p.find('g:ele', NS) is None else float(p.findtext('g:ele', namespaces=NS)) for p in pts],
                  timestamps=[p.findtext('g:time', namespaces=NS) for p in pts])
    paths = point_sets(root)[1:]  # Standalone waypoints do not form a path.
    actual['antimeridian_crossings'] = sum(abs(float(a.get('lon')) - float(b.get('lon'))) > 180
                                          for path in paths for a, b in zip(path, path[1:]))
    if 'point_names' in expected:
        actual['point_names'] = [p.findtext('g:name', namespaces=NS) for p in pts if p.find('g:name', NS) is not None]
    if 'descriptions' in expected:
        actual['descriptions'] = [p.findtext('g:desc', namespaces=NS) for p in pts if p.find('g:desc', NS) is not None]
    assert actual == expected, f'Expected {expected!r}; got {actual!r}'
    assert item['valid_gpx_1_1'] is True
    if schema:
        subprocess.run(['xmllint', '--nonet', '--noout', '--schema', str(schema), str(ROOT / item['file'])],
                       check=True, capture_output=True)
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schema', type=Path, help='Official GPX 1.1 XSD; requires xmllint and the pinned schema bytes')
    parser.add_argument('--json', action='store_true', help='Print a machine-readable validation result')
    args = parser.parse_args()
    if args.schema:
        assert hashlib.sha256(args.schema.read_bytes()).hexdigest() == SCHEMA_SHA256, 'Unexpected schema bytes'
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    assert manifest['manifest_version'] == 1 and manifest['synthetic'] is True
    ids = [s['id'] for s in manifest['samples']]
    assert len(ids) == len(set(ids)) == 12
    assert {s['file'] for s in manifest['samples']} == {str(p.relative_to(ROOT)) for p in (ROOT / 'samples').glob('*.gpx')}
    for item in manifest['samples']:
        try:
            verify(item, args.schema)
        except Exception as error:
            raise AssertionError(f"{item['id']}: {error}") from error
    result = dict(samples_passed=len(ids), schema_checked=bool(args.schema), manifest_version=1)
    print(json.dumps(result) if args.json else f"PASS: {len(ids)} fixtures; properties + hashes; XSD checked: {bool(args.schema)}")


if __name__ == '__main__':
    main()
