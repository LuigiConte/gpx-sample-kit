# Test a real GPX parser in a few minutes

[Open the browser guide](index.html) · [Back to the sample gallery](../gallery/index.html)

These runnable examples turn the twelve fixtures into checks for real applications. They use **gpxpy 1.6.2** in Python and **@tmcw/togeojson 7.1.4** with **@xmldom/xmldom 0.9.12** in JavaScript. Tests exercise installed libraries, not mocks. They read the shared [manifest](../manifest.json) and never regenerate expected results from parser output.

## Python: parse, preserve and round-trip GPX

Requires Python 3.9+. Run from the extracted kit root:

```sh
python3 -m venv .cache/parser-venv
.cache/parser-venv/bin/python -m pip install --require-hashes -r examples/python/requirements.txt
.cache/parser-venv/bin/python -m unittest discover -s examples/python -v
```

On Windows, replace `.cache/parser-venv/bin/python` with `.cache/parser-venv/Scripts/python.exe`. The requirement pins the PyPI wheel and its SHA-256. No global installation is needed; neither lxml nor pytest is required. This example was verified with gpxpy's standard-library XML backend.

Expected result: **30 passing tests**, no skips. [The test suite](python/test_gpxpy.py) includes:

- All twelve files parsed by gpxpy and compared with every declared manifest expectation: object/point counts, route lengths, segments (including empty ones), elevations, timestamps, crossing counts and selected decoded names/descriptions.
- All twelve serialized back to GPX 1.1 and parsed again. Meaning is compared; whitespace, attribute ordering and byte-for-byte XML identity are not asserted.
- Five application checks for zero/missing/partial elevations, independent segments and nonmutating longitude unwrapping. One dependency/inventory check.

A minimal real-parser test you can paste into your own Python project (with gpxpy installed), run from this kit's root:

```python
import json
from pathlib import Path
import gpxpy

kit = Path('.')
manifest = json.loads((kit / 'manifest.json').read_text(encoding='utf-8'))
case = next(s for s in manifest['samples'] if s['id'] == 'partial-elevation')
parsed = gpxpy.parse((kit / case['file']).read_text(encoding='utf-8'))
actual = [point.elevation for track in parsed.tracks
          for segment in track.segments for point in segment.points]
assert actual == case['expected']['elevations']  # [10, None, 0, None, 20]
```

This short snippet is intentionally specific to this track-only case. The full suite handles waypoints, routes and multiple tracks in manifest document order.

[recipes.py](python/recipes.py) contains reusable functions:

- `elevation_runs(gpx)` returns observed `(latitude, longitude, elevation)` runs, starting a new run at a missing elevation or segment boundary. Zero stays a value. One-point runs are observations; draw them as markers if your plotting library needs two points for a line. Routes and standalone waypoints are excluded.
- `unwrap_segment(points)` returns new `(longitude, latitude)` pairs taking the shortest longitude step. Call it for each independent segment. Original coordinates stay unchanged. It prepares display coordinates; it does not cut RFC 7946 geometry or compute distances.

## JavaScript: verify GPX → GeoJSON conversion

Requires Node.js 20+ and npm. Run from the kit root:

```sh
npm ci --prefix examples/javascript --ignore-scripts --no-audit --no-fund
npm test --prefix examples/javascript
```

Expected result: **21 passing tests**, no skips. The committed [package-lock.json](javascript/package-lock.json) pins both packages and integrity hashes; the example package is private. Dependencies are installed only inside `examples/javascript/node_modules`, never in the parent website. No bundler or browser is needed.

[The Node test suite](javascript/test-togeojson.mjs) converts all twelve files using a real XML DOM and togeojson. It verifies features, geometry types, independent line parts, point/elevation counts, crossing counts, timestamps and selected text. Focused tests also document information lost during conversion instead of treating GeoJSON as a perfect copy of GPX.

A minimal copyable test, saved as `examples/javascript/quick-check.mjs` so Node can resolve the local dependencies, then run with `node examples/javascript/quick-check.mjs` from kit root:

