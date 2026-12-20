#!/usr/bin/env python3
"""Check local Markdown and gallery HTML references. External URLs are not fetched."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.refs=[]
    def handle_starttag(self, tag, attrs):
        self.refs.extend(v for k,v in attrs if k in ('href','src') and v)

def check():
    count=0
    files=list(ROOT.glob('*.md'))+list((ROOT/'licenses').glob('*.md'))+list((ROOT/'.github').glob('*.md'))+list((ROOT/'examples').glob('**/*.md'))+list((ROOT/'examples').glob('*.html'))+[ROOT/'gallery/index.html']
    for path in files:
        if 'node_modules' in path.parts or '__pycache__' in path.parts:
            continue
        text=path.read_text()
        if path.suffix=='.html':
            parser=Links(); parser.feed(text); refs=parser.refs
        else: refs=re.findall(r'!?\[[^\]]*\]\(([^\s)]+)\)',text)
        for ref in refs:
            parsed=urlsplit(ref)
            if parsed.scheme or not parsed.path: continue
            target=(path.parent/unquote(parsed.path)).resolve()
            assert target.is_relative_to(ROOT), f'Reference outside kit: {ref}'
            assert target.exists(), f'{path.relative_to(ROOT)}: missing {ref}'
            count+=1
    print(f'PASS: {count} local references; external URLs not checked')

if __name__=='__main__': check()
