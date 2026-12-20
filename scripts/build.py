#!/usr/bin/env python3
"""Build deterministic static gallery, schematic thumbnails and Markdown catalog."""
import argparse
from html import escape as h
import json
from pathlib import Path
import sys
from example_page import render as render_examples
from validate import ROOT, NS, load_sample, point_sets, verify


def thumbnail(item):
    paths = point_sets(load_sample(item))
    # Unwrap each independent path using the shortest longitude step.
    unwrapped = []
    for index, path in enumerate(paths):
        out = []
        for p in path:
            x, y = float(p.get('lon')), float(p.get('lat'))
            if out and index != 0:
                while x - out[-1][0] > 180: x -= 360
                while x - out[-1][0] < -180: x += 360
            out.append((x, y))
        unwrapped.append(out)
    pts = [p for path in unwrapped for p in path]
    lo_x, hi_x = min(x for x,y in pts), max(x for x,y in pts)
    lo_y, hi_y = min(y for x,y in pts), max(y for x,y in pts)
    def xy(p):
        return (30 + (p[0]-lo_x)/(hi_x-lo_x or 1)*260, 145-(p[1]-lo_y)/(hi_y-lo_y or 1)*115)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180" role="img" aria-labelledby="title desc">',
             f'<title id="title">{h(item["title"])}</title><desc id="desc">Schematic longitude/latitude preview, independently scaled axes. No basemap. Separate paths stay separate.</desc>',
             '<rect width="320" height="180" rx="16" fill="#F5F9FF"/>',
             '<path d="M20 150H300M20 95H300M20 40H300" stroke="#D9E7FF"/>']
    colors = ['#2459D3','#087F7A','#9B3F97','#172F51']
    for i, path in enumerate(unwrapped):
        color = colors[max(0, i - 1) % len(colors)]
        coords = [xy(p) for p in path]
        if i and coords:
            parts.append('<polyline fill="none" stroke="'+color+'" stroke-width="3" points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in coords)+'"/>')
        for x,y in coords:
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}" stroke="white" stroke-width="1.5"/>')
    parts.append('</svg>\n')
    return ''.join(parts)


def outputs():
    manifest = json.loads((ROOT/'manifest.json').read_text())
    cards, rows, result = [], [], {}
    for item in manifest['samples']:
        verify(item)
        id, e = item['id'], item['expected']
        result[f'assets/{id}.svg'] = thumbnail(item)
        missing = e['elevations'].count(None)
        zeros = e['elevations'].count(0)
        kinds = []
        for field, name in [('tracks', 'track'), ('routes', 'route'), ('waypoints', 'waypoint')]:
            if e[field]: kinds.append(str(e[field]) + ' ' + name + ('s' if e[field] != 1 else ''))
        values = e['elevations']
        strip = ''
        if any(value is not None for value in values):
            strip = '<div class="elevation-values" aria-label="Elevation values in metres; dashes mean absent">' + ''.join(
                '<span class="missing">—</span>' if v is None else '<span>' + str(v) + '</span>' for v in values) + '</div>'
        cards.append(f'''<article class="sample" data-tags="{h(' '.join(item['tags']))}" id="{id}">
<figure class="sample-visual"><img src="../assets/{id}.svg" alt="Schematic point and segment layout for {h(item['title'])}" width="320" height="180" loading="lazy">{strip}<figcaption>{'Elevation observations (m)' if strip else 'Schematic point layout'}</figcaption></figure>
<div class="sample-body"><p class="sample-kind">{h(', '.join(kinds))}</p><h3>{h(item['title'])}</h3><p class="sample-description">{h(item['description'])}</p>
<dl class="sample-facts"><div><dt>points</dt><dd>{e['points']}</dd></div><div><dt>missing ele</dt><dd>{missing}</dd></div><div><dt>zero ele</dt><dd>{zeros}</dd></div></dl>
<a class="download" href="../{item['file']}" download>{id}.gpx</a><small class="file-meta">{item['bytes']} bytes / GPX 1.1 / CC0</small></div></article>''')
        rows.append(f"| [{id}]({item['file']}) | {e['points']} | {e['waypoints']} / {e['routes']} / {e['tracks']} | `{e['track_segment_lengths']}` | {missing} / {zeros} | {item['description']} |")
    tags = sorted({t for item in manifest['samples'] for t in item['tags']})
    options = '<option value="">All 12 samples</option>'+''.join(f'<option>{h(t)}</option>' for t in tags)
    result['gallery/index.html'] = (ROOT / 'scripts/templates/gallery.html').read_text().replace('<!--filters-->', options).replace('<!--samples-->', ''.join(cards))
    result['CATALOG.md'] = '''# Sample catalog

All files are synthetic, valid GPX 1.1 and dedicated to CC0. Coordinates are arbitrary WGS84 numbers, not surveyed or recommended routes. All elevations are invented metres. Missing values are absent XML elements, represented as `null` in the manifest.

W/R/T = standalone waypoints / routes / tracks. Segment sizes are nested per track, preserving empty segments. Point counts include all wpt, rtept and trkpt nodes; they are not unique coordinate counts. Elevation columns = missing / explicit zeros.

| Sample | Points | W/R/T | Track segment sizes | Elevation missing / zero | Expected behavior |
| --- | ---: | --- | --- | --- | --- |
'''+ '\n'.join(rows)+'''

See [manifest.json](manifest.json) for exact elevation arrays, timestamps, text assertions, file sizes and SHA-256. Arrays follow XML document point order. Crossings count adjacent longitude differences >180° within each route or track segment; standalone waypoints are never connected. No distances, elevation gain, travel time, road suitability or DEM estimates are asserted.
'''
    result['examples/index.html'] = render_examples()
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args=parser.parse_args()
    result=outputs()
    for file, text in result.items():
        path=ROOT/file
        if args.check:
            if not path.exists() or path.read_text()!=text:
                sys.exit('Generated file differs: '+file)
        else: path.write_text(text)
    print(('Checked' if args.check else 'Built')+f' {len(result)} generated files')

if __name__=='__main__': main()