```js
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DOMParser } from '@xmldom/xmldom';
import { gpx } from '@tmcw/togeojson';

const xml = readFileSync('samples/separate-segments.gpx', 'utf8');
const result = gpx(new DOMParser().parseFromString(xml, 'application/xml'));
const track = result.features.find(f => f.properties._gpxType === 'trk');
assert.equal(track.geometry.type, 'MultiLineString');
assert.deepEqual(track.geometry.coordinates.map(part => part.length), [3, 3]);
```

[recipes.mjs](javascript/recipes.mjs) exports `lineParts(feature)`, `elevationRuns(feature)` and `unwrapLine(coordinates)`. Use line parts independently; never flatten a MultiLineString into one path for drawing. Coordinate tuples use GeoJSON order: **longitude, latitude, optional elevation**.

## What the actual parser results teach

Verified locally with the pinned versions above. These results apply to the bundled cases, not every possible GPX document.

| Case | gpxpy object model | togeojson output | Application consequence |
| --- | --- | --- | --- |
| Zero elevations | Numeric `0` | Third coordinate `0` | Test presence, not truthiness. |
| Partial elevations | `[10, None, 0, None, 20]` | Coordinate lengths `[3, 2, 3, 2, 3]` | Split profile runs at missing values; do not insert sea-level points. |
| Separate segments | Two segments of three points | One MultiLineString, two parts of three | Draw independent parts. |
| Empty first segment | Preserves lengths `[0, 3]`, also after GPX round-trip | Omits the empty segment, returns a LineString of three | Keep the original GPX when exact structure matters. |
| Multiple objects | Two waypoints, two routes, two tracks | Six features, emitted tracks/routes/waypoints | Reorder deliberately before comparing with the manifest's waypoints/routes/tracks order. |
| Missing track timestamp | Python `None` at the original point position | `properties.coordinateProperties.times` includes `null` at the same position | Keep per-coordinate time alignment. |
| Unicode/XML escaping | Decoded names and description | Decoded plain-text properties | Render names as text, never as HTML. |
| Antimeridian | Retains original longitudes | Retains `[longitude, latitude, elevation]`, does not cut the dateline | Unwrap for local display or use a suitable geometry-cutting strategy for export. |

The JavaScript suite explicitly projects expected GPX segment sizes into representable GeoJSON parts by omitting sizes below two. It does **not** claim preservation of empty segments. The current fixtures have no timed route points, single-point segments, or completely empty tracks; no claim is made about those cases. The converter's treatment of route times is outside this kit's assertions.

## Run both suites and build the release

After the two dependency installation steps:

```sh
python3 scripts/test_examples.py --python .cache/parser-venv/bin/python
python3 scripts/package.py --python .cache/parser-venv/bin/python
```

Both commands fail if a suite fails or required packages are missing. Packaging also validates fixture hashes/properties, generated files and local links. Full XSD validation remains the separate [README command](../README.md); real-parser tests do not replace the GPX schema check. The CI workflow runs both suites before packaging.

To adapt this to your application, copy a fixture and its expected entry, replace the library call with your import pipeline, and assert the behavior you actually need to preserve. Keep GPX source expectations separate from any deliberately lossy GeoJSON projection. The full suites include fixture hash and size guards; the short snippets assume these unchanged bundled examples. They are not upload endpoints or general untrusted XML importers.

## Dependencies and reuse

Example code and recipes: [MIT](../LICENSE). Samples and manifest: [CC0](../licenses/CC0-1.0.txt). gpxpy is Apache-2.0, xmldom is MIT, and togeojson is BSD-2-Clause. Those packages are downloaded separately from PyPI/npm and retain their own licenses; no third-party package code or virtual environment is included in the release ZIP.

Upstream references: [gpxpy](https://pypi.org/project/gpxpy/), [togeojson API](https://togeojson.docs.placemark.io/), [xmldom](https://www.npmjs.com/package/@xmldom/xmldom).

Questions? [Contact Free GPX Viewer](https://freegpxviewer.com/contact), mention GPX Sample Kit and use synthetic examples.
