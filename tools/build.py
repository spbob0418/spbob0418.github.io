"""Render Markdown and assemble only the files used by the public portfolio."""
from pathlib import Path
import re, shutil
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
from project_content import sync
ROOT=Path(__file__).resolve().parents[1]
result=sync()
if result['errors']: raise RuntimeError(result['errors'])
OUTPUT=ROOT/'_site'
if OUTPUT.exists(): shutil.rmtree(OUTPUT)
queue=['index.html','project-data.js']
seen=set()
while queue:
    rel=queue.pop()
    if rel in seen: continue
    source=(ROOT/rel).resolve()
    if not source.is_relative_to(ROOT) or not source.is_file():
        raise FileNotFoundError(rel)
    seen.add(rel)
    target=OUTPUT/rel
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,target)
    refs=[]
    if source.suffix in ('.html','.js'):
        text=source.read_text()
        if source.suffix=='.html':
            doc=BeautifulSoup(text,'html.parser')
            refs=[e.get(a) for a in ('src','href') for e in doc.select('['+a+']')]
    elif source.suffix=='.css':
        refs=re.findall(r'url\(\s*[\"\']?([^\"\')]+)',source.read_text())
    for ref in refs:
        parsed=urlsplit(ref)
        if parsed.scheme or parsed.netloc or not parsed.path: continue
        dep=(source.parent/unquote(parsed.path)).resolve()
        if not dep.is_relative_to(ROOT): raise ValueError(ref)
        queue.append(dep.relative_to(ROOT).as_posix())
for source in (ROOT/'assets/fonts').glob('OFL-*.txt'):
    dest=OUTPUT/source.relative_to(ROOT)
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,dest)
(OUTPUT/'.nojekyll').touch()
print(f'Built {len(seen)} referenced files in {OUTPUT}')
