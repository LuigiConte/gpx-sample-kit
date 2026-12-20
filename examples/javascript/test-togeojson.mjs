import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import { gpx } from '@tmcw/togeojson';
import { DOMParser } from '@xmldom/xmldom';
import { elevationRuns, lineParts, unwrapLine } from './recipes.mjs';

const root = fileURLToPath(new URL('../../', import.meta.url));
const manifest = JSON.parse(readFileSync(resolve(root, 'manifest.json'), 'utf8'));
const cases = new Map(manifest.samples.map(item => [item.id, item]));

function convert(id) {
  const item = cases.get(id);
  const path = resolve(root, item.file);
  assert.equal(dirname(path), resolve(root, 'samples'));
  assert.ok(statSync(path).size <= 20000, 'Use only bounded bundled fixtures');
  const raw = readFileSync(path);
  assert.equal(raw.length, item.bytes);
  assert.equal(createHash('sha256').update(raw).digest('hex'), item.sha256, 'Fixture content drift');
  const xml = raw.toString('utf8');
  assert.doesNotMatch(xml, /<!DOCTYPE|<!ENTITY/i);
  const document = new DOMParser({ onError: (level, message) => { throw new Error(`${level}: ${message}`); } })
    .parseFromString(xml, 'application/xml');
  return gpx(document);
}

function groups(collection) {
  return {
    waypoints: collection.features.filter(f => f.geometry.type === 'Point'),
    routes: collection.features.filter(f => f.properties._gpxType === 'rte'),
    tracks: collection.features.filter(f => f.properties._gpxType === 'trk'),
  };
}

function firstTrack(id) { return groups(convert(id)).tracks[0]; }

for (const item of manifest.samples) {
  test(`manifest → GeoJSON: ${item.id}`, () => {
    const expected = item.expected;
    const result = convert(item.id);
    assert.equal(result.type, 'FeatureCollection');
    const { waypoints, routes, tracks } = groups(result);
    assert.equal(waypoints.length, expected.waypoints);
    assert.equal(routes.length, expected.routes);
    assert.equal(tracks.length, expected.tracks);
    assert.equal(result.features.length, expected.waypoints + expected.routes + expected.tracks);
    assert.deepEqual(routes.map(f => f.geometry.type), routes.map(() => 'LineString'));
    assert.deepEqual(routes.map(f => f.geometry.coordinates.length), expected.route_point_lengths);
    // Explicit conversion policy: GPX segments with fewer than two points cannot form GeoJSON lines.
    const retainedSegments = expected.track_segment_lengths.map(lengths => lengths.filter(n => n >= 2));
    assert.deepEqual(tracks.map(f => lineParts(f).map(part => part.length)), retainedSegments);
    assert.deepEqual(tracks.map(f => f.geometry.type), retainedSegments.map(parts => parts.length > 1 ? 'MultiLineString' : 'LineString'));
    // togeojson emits tracks/routes/waypoints; restore manifest order before comparison.
    const coordinates = [...waypoints.map(f => f.geometry.coordinates), ...routes.flatMap(f => f.geometry.coordinates), ...tracks.flatMap(f => lineParts(f).flat())];
    assert.equal(coordinates.length, expected.points);
    assert.deepEqual(coordinates.map(c => c.length >= 3 ? c[2] : null), expected.elevations);
    const crossings = [...routes, ...tracks].flatMap(lineParts).reduce((total, part) => total + part.slice(1).filter((c, i) => Math.abs(c[0] - part[i][0]) > 180).length, 0);
    assert.equal(crossings, expected.antimeridian_crossings);
    if (expected.point_names) assert.deepEqual(waypoints.map(f => f.properties.name), expected.point_names);
    if (expected.descriptions) assert.deepEqual(waypoints.map(f => f.properties.desc).filter(v => v != null), expected.descriptions);
    // These fixtures have time values only on track points. Assert every track's complete alignment.
    let offset = expected.waypoints + expected.route_point_lengths.reduce((a, b) => a + b, 0);
    for (let i = 0; i < tracks.length; i++) {
      const times = expected.track_segment_lengths[i].map(length => {
        const values = expected.timestamps.slice(offset, offset + length);
        offset += length;
        return values;
      }).filter(values => values.length >= 2);
      const hasTime = times.flat().some(t => t !== null);
      assert.deepEqual(tracks[i].properties.coordinateProperties?.times, hasTime ? (times.length === 1 ? times[0] : times) : undefined);
    }
  });
}

test('all twelve unique fixtures are exercised', () => {
  assert.equal(cases.size, 12);
  assert.equal(cases.size, manifest.samples.length);
});
test('zero altitude is a third coordinate, not a missing value', () => {
  assert.deepEqual(elevationRuns(firstTrack('zero-elevation')).map(run => run.map(c => c[2])), [[0, 0, 1, 0]]);
});
test('missing altitudes produce 2D coordinates and no profile', () => {
  const track = firstTrack('missing-elevation');
  assert.deepEqual(track.geometry.coordinates.map(c => c.length), [2, 2, 2, 2]);
  assert.deepEqual(elevationRuns(track), []);
});
test('partial elevation splits into observations without interpolating gaps', () => {
  const track = firstTrack('partial-elevation');
  assert.deepEqual(track.geometry.coordinates.map(c => c.length), [3, 2, 3, 2, 3]);
  assert.deepEqual(elevationRuns(track).map(run => run.map(c => c[2])), [[10], [0], [20]]);
});
test('separate track segments stay separate MultiLineString parts', () => {
  const track = firstTrack('separate-segments');
  assert.equal(track.geometry.type, 'MultiLineString');
  assert.deepEqual(elevationRuns(track).map(run => run.map(c => c[2])), [[1, 2, 3], [4, 5, 6]]);
});
test('empty segments are omitted: GeoJSON cannot recover the original GPX structure', () => {
  assert.deepEqual(cases.get('empty-segment').expected.track_segment_lengths, [[0, 3]]);
  const track = firstTrack('empty-segment');
  assert.equal(track.geometry.type, 'LineString');
  assert.deepEqual(lineParts(track).map(part => part.length), [3]);
});
test('track timestamps retain one entry per coordinate, including null', () => {
  assert.deepEqual(firstTrack('time-gaps').properties.coordinateProperties.times,
    ['2026-01-01T00:00:00Z', '2026-01-01T00:01:00Z', null, '2026-01-01T01:00:00Z']);
});
test('Unicode and XML escaping survive conversion as ordinary text', () => {
  const { waypoints } = groups(convert('unicode-escaping'));
  assert.deepEqual(waypoints.map(f => f.properties.name), ['Caffè & tè', '東京 <campione>', 'Montaña 🧭']);
  assert.equal(waypoints[0].properties.desc, 'Quotes: "hello"; apostrophe: it’s; literal A < B & B > A.');
});
test('GeoJSON uses longitude first and does not automatically cut the dateline', () => {
  const coordinates = firstTrack('antimeridian').geometry.coordinates;
  assert.deepEqual(coordinates, [[179.8, 0, 0], [-179.9, .01, 2], [-179.7, .02, 4], [179.9, .03, 0]]);
  const original = structuredClone(coordinates);
  const unwrapped = unwrapLine(coordinates);
  [179.8, 180.1, 180.3, 179.9].forEach((value, i) => assert.ok(Math.abs(value - unwrapped[i][0]) < 1e-10));
  assert.deepEqual(coordinates, original);
});
