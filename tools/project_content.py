"""Shared Markdown renderer for every portfolio project."""
from pathlib import Path
from html import escape
import re
import hashlib
import json
import shutil
import markdown
from bs4 import BeautifulSoup, Tag, Comment
from PIL import Image

SITE = Path(__file__).resolve().parents[1]
FIXED_TITLE = 'Memory-Efficient Vision Training via Low-Rank Approximation'
SOURCE_DIRS = {}
ASSET_DIRS = {'hadamard-low-rank-learning':'evmt-hla','vision-encoder-quantization':'regcache','video-frame-selection':'frame-selection','adaptive-rag':'safe-rag'}
DOC_ICON = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M14 2H5v20h14V7Z M14 2v5h5M8 12h8M8 16h6"></path></svg>'
GITHUB_ICON = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M9 19c-4 1-4-2-6-2m12 5v-4a3.5 3.5 0 0 0-1-2.7c3.3-.4 6.7-1.6 6.7-7.3a5.7 5.7 0 0 0-1.5-4A5.3 5.3 0 0 0 19 .5S17.8.1 15 2a14 14 0 0 0-7 0C5.2.1 4 .5 4 .5A5.3 5.3 0 0 0 3.8 4a5.7 5.7 0 0 0-1.5 4c0 5.7 3.4 6.9 6.7 7.3A3.5 3.5 0 0 0 8 18v4"></path></svg>'

