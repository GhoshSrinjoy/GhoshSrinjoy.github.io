"""Check HTML links, resources, unique IDs, search metadata, and JavaScript syntax (Python + Node)."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
errors=[]

class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.ids=[]
        self.scripts=[]
        self.inline=False
        self.content=[]
        self.has_title=False
        self.title=''
        self.in_title=False
        self.h1=0
        self.meta={}
        self.canonical=''
        self.has_lang=False
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='html': self.has_lang=bool(attrs.get('lang'))
        if tag=='title' and not self.has_title: self.has_title=self.in_title=True
        if tag=='h1': self.h1+=1
        if tag=='meta': self.meta[attrs.get('name') or attrs.get('property') or attrs.get('http-equiv')]=attrs.get('content','')
        if tag=='link' and attrs.get('rel')=='canonical': self.canonical=attrs.get('href','')
        if 'id' in attrs:self.ids.append(attrs['id'])
        for attr in ('href','src','data-launch-lab'):
            if attr in attrs:self.links.append(attrs[attr])
        if 'srcset' in attrs:self.links+=[part.split()[0] for part in attrs['srcset'].split(',')]
        if tag=='script' and not attrs.get('src') and attrs.get('type','') not in ('application/ld+json','application/json'):
            self.inline=True;self.content=[]
    def handle_data(self,data):
        if self.inline:self.content.append(data)
        if self.in_title:self.title+=data
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
        if tag=='script' and self.inline:
            self.scripts.append(''.join(self.content));self.inline=False

def check_js(code,label):
    result=subprocess.run(['node','--check'],input=code,text=True,encoding='utf-8',capture_output=True)
    if result.returncode:errors.append(label+': '+result.stderr.strip())

documents={}
for file in ROOT.rglob('*.html'):
    if '.git' in file.parts:continue
    # Search Console verification files are one line of plain text, not pages.
    if re.fullmatch(r'google[0-9a-f]+\.html',file.name):continue
    doc=Document();doc.feed(file.read_text(encoding='utf-8'));documents[file]=doc
    if not doc.has_title:errors.append(str(file.relative_to(ROOT))+': missing title')
    if not doc.has_lang:errors.append(str(file.relative_to(ROOT))+': missing document language')
    duplicates={x for x in doc.ids if doc.ids.count(x)>1}
    if duplicates:errors.append(str(file.relative_to(ROOT))+': duplicate IDs '+str(duplicates))
    for i,code in enumerate(doc.scripts):check_js(code,str(file.relative_to(ROOT))+f' inline script {i}')

link_count=0
for file,doc in documents.items():
    for link in doc.links:
        parts=urlsplit(link)
        if parts.scheme or parts.netloc or link.startswith('/'):continue
        target=(file.parent/unquote(parts.path)).resolve() if parts.path else file
        if target.is_dir():target=target/'index.html'
        if not target.exists():errors.append(str(file.relative_to(ROOT))+': missing '+link)
        elif parts.fragment and target in documents and parts.fragment not in documents[target].ids:
            errors.append(str(file.relative_to(ROOT))+': missing anchor '+link)
        link_count+=1
for file in (ROOT/'assets').glob('*.js'):check_js(file.read_text(encoding='utf-8'),str(file.relative_to(ROOT)))
for file in (ROOT/'assets').glob('*.css'):
    for url in re.findall(r'url\([\'"]?([^\)\'\"]+)',file.read_text(encoding='utf-8')):
        if not urlsplit(url).scheme and not (file.parent/url).exists():errors.append(str(file.relative_to(ROOT))+': missing CSS resource '+url)
# What search engines read. Every indexable page needs its own title and description, one H1 and a
# canonical link, and the sitemap has to list exactly those pages.
site=re.search(r"^SITE_URL\s*=\s*'([^']+)'",(ROOT/'scripts'/'build.py').read_text(encoding='utf-8'),re.M)[1]
listed=set(re.findall(r'<loc>([^<]+)</loc>',(ROOT/'sitemap.xml').read_text(encoding='utf-8')))
indexable={};seen={'title':{},'description':{}}
for file,doc in documents.items():
    name=file.relative_to(ROOT).as_posix()
    if 'noindex' in doc.meta.get('robots',''):continue
    if 'refresh' in doc.meta:
        if doc.canonical in ('',site+name[:-len('index.html')]):errors.append(name+': redirect needs a canonical link to the new address')
        if site+name[:-len('index.html')] in listed:errors.append(name+': redirect is listed in the sitemap')
        continue
    indexable[doc.canonical]=name
    if doc.canonical!=site+name[:-len('index.html')]:errors.append(name+': canonical link is '+(doc.canonical or 'missing'))
    if doc.h1!=1:errors.append(f'{name}: {doc.h1} H1 headings')
    for key,value in (('title',doc.title),('description',doc.meta.get('description',''))):
        if not value:errors.append(name+': no '+key)
        elif value in seen[key]:errors.append(name+': same '+key+' as '+seen[key][value])
        seen[key][value]=name
for url in sorted(set(indexable)-listed):errors.append('sitemap.xml: missing '+url)
# Other repositories publish pages on this host too; only addresses with a folder in this repository are ours.
for url in sorted(listed-set(indexable)):
    if (ROOT/url[len(site):]).exists():errors.append('sitemap.xml: '+url+' is not an indexable page')
if errors:
    print('\n'.join(errors));sys.exit(1)
print(f'PASS: {len(documents)} HTML documents, {link_count} local links/resources, {len(indexable)} indexable pages with their own title and description, page IDs, font files, and all application JavaScript syntax.')
