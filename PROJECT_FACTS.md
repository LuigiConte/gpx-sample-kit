# GPX Sample Kit — editorial facts

Status: version **1.0.0**, GitHub publication authorized by the owner. Public repository: [LuigiConte/gpx-sample-kit](https://github.com/LuigiConte/gpx-sample-kit). Release target: `https://github.com/LuigiConte/gpx-sample-kit/releases/tag/v1.0.0`. See `RELEASE_READINESS.md` for validation and publication verification.

## Identity and factual description

**GPX Sample Kit** · **A Free GPX Viewer project**.

Twelve small, synthetic GPX 1.1 fixtures for developers, tutorial authors and correctness tests. Includes a static gallery with individual file downloads and tag filtering, readable Markdown catalog, JSON manifest with exact expected properties, Python validation/build/package scripts, English README and example guide, and GitHub metadata/CI/release text.

All coordinates, elevations, dates and names are deliberately invented. They may numerically coincide with places; they are not derived from real journeys or recommended for navigation. Every bundled GPX passed the official GPX 1.1 XSD. No deliberately invalid samples or exploit payloads. This is a correctness/teaching collection, not a fuzz corpus, benchmark, navigation service or complete GPX conformance suite.

## Exact sample inventory

| File under `samples/` | Points | Actual case |
| --- | ---: | --- |
| `track-basic.gpx` | 5 | One track, one segment, elevations 10/12/15/13/10 |
| `route-basic.gpx` | 4 | One route; no track or elevation values |
| `waypoints.gpx` | 3 | Standalone named waypoints Alpha/Beta/Gamma |
| `separate-segments.gpx` | 6 | One track with two segments of three; gap must remain |
| `zero-elevation.gpx` | 4 | Elevations 0/0/1/0; three real zeros |
| `missing-elevation.gpx` | 4 | Four absent elevation elements |
| `partial-elevation.gpx` | 5 | Elevations `[10, null, 0, null, 20]` |
| `unicode-escaping.gpx` | 3 | Names `Caffè & tè`, `東京 <campione>`, `Montaña 🧭`; ordinary escaped XML text |
| `multiple-objects.gpx` | 13 | Two waypoints, two routes of two points, two tracks; segment lengths `[[3,2],[2]]` |
| `antimeridian.gpx` | 4 | Two adjacent-pair crossings across ±180° within one segment |
| `empty-segment.gpx` | 3 | One empty segment followed by one of three points, valid GPX 1.1 |
| `time-gaps.gpx` | 4 | Three UTC times, one missing; irregular interval; elevations 2/3/4/5 |

Total: **58 point nodes**, not unique locations. All GPX files are under 20 KB. Files use the GPX 1.1 default namespace, WGS84 coordinate semantics and metric elevation semantics. No GPX 1.0, device extensions, CDATA cases, tracks with millions of points or full-world route datasets are included.

## Manifest and commands

`manifest.json`: `manifest_version: 1`, `kit_version: "1.0.0"`, `synthetic: true`, collection license CC0-1.0, plus per-sample ID/title/description/tags/path/validity/byte count/SHA-256/expected object counts, segment and route lengths, elevations, timestamps and antimeridian crossings. Selected cases assert decoded point names and descriptions. Arrays follow XML point document order: wpt, then rtept, then trkpt. Missing XML values are JSON null. No distance, elevation gain, travel time or DEM accuracy assertions.

There is **no remote API or publicly published package**, and nothing to install for the static gallery. Optional examples use separately installed pinned libraries. No upload, account, API key, map provider, telemetry, geocoding or DEM.

Commands from kit root, Python 3.9+ standard library (do not use `-O`):

```sh
python3 scripts/validate.py
python3 scripts/validate.py --json
python3 scripts/build.py --check
python3 scripts/check_links.py
python3 scripts/build.py
python3 scripts/package.py --python .cache/parser-venv/bin/python
python3 -m http.server 8080 --bind 127.0.0.1
```

Open `gallery/index.html` directly, or `/gallery/` on the optional local server. Default validation checks properties and file integrity, **not XSD**. Full XSD validation requires `xmllint` and a separately downloaded pinned official Topografix schema:

```sh
mkdir -p .cache
curl --fail --location https://www.topografix.com/GPX/1/1/gpx.xsd -o .cache/gpx-1.1.xsd
python3 scripts/validate.py --schema .cache/gpx-1.1.xsd --json
```

The validator is only for the bundled tiny fixtures, not a general untrusted GPX importer. Schema is excluded from distribution. ZIP output: `dist/gpx-sample-kit-1.0.0.zip` plus `.sha256`.

## Assets available for editorial reuse

All original project artwork is MIT; all fonts are system fonts. No brand asset from the private site is copied.

- `assets/cover.svg`: original 1280×640 illustrated project cover. English text. Suggested EN alt: “GPX Sample Kit: twelve synthetic fixtures with separate points and segments. A Free GPX Viewer project.”
- `assets/social-preview.jpg`: 1280×640 raster rendering of that cover, for GitHub social preview. Original illustration, not product screenshot.
- `assets/elevation-segments.svg`: original 1100×490 explanatory diagram. Shows `[10,null,0,null,20]` and separate segments without an invented connecting line. Suggested EN alt: “Missing elevations stay null, zero stays zero, and separate track segments have no connecting line.”
- `assets/gallery-desktop.jpg`: actual full-page local browser screenshot of the complete gallery at desktop width. Label as a real local gallery screenshot.
- `assets/gallery-mobile.jpg`: actual local browser screenshot at 390 px, filtered to antimeridian. Label as a mobile gallery screenshot with the antimeridian filter selected.
- `assets/{sample-id}.svg`: twelve generated schematic point/segment thumbnails. No basemap; latitude/longitude axes independently scaled, antimeridian longitude unwrapped. Never label these maps, routes verified on terrain, or application screenshots.

All published project documentation and UI are English, as requested by the owner. Non-English sample names are intentional Unicode test data. Contact invitations are English. Do not claim a localized gallery or localized artwork.

## Licenses, contacts and publication caveats

Samples plus manifest: CC0 1.0 Universal, full legal text `licenses/CC0-1.0.txt`. New code, docs and original SVG diagrams: MIT, full `LICENSE`. Samples need neither attribution nor a backlink; redistributing MIT code keeps its license notice. Trademark rights are separate.

Questions: `https://freegpxviewer.com/contact`. Cite GPX Sample Kit and invite synthetic examples, not personal traces. No email invented. Contact destination is the existing Free GPX Viewer contact page.

GitHub publication is authorized. Repository, CI and release assets are checked during publication; no package registry publication or Pages activation is included. The gallery runs from the extracted download.


## Runnable real-parser examples (current candidate)

[examples/index.html](examples/index.html) is the browser guide, generated from [examples/README.md](examples/README.md). It contains exact commands, copyable snippets and a verified behavior table. Local versions: Python 3.11.9, Node.js 22.14.0, npm 10.9.2; library versions gpxpy 1.6.2, @tmcw/togeojson 7.1.4 and @xmldom/xmldom 0.9.12.

- Python: `examples/python/requirements.txt` pins gpxpy plus wheel SHA-256. `test_gpxpy.py` runs **30 tests**: twelve manifest comparisons, twelve semantic GPX round-trips, five application-recipe tests and one dependency/inventory test. `recipes.py` exports `elevation_runs(gpx)` and `unwrap_segment(points)`.
- JavaScript: private package plus npm lockfile under `examples/javascript/`; `npm ci --prefix examples/javascript --ignore-scripts --no-audit --no-fund`, then `npm test --prefix examples/javascript`. **21 tests** exercise all twelve conversions and focused object/elevation/segment/time/text/longitude behavior. `recipes.mjs` exports `lineParts(feature)`, `elevationRuns(feature)`, `unwrapLine(coordinates)`.
- Combined: `python3 scripts/test_examples.py --python .cache/parser-venv/bin/python`. Packaging runs both suites and fails on missing dependencies or failing checks. Core fixture validation still uses only the standard library.
- Verified difference: gpxpy preserves empty segment sizes `[0,3]`, including after serialization/reparse. togeojson omits the empty part and returns a three-point LineString. Python and JavaScript tests state different expected representations deliberately; they do not present this as exact structural preservation by GeoJSON.
- Verified difference: togeojson emits tracks/routes/waypoints; tests reorder to manifest order (waypoints/routes/tracks). Six independent features represent `multiple-objects.gpx`.
- Verified behavior: zero is present; partial elevation becomes mixed 2D/3D GeoJSON tuples; track times retain null alignment; antimeridian coordinates are not automatically cut. Longitude unwrapping recipes prepare display coordinates without mutating source points. They do not implement RFC 7946 cutting.
- No assertions about timed routes, single-point segments, completely empty tracks, every parser/version, hardened arbitrary XML ingestion or actual navigation. No network calls during the test runs. Installing dependencies requires registry access or a prefilled package cache.

Release includes example source, requirements and lockfile, not node_modules, virtual environments, caches or third-party package code. New examples are MIT; optional dependencies retain their own upstream Apache-2.0/MIT/BSD-2-Clause licenses.

The browser example guide is now available at `examples/index.html` (or `/examples/` on the local server), with Python/JavaScript/comparison anchors. `scripts/example_page.py`, called by the deterministic builder, renders its code snippets and eight-row comparison from the Markdown guide. `assets/examples-python.jpg` and `assets/examples-javascript.jpg` are actual local browser screenshots of those code sections. Gallery example links open HTML; Markdown and source links are explicitly downloads.


## Graphic revision

Gallery and browser guide share the Free GPX Viewer palette, original route mark, moderate Avenir Next/Segoe UI/system typography and specimen-sheet diagrams. No external fonts or added runtime dependencies. The collection pairs compact geometry drawings with file details and observed elevation values (dashes mark missing values). The guide uses labeled code sheets and output observations.

New MIT SVG assets: `assets/mark.svg` (original project mark), `assets/specimen-sheet.svg` (separate-segments and partial-elevation cases, explicitly two different fixtures), `assets/parser-flow.svg` (the verified empty-segment conversion difference). Diagrams are schematic, not terrain maps. Design choices are documented in `DESIGN_NOTES.md`. The gallery template is `scripts/templates/gallery.html`; generated HTML and diagrams remain checked by the builder.

`assets/gallery-overview.jpg` and `assets/examples-overview.jpg` are actual desktop viewport screenshots of the redesigned openings. Existing desktop/mobile collection and Python/JavaScript screenshot files have been refreshed.
