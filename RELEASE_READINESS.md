# Release readiness — GPX Sample Kit 1.0.0

Version 1.0.0. Repository: [LuigiConte/gpx-sample-kit](https://github.com/LuigiConte/gpx-sample-kit). The owner authorized GitHub publication after reviewing the gallery and parser examples. Repository, reviewed source and versioned downloads are published through GitHub. GitHub Pages, package registries and parent-site deployment remain outside this release.

## What the candidate now provides

- Twelve original synthetic GPX 1.1 files, all valid, covering tracks/routes/waypoints, separate and empty segments, zero/missing/partial elevations, Unicode/XML escaping, multiple objects, antimeridian and missing/irregular UTC times. 58 point nodes in total.
- Immutable fixture hashes and independent expected results in `manifest.json`; readable catalog and static responsive gallery with downloads.
- **Runnable real-parser examples:** 30 Python tests with **gpxpy 1.6.2** and 21 JavaScript tests with **@tmcw/togeojson 7.1.4** + **@xmldom/xmldom 0.9.12**. All twelve fixtures are exercised by both suites. Python also performs twelve semantic GPX round-trips.
- Tested reusable elevation-run and longitude-unwrapping recipes; English HTML/Markdown example guide with copyable snippets and a verified parser behavior table. Conversion differences are explicit: empty GPX segments are retained by gpxpy and omitted by togeojson; separate populated segments stay independent GeoJSON parts.
- Python requirement pinned with wheel SHA-256; private JavaScript example package and npm integrity lockfile. Installed libraries are excluded from the release. Dependency setup is isolated from the parent website.
- Combined suite runner and mandatory parser checks during packaging. A failed suite or missing dependency stops packaging; no silent skip or fixture-only release path.
- English project documentation, gallery, contact invitations and release materials. Non-English sample names remain intentional Unicode test data. Original English cover, explanation diagram, social preview and refreshed real desktop/mobile gallery screenshots.
- MIT new code/docs/diagrams and CC0 sample/manifest dedication with full texts and dependency license boundaries. GitHub metadata, CI workflow and release copy prepared locally; `PROJECT_FACTS.md` updated for editorial work.

## Checks actually performed

Local runtime: **Python 3.11.9**, **Node.js 22.14.0**, **npm 10.9.2**, **xmllint/libxml2 2.9.13**. Optional packages match the exact pinned versions above. gpxpy used its standard-library XML backend, without lxml.

```sh
python3 scripts/validate.py --schema .cache/gpx-1.1.xsd --json
# {"samples_passed": 12, "schema_checked": true, "manifest_version": 1}
python3 scripts/build.py --check
python3 scripts/check_links.py
python3 scripts/test_examples.py --python .cache/parser-venv/bin/python
# 30 Python + 21 JavaScript tests; zero failures, zero skips
python3 scripts/package.py --python .cache/parser-venv/bin/python
```

The official Topografix XSD checksum remains `9e4d1988b862edbe556305b130f8f6f1b29864fefd0dc02d5dab04ccdd1f34d6`; schema validation is explicit and offline after its separate download. It is not replaced by parser tests and is not redistributed.

Additional verification:

- Both copyable guide snippets executed with the actual installed parsers.
- npm clean installation from committed lockfile and hash-required Python installation succeeded, including offline repeat installation from local package caches.
- Refreshed gallery checked in the local browser: English example links open the rendered HTML guide, 12 cards restored after filtering; mobile 390×844 has document width 390, with no horizontal overflow. Antimeridian filter reports one result. No captured console warnings/errors. Refreshed full desktop and filtered mobile screenshots included; viewport reset and existing gallery tab retained for review.
- Final ZIP is reproducible on repeat build, passes ZIP integrity and excludes installed libraries, environments, caches, downloaded schema and Git metadata. Extracted release tested in isolation with fresh example dependency installations and both suites. Checks from the extracted copy do not depend on parent-site code or node_modules.
- Regression checks against temporary extracted copies deliberately replace presence tests with truthiness checks: both real-parser suites fail when zero elevations are discarded. Fixture content tampering also fails. Production sample files and recipes remain unchanged.
- Packaging without required JavaScript dependencies fails and does not create an archive. The default fixture validator also refuses Python optimization mode, which would disable assertions.

ZIP and checksum: `dist/gpx-sample-kit-1.0.0.zip` and adjacent `.sha256`. The exact digest is stored next to the archive instead of inside this document, avoiding a self-referential digest. Package content includes example source, requirements and lockfile, not third-party dependency code.

A graphic revision adds three original SVG assets (route mark, two-fixture specimen sheet, parser comparison diagram), compact specimen entries and visible elevation observations. Desktop and 390 px mobile browser checks cover gallery/guide overflow, filtering, rendered code and comparison rows. Updated screenshot assets accompany the candidate.

The HTML example page is generated from the Markdown guide’s runnable snippets and comparison table; it is served as HTML so the in-app browser does not need to open a Markdown file. Source downloads are explicitly labeled.

## Limits and checks not claimed

- Python 3.9+ and Node.js 20+ are the documented minimums based on used syntax/APIs; execution here used Python 3.11.9 and Node 22.14.0. Remote CI ran successfully with Python 3.12 and Node 22 in the initial published workflow run linked below.
- One local browser engine checked at desktop/mobile viewport sizes; no claim about every browser, device or assistive technology.
- The suites test twelve small, bounded, known fixtures. They are not general upload handlers, fuzzing tools, hardened XML importers, exhaustive GPX conformance tests or guarantees of parser security.
- The GeoJSON suite applies an explicit representation projection. It does not claim that GeoJSON preserves empty GPX segments, original object ordering or every XML field. Timed routes, single-point segments and completely empty tracks are not represented in the current fixture set.
- Schematics are not maps. Longitude unwrapping is display preparation, not RFC 7946 cutting. No distance, elevation gain, terrain accuracy, navigation safety or DEM claim.
- Dependency installation uses PyPI/npm; subsequent test runs make no network calls. Full XSD mode needs separately downloaded official schema and xmllint. Gallery and core fixture checks remain dependency-free.
- No hosted gallery URL is advertised. The gallery and example guide run locally from the downloaded archive.
- Targeted functional checks are documented here; no comprehensive security audit is claimed.

## Publication checklist

GitHub publication is authorized. The independent project repository must include only the release files, with no parent-site history, installed dependencies or caches.

1. Verify public repository owner/name, source commit and default branch.
2. Install both example dependency sets using [examples/README.md](examples/README.md). Run explicit XSD validation and `python3 scripts/package.py --python .cache/parser-venv/bin/python`.
3. Verify remote CI, README images and contact destinations. Apply the prepared repository metadata and social preview.
4. Create `v1.0.0` and a release using `.github/RELEASE_TEMPLATE.md`; attach the reproducible ZIP and its checksum. Download the public asset and verify its checksum against the local artifact.
5. Keep GitHub Pages disabled. Publish related editorial articles separately.


## Publication verification

- Public repository: https://github.com/LuigiConte/gpx-sample-kit — owner LuigiConte, default branch main, separate history containing only this project.
- Initial remote validation: [successful GitHub Actions run](https://github.com/LuigiConte/gpx-sample-kit/actions/runs/50618248616), including schema validation, both real-parser suites and packaging. Publication also checks the final source commit before tagging.
- GitHub repository description, homepage and ten topics applied. Original 1280×640 social preview uploaded and visually verified in repository settings.
- English contact destination responded HTTP 200 during publication.
- Versioned downloads: https://github.com/LuigiConte/gpx-sample-kit/releases/tag/v1.0.0 — ZIP and adjacent SHA-256 file. The publication operator downloads both assets and compares them with the local release before reporting completion.
- GitHub Pages remains disabled (`has_pages=false`). No package registry or parent-site deployment is part of this release.