def source_signature():
    files = list((SITE/'projects').glob('*.md')) + list((SITE/'assets/projects').rglob('*'))
    return tuple((str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in sorted(files) if p.is_file())

def render_project(key):
    source = SITE/'projects'/f'{key}.md'
    content = source.read_text()
    def embed(match):
        name = match[1].split('|',1)[0].strip()
        if Path(name).name != name: raise ValueError('Use an image filename in [[...]]: '+name)
        folder = SITE/'assets/projects'/ASSET_DIRS.get(key,key)
        target = folder/name
        if not target.is_file():
            candidates = [source.parent/name, SOURCE_DIRS.get(key,source.parent)/name]
            original = next((p for p in candidates if p.is_file()),None)
            if original is None: raise FileNotFoundError('Image not found: '+name)
            folder.mkdir(parents=True,exist_ok=True)
            shutil.copy2(original,target)
        return f'![{Path(name).stem.replace("_"," ")}](../{target.relative_to(SITE).as_posix()})'
    content = re.sub(r'!\[\[([^\]]+)\]\]',embed,content)
    source_dir = SOURCE_DIRS.get(key)
    if source_dir: content = '\n'.join(l for l in content.split('\n') if l.strip()!=str(source_dir))
    # Hashtag lines are text, rather than Markdown's permissive ATX headings.
    content = re.sub(r'(?m)^(\s*)#(?=[^#\s])', r'\1\\#', content)
    doc = BeautifulSoup(markdown.markdown(content,extensions=['extra','sane_lists']), 'html.parser')
    for n in doc.select('script,iframe,object,embed,style'): n.decompose()
    for n in doc.find_all(True):
        for attr in list(n.attrs):
            if attr.lower().startswith('on'): del n[attr]
        for attr in ('href','src'):
            if re.match(r'\s*(javascript|data|vbscript):',n.get(attr,''),re.I): del n[attr]
    # Keep citation markup simple in Markdown; render consistent source links.
    for group in doc.select('.project-references'):
        citations=[(a.get('href',''),a.get_text(' ',strip=True)) for a in group.select('a[href]')]
        group.clear()
        label=doc.new_tag('p',attrs={'class':'project-references__label'})
        label.string='Source' if len(citations)==1 else 'Sources'
        group.append(label)
        for href,text in citations:
            link=doc.new_tag('a',href=href,attrs={'class':'project-reference','target':'_blank','rel':'noopener'})
            icon=BeautifulSoup(DOC_ICON,'html.parser').find('svg')
            link.append(icon)
            span=doc.new_tag('span');span.string=text;link.append(span)
            arrow=BeautifulSoup('<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M7 17 17 7M7 7h10v10"></path></svg>','html.parser').find('svg')
            link.append(arrow)
            group.append(link)
    h1=doc.find('h1')
    title=FIXED_TITLE if key=='hadamard-low-rank-learning' else (h1.get_text() if h1 else key.replace('-',' ').title())
    if h1: h1.decompose()
    sections=[]; preamble=[]; current=None
    for node in list(doc.children):
        if isinstance(node,Tag) and node.name=='h2':
            current=[node.get_text(),[]];sections.append(current)
        elif current is not None:current[1].append(node)
        else:preamble.append(node)
    meta=BeautifulSoup(''.join(map(str,preamble)),'html.parser')
    tags=next((line.strip() for p in meta.select('p') for line in p.get_text('\n').splitlines() if line.strip().startswith('#')),'')
    links=[]
    for a in meta.select('li a[href]'):
        href=a['href'].removeprefix('../')
        icon=GITHUB_ICON if 'github.com/' in href else DOC_ICON
        links.append(f'<a href="{escape(href,quote=True)}" target="_blank" rel="noopener">{icon}<span>{escape(a.get_text())}</span></a>')
    asset_versions=[]
    def figure(img):
        src=img.get('src','').removeprefix('../')
        local=(SITE/src).resolve()
        if not local.is_relative_to(SITE):raise ValueError('Image must be inside portfolio: '+src)
        with Image.open(local) as im:w,h=im.size
        asset_versions.append((src,local.stat().st_mtime_ns))
        alt=escape(img.get('alt',''),quote=True)
        modifier={'outlier_state.png':' research-figure--compact','similarity.png':' research-figure--table'}.get(local.name,'') if key=='vision-encoder-quantization' else ''
        if key=='video-frame-selection' and local.name=='architecture.png':modifier=' research-figure--compact'
        crop=' project-figure--cropped' if key=='vision-encoder-quantization' and local.name=='middle_layer.png' else ''
        return f'<figure class="research-figure{modifier}"><div class="research-figure__viewport"><a class="project-figure{crop}" href="{escape(src,quote=True)}" target="_blank" rel="noopener" aria-label="Open full-size image: {alt}"><img src="{escape(src,quote=True)}" width="{w}" height="{h}" alt="{alt}"></a></div></figure>'
    def blocks(nodes):
        result=[];prose=[]
        def flush():
            if any(str(n).strip() for n in prose):result.append('<div class="project-prose">'+''.join(prose)+'</div>')
            prose.clear()
        for node in nodes:
            if isinstance(node,Comment):continue
            if isinstance(node,Tag) and node.name=='hr':continue
            if isinstance(node,Tag) and node.name=='img':flush();result.append(figure(node))
            elif isinstance(node,Tag) and node.name=='p' and node.find('img'):flush();result.append(blocks(list(node.children)))
            elif isinstance(node,Tag) and node.name in ('ul','ol') and node.find('img'):
                flush()
                for li in node.find_all('li',recursive=False):
                    first=next((n for n in li.children if str(n).strip()),None)
                    if isinstance(first,Tag) and first.name=='strong':result.append('<h4>'+escape(first.get_text())+'</h4>');first.extract()
                    result.append(blocks(list(li.children)))
            elif isinstance(node,Tag) and node.name in ('h3','h4'):
                flush();result.append('<h4>'+escape(node.get_text())+'</h4>')
            else:
                if isinstance(node,Tag) and node.name=='p' and node.get_text().strip().startswith('#'):node['class']=['project-tags']
                prose.append(str(node))
        flush();return '\n'.join(result)
    body=''.join('<section class="project-story__section"><h3>'+escape(label)+'</h3>'+blocks(nodes)+'</section>' for label,nodes in sections)
    html=f'<div class="project-story"><header class="project-story__header"><h2 class="project-story__title" id="project-dialog-title">{escape(title)}</h2><div class="project-story__meta"><p class="project-tags">{escape(tags)}</p><nav class="project-story__links" aria-label="Project resources">{"".join(links)}</nav></div></header>{body}</div>'
    version=hashlib.sha256((html+json.dumps(asset_versions)).encode()).hexdigest()
    return {'title':title,'html':html,'version':version}

def write_if_changed(path,value):
    if not path.exists() or path.read_text()!=value:
        temp=path.with_name('.'+path.name+'.tmp')
        temp.write_text(value)
        temp.replace(path)

def sync(previous=None):
    projects={};errors={}
    for source in sorted((SITE/'projects').glob('*.md')):
        key=source.stem
        try:projects[key]=render_project(key)
        except Exception as e:
            errors[key]=str(e)
            if previous and key in previous.get('projects',{}):projects[key]=previous['projects'][key]
    payload={'projects':projects,'errors':errors}
    encoded=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    write_if_changed(SITE/'project-data.js','window.portfolioApplyProjects?.('+encoded+');\n')
    page=(SITE/'index.html').read_text()
    for key,item in projects.items():
        pattern=r'(<template id="project-'+re.escape(key)+r'">)[\s\S]*?(</template>)'
        page=re.sub(pattern,lambda m:m[1]+'\n'+item['html']+'\n  '+m[2],page,count=1)
    write_if_changed(SITE/'index.html',page)
    editor=SITE/'text-editor.html'
    if editor.exists():
        snapshot=json.dumps(page,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        updated=re.sub(r'(<script[^>]*id="initial-portfolio"[^>]*>)[\s\S]*?(</script>)',lambda m:m[1]+snapshot+m[2],editor.read_text(),count=1)
        write_if_changed(editor,updated)
    return payload
