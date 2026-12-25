"""Check HTML links, resources, unique IDs, search metadata, dates, link previews, and JavaScript syntax (Python + Node)."""
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import platform
import re
import struct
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
        self.raw=0
        self.shown_tags=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag in ('pre','script','style'): self.raw+=1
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
        if not self.raw:self.shown_tags+=re.findall(r'</?(?:a|b|br|code|em|i|kbd|p|span|strong)\b[^>]*>',data)
    def handle_endtag(self,tag):
        if tag in ('pre','script','style'): self.raw-=1
        if tag=='title':self.in_title=False
        if tag=='script' and self.inline:
            self.scripts.append(''.join(self.content));self.inline=False

def check_js(code,label):
    result=subprocess.run(['node','--check'],input=code,text=True,encoding='utf-8',capture_output=True)
    if result.returncode:errors.append(label+': '+result.stderr.strip())

def picture_size(file):
    """Width and height of a PNG or JPEG, from its header."""
    data=file.read_bytes()
    if data[:8]==b'\x89PNG\r\n\x1a\n':return struct.unpack('>II',data[16:24])
    at=2
    while data[at]==0xFF:
        marker,length=data[at+1],struct.unpack('>H',data[at+2:at+4])[0]
        if 0xC0<=marker<=0xCF and marker not in (0xC4,0xC8,0xCC):return struct.unpack('>HH',data[at+5:at+9])[::-1]
        at+=2+length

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
    # A text that was escaped although it has tags of its own shows them to the reader.
    if doc.shown_tags:errors.append(f'{file.relative_to(ROOT)}: readers see the tag {doc.shown_tags[0]}')

# Recorded output must not tell anything about the computer it was made on: no paths of its folders, and not its name.
private=re.compile(r'\b[A-Za-z]:[\\/]+(?:Users|src|data|article)|\bAppData\b|/(?:home|Users)/\w|\b'+re.escape(platform.node())+r'\b',re.I)
for file in [*documents,*(ROOT/'research'/'projects').rglob('*.*')]:
    for found in {m[0] for m in private.finditer(file.read_text(encoding='utf-8'))}:errors.append(f'{file.relative_to(ROOT)}: contains {found!r}, which looks like a folder or the name of a computer')
# Some browsers cannot read color-mix() or var() on a canvas. addColorStop() then stops the whole script.
mixed=re.compile(r'(?:addColorStop\([^)]*|\b(?:fillStyle|strokeStyle|shadowColor)\s*=[^;\n]*)(?:color-mix|var\(--)')
for file in [*ROOT.glob('labs/*.html'),*ROOT.glob('assets/*.js')]:
    if mixed.search(file.read_text(encoding='utf-8')):errors.append(f'{file.relative_to(ROOT)}: color-mix() or var() in a canvas color')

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
entries=re.findall(r'<url>(.*?)</url>',(ROOT/'sitemap.xml').read_text(encoding='utf-8'),re.S)
changed={re.search('<loc>([^<]+)',entry)[1]:(re.search('<lastmod>([^<]+)',entry) or ('',''))[1] for entry in entries}
listed=set(changed)
indexable={};seen={'title':{},'description':{}};previews={}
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
    # The picture for shared links. Social sites need its full address, which has to lead to one of our files.
    preview=doc.meta.get('og:image','');picture=ROOT/preview[len(site):]
    if not preview.startswith(site) or not picture.is_file():errors.append(name+': preview image missing: '+preview)
    elif picture_size(picture)!=(int(doc.meta.get('og:image:width',0)),int(doc.meta.get('og:image:height',0))):errors.append(name+': preview image has another size than the page says')
    elif picture.stat().st_size>=600_000:errors.append(name+': preview image is too large for WhatsApp, which stops at 600 KB')
    if not doc.meta.get('og:image:alt'):errors.append(name+': preview image without a description')
    if '/previews/' in preview and preview in previews:errors.append(name+': same preview image as '+previews[preview])
    previews[preview]=name
    if name.count('/')==2 and '/previews/' not in preview:errors.append(name+': needs a preview image of its own (scripts/capture_previews.mjs)')
    # The day of the last change: in the structured data, in the sitemap and, next to the author, on the page. It has to be the same everywhere, and not a day to come.
    html=file.read_text(encoding='utf-8')
    published,modified=((re.findall(rf'"{key}": "([^"]+)"',html) or [''])[0] for key in ('datePublished','dateModified'))
    days=[day for day in (published,modified,changed.get(doc.canonical,'')) if day]
    if not changed.get(doc.canonical):errors.append(name+': no date in the sitemap')
    if modified and modified!=changed.get(doc.canonical):errors.append(f'{name}: last changed {modified}, but the sitemap says {changed.get(doc.canonical)}')
    if published and f'<time datetime="{modified}"' not in html:errors.append(f'{name}: the date {modified} is not visible on the page')
    if published>modified or any(day>date.today().isoformat() for day in days):errors.append(f'{name}: impossible dates {days}')
    for url in re.findall(r'"primaryImageOfPage": "([^"]+)"',html):
        if not url.startswith(site) or not (ROOT/url[len(site):]).is_file():errors.append(name+': picture for search results missing: '+url)
for url in sorted(set(indexable)-listed):errors.append('sitemap.xml: missing '+url)
# Other repositories publish pages on this host too; only addresses with a folder in this repository are ours.
for url in sorted(listed-set(indexable)):
    if (ROOT/url[len(site):]).exists():errors.append('sitemap.xml: '+url+' is not an indexable page')
for file in (ROOT/'assets'/'previews').iterdir():
    if f'{site}assets/previews/{file.name}' not in previews:errors.append(f'assets/previews/{file.name}: no page uses it')
for url in sorted(listed-set(indexable)):
    if changed[url]>date.today().isoformat():errors.append(f'sitemap.xml: {url} has a date to come, {changed[url]}')
if errors:
    print('\n'.join(errors));sys.exit(1)
print(f'PASS: {len(documents)} HTML documents, {link_count} local links/resources, {len(indexable)} indexable pages with their own title, description and date, {len(previews)} link previews, page IDs, font files, and all application JavaScript syntax.')
