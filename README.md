![GPX Sample Kit: twelve synthetic fixtures, tracks, routes and waypoints. A Free GPX Viewer project.](assets/cover.svg)

# GPX Sample Kit

**Small files. Useful differences.** Twelve synthetic GPX 1.1 fixtures for developers, tutorial authors and correctness tests, with exact expected properties, runnable tests using real parsers, and a static download gallery.

A [Free GPX Viewer](https://freegpxviewer.com/) project · [Runnable parser examples](examples/index.html) · [Sample catalog](CATALOG.md) · [License boundaries](licenses/README.md)

Every coordinate, elevation, name and timestamp is invented. These are **not real itineraries or navigation advice**. No account, upload, API key, map provider, telemetry, geocoding or DEM service is used. The optional parser examples install pinned packages from PyPI/npm; the gallery and core fixture validator need no packages. Samples are CC0; new code, documentation and original diagrams are MIT. No backlink is required.

## Run a real parser test

Try the Python or JavaScript suite from the kit root:

```sh
# Python: gpxpy, 30 tests including all twelve GPX round-trips
python3 -m venv .cache/parser-venv
.cache/parser-venv/bin/python -m pip install --require-hashes -r examples/python/requirements.txt
.cache/parser-venv/bin/python -m unittest discover -s examples/python -v

# JavaScript: togeojson + xmldom, 21 tests including conversion differences
npm ci --prefix examples/javascript --ignore-scripts --no-audit --no-fund
npm test --prefix examples/javascript
```

Python 3.9+ or Node.js 20+ respectively; you can run either suite independently. On Windows use `.cache/parser-venv/Scripts/python.exe`. The [browser example guide](examples/index.html) ([Markdown](examples/README.md)) includes copyable tests, reusable elevation/longitude recipes and a comparison table of actual parser behavior. Dependencies are locked; test runs make no network requests.

For example, the partial-elevation fixture must remain `[10, null, 0, null, 20]`. The tests also show why a valid empty GPX segment survives a gpxpy round-trip but disappears in GeoJSON, and why separate segments must stay separate line parts.

## Browse the samples

Download and extract the [latest release ZIP](https://github.com/LuigiConte/gpx-sample-kit/releases/latest), or clone [LuigiConte/gpx-sample-kit](https://github.com/LuigiConte/gpx-sample-kit). Open `gallery/index.html` directly in a browser to browse and download individual files; no build or server is needed. The gallery works without JavaScript; JavaScript adds a tag filter.

For an optional local server, run from the project root:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
# Open http://127.0.0.1:8080/gallery/
```

Start with [track-basic.gpx](samples/track-basic.gpx), [route-basic.gpx](samples/route-basic.gpx) or [waypoints.gpx](samples/waypoints.gpx). See [CATALOG.md](CATALOG.md) for all twelve cases: separate/empty segments, zero/missing/partial elevations, Unicode and XML escaping, multiple objects, antimeridian crossings and missing/irregular timestamps. **Every shipped GPX is valid**; this release has no deliberately invalid files or exploit payloads.

![Illustrative diagram: missing elevations stay null, zero stays zero, and separate segments have no connecting line.](assets/elevation-segments.svg)

*Original explanatory diagram, not an application screenshot. Gallery thumbnails are longitude/latitude schematics with independently scaled axes, not maps or evidence of terrain.*

## Use the manifest

[manifest.json](manifest.json) is UTF-8 JSON with `manifest_version: 1` and `kit_version: "1.0.0"`. It includes relative file paths, byte counts, SHA-256, tags, validity and exact expected values. There is no runtime API or package to install.

```python
import json
from pathlib import Path

kit = Path('.')  # extracted project root
manifest = json.loads((kit / 'manifest.json').read_text(encoding='utf-8'))
case = next(s for s in manifest['samples'] if s['id'] == 'partial-elevation')
assert case['expected']['elevations'] == [10, None, 0, None, 20]
gpx_bytes = (kit / case['file']).read_bytes()  # feed to your own GPX parser
# Compare your parser's point elevations with case['expected']['elevations'].
```

`expected.points` counts XML point nodes, including repeated coordinates. Elevation/timestamp arrays follow document order: standalone `wpt`, each route's `rtept`, then each track's segments and `trkpt`. Missing XML elements map to JSON `null`; zero is numeric zero. `track_segment_lengths` is nested per track, preserving empty segments; `route_point_lengths` is per route. `point_names` and `descriptions`, when present, list nonmissing point fields in document order. `antimeridian_crossings` counts adjacent longitude differences greater than 180° within each route/segment, never across gaps or standalone waypoints. Bounds, distances, moving time and elevation gain are deliberately not asserted.

## Reproduce validation

Core fixture validation: Python **3.9+**, standard library only. Run these commands from the kit root (do not use Python's `-O` option, which disables assertions):

```sh
python3 scripts/validate.py
python3 scripts/validate.py --json
python3 scripts/build.py --check
python3 scripts/check_links.py
```

The default validator checks bounded fixture size, rejects DTD/entity declarations, parses XML and verifies namespace, coordinates, all declared expectations, bytes and SHA-256. It is a fixture checker, **not a hardened general-purpose GPX importer**, and does not claim XSD validation unless `--schema` is supplied.

For a full GPX 1.1 schema check, separately download the official [Topografix XSD](https://www.topografix.com/GPX/1/1/gpx.xsd); it is not redistributed here. Requires `curl` and `xmllint` (libxml2).

```sh
mkdir -p .cache
curl --fail --location https://www.topografix.com/GPX/1/1/gpx.xsd -o .cache/gpx-1.1.xsd
python3 scripts/validate.py --schema .cache/gpx-1.1.xsd --json
```

The script pins the XSD to SHA-256 `9e4d1988b862edbe556305b130f8f6f1b29864fefd0dc02d5dab04ccdd1f34d6`. Unexpected bytes fail before validation. Subsequent runs work offline; `xmllint --nonet` prevents fetching referenced resources. The CI workflow performs property/XSD checks and runs both real-parser example suites. CI checks the published source on every push and pull request.

To regenerate schematic previews, gallery and catalog, run `python3 scripts/build.py`. It checks fixtures first and never rewrites the manifest. After installing both example dependencies above, create the deterministic release archive:

```sh
python3 scripts/package.py --python .cache/parser-venv/bin/python
```

Packaging requires both real-parser suites to pass, then checks fixture properties/hashes, generated files and local links before writing `dist/gpx-sample-kit-1.0.0.zip` and its `.sha256` file. Missing dependencies fail explicitly. The ZIP includes examples and lockfiles; installed packages, environments and caches are excluded. Full XSD validation remains the separate command above.

## Scope and contributions

Small, readable cases for parser correctness and teaching; not a benchmark, fuzz corpus, XML conformance suite or proof that an application handles all GPX. GPX 1.0, extensions, device-specific metadata, huge files, real-world navigation and DEM are outside v1.0.0. No geographic accuracy or interoperability with every application is claimed.

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a synthetic case with independently declared expectations. For private questions, [contact Free GPX Viewer](https://freegpxviewer.com/contact), mention **GPX Sample Kit** and use synthetic examples. Please do not send personal tracks.

Repository: [LuigiConte/gpx-sample-kit](https://github.com/LuigiConte/gpx-sample-kit). Download [releases](https://github.com/LuigiConte/gpx-sample-kit/releases) and run the gallery locally; GitHub Pages is not enabled.

![Actual GPX Sample Kit gallery with synthetic samples and download links.](assets/gallery-desktop.jpg)

*Actual local gallery screenshot (desktop browser).*
