"""Run from the kit root: python -m unittest discover -s examples/python -v."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import unittest

import gpxpy
from recipes import elevation_runs, unwrap_segment

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
CASES = {case['id']: case for case in MANIFEST['samples']}


def parse_case(case):
    """Use only immutable, bounded bundled fixtures; never accept an upload path."""
    path = (ROOT / case['file']).resolve()
    if path.parent != ROOT / 'samples' or path.stat().st_size > 20000:
        raise ValueError('Expected a bundled fixture under 20 KB')
    raw = path.read_bytes()
    if len(raw) != case['bytes'] or hashlib.sha256(raw).hexdigest() != case['sha256']:
        raise ValueError('Fixture bytes changed; review the data and manifest together')
    if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
        raise ValueError('DTD and entity declarations are outside this example')
    return gpxpy.parse(raw.decode('utf-8'))


def snapshot(gpx, expected):
    """Normalize the library object model to the manifest's document point order."""
    routes = [route.points for route in gpx.routes]
    segments = [segment.points for track in gpx.tracks for segment in track.segments]
    points = list(gpx.waypoints) + [point for path in routes + segments for point in path]
    result = {
        'waypoints': len(gpx.waypoints), 'routes': len(gpx.routes), 'tracks': len(gpx.tracks),
        'route_point_lengths': [len(route.points) for route in gpx.routes],
        'track_segment_lengths': [[len(segment.points) for segment in track.segments] for track in gpx.tracks],
        'points': len(points),
        'elevations': [point.elevation for point in points],
        'timestamps': [point.time.isoformat().replace('+00:00', 'Z') if point.time is not None else None for point in points],
        'antimeridian_crossings': sum(abs(a.longitude - b.longitude) > 180 for path in routes + segments for a, b in zip(path, path[1:])),
    }
    if 'point_names' in expected:
        result['point_names'] = [point.name for point in points if point.name is not None]
    if 'descriptions' in expected:
        result['descriptions'] = [point.description for point in points if point.description is not None]
    return result


class ManifestTests(unittest.TestCase):
    def test_pinned_parser_and_fixture_inventory(self):
        self.assertEqual(version('gpxpy'), '1.6.2')
        self.assertEqual(len(CASES), 12)
        self.assertEqual(len(CASES), len(MANIFEST['samples']))


def fixture_test(case, roundtrip=False):
    def check(self):
        parsed = parse_case(case)
        self.assertEqual(parsed.version, '1.1')
        if roundtrip:
            # Compare meaning after serialization, not whitespace or XML bytes.
            parsed = gpxpy.parse(parsed.to_xml(version='1.1'))
        self.assertEqual(snapshot(parsed, case['expected']), case['expected'])
    return check


for case_id, case in CASES.items():
    setattr(ManifestTests, 'test_parse_' + case_id.replace('-', '_'), fixture_test(case))
    setattr(ManifestTests, 'test_roundtrip_' + case_id.replace('-', '_'), fixture_test(case, roundtrip=True))


class ApplicationRecipeTests(unittest.TestCase):
    def test_zero_is_an_observation(self):
        runs = elevation_runs(parse_case(CASES['zero-elevation']))
        self.assertEqual([[p[2] for p in run] for run in runs], [[0, 0, 1, 0]])

    def test_missing_elevations_make_no_profile(self):
        self.assertEqual(elevation_runs(parse_case(CASES['missing-elevation'])), [])

    def test_partial_elevations_split_at_each_missing_value(self):
        runs = elevation_runs(parse_case(CASES['partial-elevation']))
        self.assertEqual([[p[2] for p in run] for run in runs], [[10], [0], [20]])

    def test_complete_elevations_still_respect_segment_boundaries(self):
        runs = elevation_runs(parse_case(CASES['separate-segments']))
        self.assertEqual([[p[2] for p in run] for run in runs], [[1, 2, 3], [4, 5, 6]])

    def test_unwrap_dateline_without_editing_original_points(self):
        points = parse_case(CASES['antimeridian']).tracks[0].segments[0].points
        original = [p.longitude for p in points]
        for actual, expected in zip(unwrap_segment(points), [(179.8, 0), (180.1, .01), (180.3, .02), (179.9, .03)]):
            self.assertAlmostEqual(actual[0], expected[0])
            self.assertEqual(actual[1], expected[1])
        self.assertEqual([p.longitude for p in points], original)


if __name__ == '__main__':
    unittest.main()
