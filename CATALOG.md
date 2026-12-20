# Sample catalog

All files are synthetic, valid GPX 1.1 and dedicated to CC0. Coordinates are arbitrary WGS84 numbers, not surveyed or recommended routes. All elevations are invented metres. Missing values are absent XML elements, represented as `null` in the manifest.

W/R/T = standalone waypoints / routes / tracks. Segment sizes are nested per track, preserving empty segments. Point counts include all wpt, rtept and trkpt nodes; they are not unique coordinate counts. Elevation columns = missing / explicit zeros.

| Sample | Points | W/R/T | Track segment sizes | Elevation missing / zero | Expected behavior |
| --- | ---: | --- | --- | --- | --- |
| [track-basic](samples/track-basic.gpx) | 5 | 0 / 0 / 1 | `[[5]]` | 0 / 0 | One track, one segment, all elevations present. |
| [route-basic](samples/route-basic.gpx) | 4 | 0 / 1 / 0 | `[]` | 4 / 0 | Four route points; no recorded track segments. |
| [waypoints](samples/waypoints.gpx) | 3 | 3 / 0 / 0 | `[]` | 3 / 0 | Standalone waypoints without a connecting path. |
| [separate-segments](samples/separate-segments.gpx) | 6 | 0 / 0 / 1 | `[[3, 3]]` | 0 / 0 | Two segments of three points; never join the gap. |
| [zero-elevation](samples/zero-elevation.gpx) | 4 | 0 / 0 / 1 | `[[4]]` | 0 / 3 | Three zero elevations are present, not missing. |
| [missing-elevation](samples/missing-elevation.gpx) | 4 | 0 / 0 / 1 | `[[4]]` | 4 / 0 | All four ele elements are absent. |
| [partial-elevation](samples/partial-elevation.gpx) | 5 | 0 / 0 / 1 | `[[5]]` | 2 / 1 | Missing elevations remain null; an explicit zero remains zero. |
| [unicode-escaping](samples/unicode-escaping.gpx) | 3 | 3 / 0 / 0 | `[]` | 3 / 0 | Decoded names preserve accents, Japanese, emoji and literal angle brackets. |
| [multiple-objects](samples/multiple-objects.gpx) | 13 | 2 / 2 / 2 | `[[3, 2], [2]]` | 13 / 0 | Two waypoints, two routes, two tracks and three track segments. |
| [antimeridian](samples/antimeridian.gpx) | 4 | 0 / 0 / 1 | `[[4]]` | 0 / 2 | Two antimeridian crossings inside one segment; do not draw a line across the world. |
| [empty-segment](samples/empty-segment.gpx) | 3 | 0 / 0 / 1 | `[[0, 3]]` | 3 / 0 | An empty first segment is valid GPX 1.1; a second segment has three points. |
| [time-gaps](samples/time-gaps.gpx) | 4 | 0 / 0 / 1 | `[[4]]` | 0 / 0 | Three UTC timestamps, a missing time and an irregular interval. Do not invent timing. |

See [manifest.json](manifest.json) for exact elevation arrays, timestamps, text assertions, file sizes and SHA-256. Arrays follow XML document point order. Crossings count adjacent longitude differences >180° within each route or track segment; standalone waypoints are never connected. No distances, elevation gain, travel time, road suitability or DEM estimates are asserted.
