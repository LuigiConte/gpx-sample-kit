# Contributing

Keep fixtures small, synthetic and understandable. Do not contribute recorded tracks, personal data, exploit payloads or navigation recommendations. This release intentionally contains only valid GPX 1.1.

1. Describe the behavior a new fixture demonstrates, with a minimal GPX and independently declared expected properties.
2. Use GPX 1.1 namespace and element ordering. Keep files under 20 KB; preserve zero, missing fields, objects and segment boundaries.
3. Add the file and manifest entry together; calculate byte count and SHA-256. Updating expectations requires explaining why the data changed. Do not derive expected results from the parser being tested.
4. Extend the explicit 12-case count in `scripts/validate.py` when adding a case; update documentation and version intentionally.
5. Run property checks and the official XSD check documented in the README. Run `python3 scripts/build.py`, `python3 scripts/check_links.py`, then install the optional [real-parser examples](examples/README.md) and run `python3 scripts/package.py --python .cache/parser-venv/bin/python`. Packaging runs both suites and fails on missing dependencies. Update parser tests and the example behavior table when adding a case.
6. Describe the commands you actually ran and any limitations. Submit code/docs under MIT and samples/manifest under CC0, with rights to do so.

The preview is schematic, not a terrain map. Do not add remote maps, analytics, fonts or runtime dependencies just to display these fixtures. Questions: [Free GPX Viewer contact](https://freegpxviewer.com/contact). Mention GPX Sample Kit and use synthetic examples.
