# Design direction

Subject: small synthetic GPX fixtures and real parser correctness checks. The interface should feel like a practical specimen collection made by someone who works with tracks, rather than a generic product landing page.

Palette: paper white #FFFFFF; plotting paper #F5F9FF; Free GPX Viewer blue #2459D3; ink #172F51; secondary text #526583; second-segment teal #087F7A. Borders use #D9E7FF. Violet #9B3F97 denotes absent observations and keyboard focus.

Typography: Avenir Next where available, then Segoe UI and sans-serif. Moderate display weight and size, comfortable reading width. Monospace is reserved for code, filenames and exact data values. No external fonts.

Layout: left-aligned two-column opening, with a large specimen illustration beside the explanation. The sample collection uses compact horizontal specimen entries, pairing each geometry preview with its file details. The example guide places a GPX-to-parser diagram beside its introduction and uses labeled code sheets and observations.

    identity                              navigation
    title + concise explanation      two real fixture diagrams
    browse / run tests               segment / elevation legend
    collection heading               filter
    geometry + file details          geometry + file details

Review: an initial oversized two-line slogan, identical rounded cards and all-caps labels would repeat the previous template. Replaced with the project name, content-specific diagrams, a quieter action hierarchy and horizontal specimen entries. The drawings carry the visual emphasis; surrounding typography and controls stay restrained.

Principles: show actual values; preserve gaps; distinguish source GPX from converted output; graphics must explain something. No decorative basemap, external assets, invented terrain or animation. Mobile uses one reading column; plots remain schematic and explicitly labeled. Original SVG artwork is MIT.
