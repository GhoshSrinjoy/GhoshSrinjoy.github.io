"""Generate a dependency-free, GitHub Pages-compatible static portfolio."""
from html import escape
from pathlib import Path
import json
import math
import random
import re
from content import PROFILE, PROJECTS, PROJECT_PAGES, ARTICLES, LABS, CLUSTERING, EXTERNAL_LAB

ROOT = Path(__file__).resolve().parents[1]
E = escape

# Runs before first paint: enables JS-only styles, restores motion/theme preferences,
# and hands the click position to the page-transition reveal. The timeout is a
# failsafe so content never stays hidden if main.js fails to load.
HEAD_SCRIPT = (
    "(function(){var d=document.documentElement;d.classList.add('js');"
    "setTimeout(function(){if(!d.classList.contains('js-ready'))d.classList.remove('js')},4000);"
    "try{var p=sessionStorage.getItem('sg-vt');"
    "if(p){p=p.split(',');d.style.setProperty('--vt-x',p[0]+'px');d.style.setProperty('--vt-y',p[1]+'px');sessionStorage.removeItem('sg-vt')}"
    "var m=localStorage.getItem('sg-motion');"
    "if(m==='off'||(!m&&matchMedia('(prefers-reduced-motion: reduce)').matches))d.dataset.motion='off';"
    "var t=localStorage.getItem('sg-theme');if(t)d.dataset.theme=t}catch(e){}})();"
)

THEMES = [('aurora', 'Aurora'), ('ember', 'Ember'), ('acid', 'Acid')]

# Repositories shown under "Selected work" on the home page, in this order.
FEATURED = ['Overleaf-mcp', 'linkedin-job-mcp', 'Diagram-OCR']
# Section page intros, reused as each page's meta description.
INTRO_TEXT = {
    'Projects': 'Open-source tools, intelligent agents, and experiments that made it out of the notebook.',
    'Spaces': 'Explore K-Means, PCA, decision trees, neural networks, gradient descent, manifold learning, and attention in your browser. Change a parameter and watch the idea come to life.',
    'Articles': 'Practical writing on machine learning, data, and engineering. Mathematics meets things you can actually try.',
    'Contact': 'Research ideas, engineering challenges, or a conversation about what comes next.',
}
# What search results and browser tabs show for the section pages. It names the topic; the headings can be looser.
SECTION_TITLES = {
    'Projects': 'Open-Source AI Projects and Developer Tools',
    'Spaces': 'Interactive Machine Learning Visualizations',
    'Articles': 'Articles on Machine Learning and Quantization',
    'Contact': 'Contact',
}
# The live address. Canonical links, the sitemap and robots.txt are built from it, so search engines
# credit this host rather than the mirror. The 404 page also uses it as its base, because GitHub
# serves that page at whatever URL was missing.
SITE_URL = 'https://ghoshsrinjoy.github.io/'
# Google Analytics web stream for SITE_URL (a G- measurement ID, not the numeric property ID).
GA_MEASUREMENT_ID = 'G-VJ1ZCYY7J7'
# How wide the photo on a card gets, large and small, so that browsers load the right file (see "Cards" in styles.css).
CARD_SIZES = ['(max-width:620px) calc(100vw - 40px), 48vw', '(max-width:620px) calc(100vw - 40px), (max-width:1100px) 48vw, 32vw']
# Link preview shown when a page is shared (1200x630): file in assets/ and what it shows. The playgrounds and projects
# have their own, made by scripts/capture_previews.mjs; this one is for every other page.
PREVIEW = 'og-image.png', 'Srinjoy Ghosh, AI/ML Engineer and Researcher'
SPACES_PREVIEW = 'previews/spaces.jpg', 'Pictures of the playgrounds side by side, among them a 3D loss landscape, a neural network that reads an 8, K-Means clusters, and a decision tree.'
GA_TAG = (
    f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_MEASUREMENT_ID}"></script>'
    "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
    f"gtag('js',new Date());gtag('config','{GA_MEASUREMENT_ID}');</script>"
)

def icon(name, size=24):
    paths = {
        'arrow': '<path d="M6 18 18 6M6 6h12v12"/>',
        'arrow-right': '<path d="M4 12h16m-6-6 6 6-6 6"/>',
        'arrow-left': '<path d="M20 12H4m6-6-6 6 6 6"/>',
        'arrow-down': '<path d="M12 4v16m-6-6 6 6 6-6"/>',
        'arrow-up': '<path d="M12 20V4M6 10l6-6 6 6"/>',
        'network': '<path d="m6 6 12 2-6 10L6 6Zm0 0L4 16l8 2 8-2-2-8"/><circle cx="6" cy="6" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="12" cy="18" r="2"/>',
        'scan': '<path d="M8 3H3v5m13-5h5v5M3 16v5h5m8 0h5v-5M7 8h10M7 12h10M7 16h6"/>',
        'code': '<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-3-15-2 18"/>',
        'search': '<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/>',
        'chart': '<path d="M3 3v18h18M7 16v-4m5 4V8m5 8V5"/>',
        'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 2v6m10-6v6M3 11h18m-14 5h3m4 0h3"/>',
        'message': '<path d="M3 4h18v13H9l-6 4V4Z"/><path d="M7 8h10M7 12h6"/>',
        'play': '<path d="m8 4 12 8-12 8V4Z"/>',
        'link': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
        'expand': '<path d="M4 9V5a1 1 0 0 1 1-1h4M15 4h4a1 1 0 0 1 1 1v4M20 15v4a1 1 0 0 1-1 1h-4M9 20H5a1 1 0 0 1-1-1v-4"/>',
        'terminal': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m6 9 3 3-3 3m6 0h5"/>',
        'swap': '<path d="M3 7h17l-4-4M21 17H4l4 4M20 7l-4 4M4 17l4-4"/>',
        'document': '<path d="M5 2h9l5 5v15H5V2Z"/><path d="M14 2v6h5M8 12h8M8 16h8"/>',
        'wave': '<path d="M3 10v4m4-8v12m5-16v20m5-16v12m4-8v4"/>',
        'mail': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 5 10 8L22 5"/>',
        'location': '<path d="M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2"/>',
        'copy': '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
        'menu': '<path d="M4 8h16M4 16h16"/>',
        'box': '<path d="M21 8 12 3 3 8v8l9 5 9-5V8Z"/><path d="m3 8 9 5 9-5M12 13v8"/>',
        'image': '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m3 18 6-6 4 4 3-3 5 5"/>',
        'diagram': '<rect x="3" y="3" width="8" height="6" rx="1"/><rect x="13" y="15" width="8" height="6" rx="1"/><path d="M7 9v4h10v2m-2-2 2 2 2-2"/>',
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths.get(name,paths["network"])}</svg>'

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def split_words(html):
    """Wrap each word for the staggered headline reveal; tags and spacing pass through."""
    out, count = [], 0
    for token in re.split(r'(<[^>]+>|\s+)', html):
        if not token or token.startswith('<') or token.isspace():
            out.append(token)
        else:
            out.append(f'<span class="w" style="--i:{count}">{token}</span>')
            count += 1
    return ''.join(out)

def split_chars(text, start=0):
    return ''.join(f'<span class="ch" style="--i:{start+i}">{E(c)}</span>' for i, c in enumerate(text))

def diagram(kind):
    """The drawings on the articles page: 'clusters' or 'quantization'."""
    rng = random.Random(11)
    shapes = ['<path d="M20 180H460M20 120H460M20 60H460M80 20V220M160 20V220M240 20V220M320 20V220M400 20V220" class="diagram-grid"/>']
    if kind=='clusters':
        for cx,cy,color in [(125,88,'cyan'),(270,163,'pink'),(355,66,'yellow')]:
            for _ in range(23):
                x,y=rng.gauss(cx,25),rng.gauss(cy,19)
                shapes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" class="dot {color}"/>')
            shapes.append(f'<circle cx="{cx}" cy="{cy}" r="38" class="cluster-ring {color}"/>')
    elif kind=='quantization':
        points=' '.join(f'{40+i*4},{120-math.sin(i/12)*60}' for i in range(100))
        shapes.append(f'<polyline points="{points}" class="cluster-ring pink"/>')
        pts=[]
        for i in range(11):
            y=round((120-math.sin(i*10/12)*60)/25)*25
            pts.extend([(40+i*38,y),(78+i*38,y)])
        shapes.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" class="chart-line"/>')
    else: raise ValueError(f'No drawing for {kind}')
    return '<svg viewBox="0 0 480 240" fill="none" aria-hidden="true">'+''.join(shapes)+'</svg>'

def external(url, label, cls='text-link'):
    return f'<a class="{cls}" href="{E(url)}" target="_blank" rel="noopener noreferrer">{label}{icon("arrow",18)}</a>'

def button(label, href='', cls='primary', ico='arrow', attrs=''):
    """Pill button with a rolling label. Renders a link when href is given."""
    inner=f'<span class="label" data-text="{E(label)}"><span>{E(label)}</span></span><span class="button-icon">{icon(ico,17)}</span>'
    if href:
        return f'<a class="button {cls}" href="{E(href)}" data-magnetic{attrs}>{inner}</a>'
    return f'<button class="button {cls}" type="button" data-magnetic{attrs}>{inner}</button>'

def project_card(p, i, pre='../', compact=False):
    tags=''.join(f'<span>{E(t)}</span>' for t in p['tags'])
    features=''.join(f'<li>{E(f)}</li>' for f in p['features'])
    search=E(' '.join([p['name'],p['description'],p['category'],*p['tags']]).lower())
    details='' if compact else '<details><summary>What it does<span aria-hidden="true">+</span></summary><ul>'+features+'</ul></details>'
    repo='https://github.com/GhoshSrinjoy/'+p['repo']
    more=f'''<a class="card-link" href="{pre}projects/{p['page']}/"><span>See how it works</span><span class="arrow-circle">{icon('arrow-right',17)}</span></a>''' if p.get('page') else ''
    demo=f'''<a class="card-link" href="{E(p['demo'])}" target="_blank" rel="noopener noreferrer"><span>{E(p.get('demo_label','Open the web app'))}</span><span class="arrow-circle">{icon('arrow',17)}</span></a>''' if p.get('demo') else ''
    return f'''<article class="project-card surface" data-project data-spotlight data-tilt data-reveal data-category="{E(p['category'])}" data-search="{search}" style="view-transition-name:p-{slugify(p['repo'])}">
      <div class="card-top"><span class="project-icon">{icon(p['icon'],26)}</span><span class="card-index mono">{i:02}</span></div>
      <span class="category-label">{E(p['category'])}</span><h3>{E(p['name'])}</h3>
      <p>{E(p['description'])}</p><div class="tags">{tags}</div>
      {details}
      {more}{demo}<a class="card-link" href="{E(repo)}" target="_blank" rel="noopener noreferrer"><span>View repository</span><span class="arrow-circle">{icon('arrow',17)}</span></a>
    </article>'''

def lab_picture(slug, prefix, alt, sizes, card=False):
    """The playground itself, photographed once per color theme by scripts/capture_labs.mjs. CSS shows the one that
    matches the visitor's theme, and lazy loading leaves the hidden ones unloaded. The page of a playground has a
    wide photo; the cards, and phones, get one with larger text."""
    def files(theme,kind,small,large):
        name=f'{prefix}assets/labs/{slug}-{theme}{kind}'
        return f'{name}-small.webp {small}w, {name}.webp {large}w'
    out=''
    for theme,_ in THEMES:
        tail=f'alt="{E(alt)}" loading="lazy" decoding="async">'
        on_card=files(theme,'-card',800,1600)
        if card: out+=f'<img class="for-{theme}" src="{on_card.split()[0]}" srcset="{on_card}" sizes="{sizes}" width="1600" height="1000" {tail}'
        else:
            wide=files(theme,'',1440,2400)
            out+=f'<picture class="for-{theme}"><source media="(max-width:860px)" srcset="{on_card}" sizes="{sizes}" width="1600" height="1000"><img src="{wide.split()[0]}" srcset="{wide}" sizes="{sizes}" width="2400" height="1043" {tail}</picture>'
    return out

def unbroken(text):
    """Names with a hyphen in them stay on one line: K-Means, t-SNE."""
    return re.sub(r'\b(?:K-Means|t-SNE)\b',r'<span class="unbroken">\g<0></span>',E(text))

def lab_card(lab, prefix, sizes, large=False, heading='h2'):
    """A photo of the playground and what it does. The external demo has one photo for all themes."""
    slug=lab.get('slug') or slugify(lab['short'])
    if 'url' in lab:
        link,ico,verb=f'href="{E(lab["url"])}" target="_blank" rel="noopener noreferrer"','arrow','Open'
        photo=f'<img src="{prefix}assets/labs/{lab["image"]}" width="960" height="600" alt="{E(lab["picture"])}" loading="lazy" decoding="async">'
    else:
        link,ico,verb=f'href="{prefix}spaces/{slug}/"','arrow-right','Play'
        photo=lab_picture(slug,prefix,lab['picture'],sizes,True)
    return f'''<a class="lab-card surface{' is-large' if large else ''}" {link} aria-labelledby="{slug}-name" aria-describedby="{slug}-text" data-spotlight data-tilt data-reveal data-cursor="{verb}"><div class="lab-visual" style="view-transition-name:lab-{slug}">{photo}</div><div class="lab-copy"><div><span class="category-label">{E(lab['kind'])}</span><{heading} id="{slug}-name">{unbroken(lab['short'])}</{heading}><p id="{slug}-text">{unbroken(lab['card'])}</p></div><span class="arrow-circle">{icon(ico,18)}</span></div></a>'''

def section_head(number, label, title, link=''):
    return f'<div class="section-head"><div><span class="eyebrow" data-reveal><b>{number}</b>{label}</span><h2 data-split>{split_words(title)}</h2></div>{link}</div>'

def page_intro(number, label, title, text, long=False):
    """long sets a smaller heading, for titles that spell out a topic instead of a two-word phrase."""
    return f'<section class="container page-intro{" is-long" if long else ""}"><span class="eyebrow" data-reveal><b>{number}</b>{label}</span><h1 data-split>{split_words(title)}</h1><p data-reveal>{text}</p></section>'

def json_ld(graph):
    data={'@context':'https://schema.org','@graph':graph}
    return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'

def person_schema():
    return json_ld([
        {'@type':'WebSite','name':PROFILE['name'],'url':SITE_URL},
        {'@type':'Person','name':PROFILE['name'],'url':SITE_URL,'jobTitle':PROFILE['role'],
         'address':{'@type':'PostalAddress','addressLocality':'Nuremberg','addressCountry':'DE'},
         'sameAs':[PROFILE['github'],PROFILE['linkedin'],PROFILE['medium'],PROFILE['huggingface']]}])

def page_schema(name, description, path, trail, about=None, image=None):
    """Structured data for a page below the home page: what it is, whose site it belongs to, and
    its breadcrumb. trail lists (name, path) from the section down to this page; Home goes in front.
    about describes the thing the page is about, such as a project's source code. image is the picture
    (file in assets/) that search results should show: one without a title in it, unlike the preview."""
    crumbs=[{'@type':'ListItem','position':i+1,'name':n,'item':SITE_URL+p} for i,(n,p) in enumerate([('Home','')]+trail)]
    return json_ld([
        {'@type':'WebPage','name':name,'url':SITE_URL+path,'description':description,
         'isPartOf':{'@type':'WebSite','name':PROFILE['name'],'url':SITE_URL},
         'author':{'@type':'Person','name':PROFILE['name'],'url':SITE_URL},
         **({'primaryImageOfPage':f'{SITE_URL}assets/{image}'} if image else {}),**({'about':about} if about else {})},
        {'@type':'BreadcrumbList','itemListElement':crumbs}])

def page(title, active, content, depth=0, description=None, path=None, full_title=None, head='', preview=PREVIEW):
    """path is the page's URL relative to SITE_URL ('' for home); None marks a page search engines should skip.
    preview is the picture for shared links: a file in assets/ and what it shows."""
    pre='../'*depth
    # Links name folders ('projects/'), the address the canonical links and sitemap use, not their index.html.
    home=pre or './'
    full_title=full_title or f'{title} | Srinjoy Ghosh'
    if path is None:
        seo='<meta name="robots" content="noindex">'
    else:
        url=SITE_URL+path
        seo=f'<meta name="robots" content="max-image-preview:large"><link rel="canonical" href="{E(url)}"><meta property="og:url" content="{E(url)}">'
    links=[('Home',''),('Projects','projects/'),('Spaces','spaces/'),('Articles','articles/'),('Contact','contact/')]
    nav=''.join(f'<a href="{pre+url or home}"'+(' aria-current="page"' if active==name else '')+f' style="--i:{i}">{name}</a>' for i,(name,url) in enumerate(links))
    themes=''.join(f'<button type="button" data-theme-set="{key}" aria-pressed="{str(key=="aurora").lower()}" aria-label="{label} accent theme" title="{label}"></button>' for key,label in THEMES)
    description=description or PROFILE['intro']
    brand=f'<a class="brand" href="{home}" aria-label="Srinjoy Ghosh home"><span class="brand-mark" aria-hidden="true">SG</span><span class="brand-name">Srinjoy Ghosh</span></a>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#05060b"><title>{E(full_title)}</title>
<meta name="description" content="{E(description)}"><meta property="og:title" content="{E(full_title)}"><meta property="og:description" content="{E(description)}"><meta property="og:type" content="website"><meta property="og:site_name" content="Srinjoy Ghosh"><meta property="og:image" content="{E(SITE_URL+'assets/'+preview[0])}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(preview[1])}"><meta name="twitter:card" content="summary_large_image">
{seo}{head}
{GA_TAG}
<script>{HEAD_SCRIPT}</script>
<link rel="icon" type="image/svg+xml" href="{pre}assets/favicon.svg"><link rel="preload" href="{pre}assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{pre}assets/styles.css"><script defer src="{pre}assets/fx.js"></script><script defer src="{pre}assets/main.js"></script></head>
<body><a class="skip-link" href="#main">Skip to content</a>
<div class="backdrop" aria-hidden="true"><div class="ambient"><i></i><i></i><i></i></div><canvas class="aurora" data-aurora></canvas><div class="grain"></div></div>
<div class="scroll-progress" aria-hidden="true"></div>
<header class="site-header"><div class="header-pill">{brand}
<nav id="primary-nav" aria-label="Main navigation">{nav}</nav>
<div class="header-tools"><button class="theme-cycle" type="button" data-theme-cycle aria-label="Switch accent theme" title="Switch accent theme"><i></i></button>{external(PROFILE['github'],'GitHub','header-github')}<button class="menu-button" type="button" aria-expanded="false" aria-controls="primary-nav"><span>Menu</span>{icon('menu',18)}</button></div></div></header>
<main id="main" tabindex="-1">{content}</main>
<footer class="site-footer"><div class="container footer-top"><div><a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true">SG</span><span class="brand-name">Srinjoy Ghosh</span></a><p class="footer-tagline">Keep <em>building.</em></p></div><div class="footer-links">{external(PROFILE['github'],'GitHub')}{external(PROFILE['linkedin'],'LinkedIn')}<a class="text-link" href="mailto:{PROFILE['email']}">Email{icon('arrow',18)}</a></div></div>
<div class="footer-wordmark" aria-hidden="true">Srinjoy Ghosh</div>
<div class="container footer-bottom"><span>© <span data-year>2026</span> Srinjoy Ghosh</span><span class="footer-location"><span class="status-dot"></span>Nuremberg, Germany<span class="local-time" data-local-time></span></span><div class="theme-switch" role="group" aria-label="Accent theme">{themes}</div><button class="motion-toggle" aria-pressed="false" type="button">Pause animations</button><a href="#main" class="back-top">Back to top {icon('arrow-up',14)}</a></div></footer>
</body></html>'''

def write(path, html):
    target=ROOT/path
    target.parent.mkdir(parents=True,exist_ok=True)
    # Explicit encoding and newlines keep the output identical on Windows, macOS and Linux.
    with open(target,'w',encoding='utf-8',newline='\n') as f: f.write(html)

def home():
    by_repo={p['repo']:p for p in PROJECTS}
    selected=''.join(project_card(by_repo[repo],i+1,'',True) for i,repo in enumerate(FEATURED))
    labcards=''.join(lab_card(lab,'',CARD_SIZES[i>1],i<2,'h3') for i,lab in enumerate(LABS[:5]))
    stack=[]
    for p in PROJECTS:
        for t in p['tags']:
            if t not in stack: stack.append(t)
    marquee=''.join(f'<span>{E(t)}</span>' for t in stack)
    article_rows=''.join(f'<a class="article-row" href="{a["url"]}" target="_blank" rel="noopener noreferrer" data-reveal data-cursor="Read"><span class="mono article-index">{i+1:02}</span><div><span class="category-label">{a["format"]} / {a["category"]}</span><h3>{a["title"]}</h3></div><span class="arrow-circle">{icon("arrow",20)}</span></a>' for i,a in enumerate(ARTICLES))
    demos=len(LABS)+1
    return f'''<section class="hero"><canvas class="hero-cloud" data-cloud aria-hidden="true"></canvas>
    <div class="container hero-inner"><p class="hero-badge"><span class="status-dot"></span>AI/ML Engineer &amp; Researcher<span class="hero-place"><i aria-hidden="true"></i>Nuremberg, Germany</span></p>
    <h1 class="hero-title" aria-label="Srinjoy Ghosh" data-weight-field><span class="hero-line" aria-hidden="true">{split_chars('Srinjoy')}</span> <span class="hero-line" aria-hidden="true">{split_chars('Ghosh',7)}<span class="ch hero-period" style="--i:12"></span></span></h1>
    <p class="hero-statement">Engineering intelligence.<br><em>From idea to real-world impact.</em></p><p class="hero-description">{PROFILE['intro']}</p>
    <div class="hero-actions">{button('Explore projects','projects/')}{button('Enter the lab','spaces/','secondary','arrow-right')}</div></div>
    <div class="container hero-foot"><span class="scroll-cue mono"><span class="scroll-cue-line"></span>Scroll</span><button class="cloud-label mono" type="button" data-cloud-next hidden><span data-cloud-name>Embedding space</span><span class="cloud-hint">Click to morph</span></button></div></section>
    <div class="marquee" aria-hidden="true" data-marquee><div class="marquee-track">{marquee}{marquee}</div></div>
    <section class="section container">{section_head('01','Selected work','Ideas, built into <em>systems.</em>', '<a class="text-link" href="projects/" data-reveal>All '+str(len(PROJECTS))+' projects'+icon('arrow',18)+'</a>')}<div class="project-grid">{selected}</div></section>
    <section class="section container">{section_head('02','The engineer','Curiosity in. <em>Intelligence out.</em>')}<div class="bento">
      <article class="bento-item bento-bio surface" data-spotlight data-reveal><p class="lead">{E(PROFILE['bio'])}</p><p>{PROFILE['now']}</p><a class="text-link" href="contact/">Let’s connect{icon('arrow',18)}</a></article>
      <div class="bento-item bento-stat surface" data-spotlight data-reveal><strong><span data-count="{len(PROJECTS)}">{len(PROJECTS)}</span></strong><span>Open-source projects</span></div>
      <div class="bento-item bento-stat surface" data-spotlight data-reveal><strong><span data-count="{demos}">{demos:02}</span></strong><span>Interactive demos</span></div>
      <div class="bento-item bento-stat surface" data-spotlight data-reveal><strong><span data-count="5">05</span><i>+</i></strong><span>Years of experience</span></div>
      <div class="bento-item bento-place surface" data-spotlight data-reveal>{icon('location',22)}<span class="category-label">Based in</span><strong>Nuremberg, Germany</strong><span class="local-time mono" data-local-time></span></div>
      <div class="bento-item bento-focus surface" data-spotlight data-reveal><span class="category-label">Focus areas</span><div class="expertise-tags"><span>Agent systems</span><span>Multimodal RAG</span><span>Model optimization</span><span>Applied ML</span></div><p class="bento-signature">Agents. Models. <em>Real-world systems.</em></p></div>
    </div></section>
    <section class="section container is-wide">{section_head('03','Experimental spaces','Less theory. <em>More tinkering.</em>', '<a class="text-link" href="spaces/" data-reveal>Explore all spaces'+icon('arrow',18)+'</a>')}<p class="section-intro" data-reveal>Draw, adjust, run, repeat. Get a feel for the algorithms behind intelligent systems.</p><div class="lab-gallery is-short">{labcards}</div></section>
    <section class="section container">{section_head('04','Field notes','Making complex things <em>click.</em>')}<div class="article-list">{article_rows}</div></section>
    <section class="container"><div class="contact-cta surface" data-spotlight data-reveal><div class="cta-orb" aria-hidden="true"></div><span class="eyebrow">Have something in mind?</span><h2 data-split>{split_words('Let’s build <em>what’s next.</em>')}</h2>{button('Get in touch','contact/')}</div></section>'''

def projects():
    categories=['All','AI agents','ML systems','Developer tools','Data tools']
    counts={c:sum(p['category']==c for p in PROJECTS) for c in categories}
    counts['All']=len(PROJECTS)
    filters=''.join(f'<button class="filter-button" type="button" data-filter="{c}" aria-pressed="{str(c=="All").lower()}">{c}<span>{counts[c]}</span></button>' for c in categories)
    cards=''.join(project_card(p,i+1) for i,p in enumerate(PROJECTS))
    intro=page_intro('01','Built to do','Open-source AI <em>projects.</em>',INTRO_TEXT['Projects'],True)
    return f'''{intro}<section class="container archive-section"><div class="project-toolbar" data-reveal><div class="filters" role="group" aria-label="Filter projects by category">{filters}</div><label class="search-field">{icon('search',18)}<input id="project-search" type="search" placeholder="Search projects…" aria-label="Search projects"></label></div><div class="results-line mono"><span id="result-count" role="status" aria-live="polite">{len(PROJECTS)} projects</span><span>Code / Experiments / Tools</span></div><div class="project-grid">{cards}</div><div class="empty-state surface" id="empty-state" hidden><h2>No matching projects.</h2><p>Try another keyword or clear the filters.</p>{button('Clear filters','','secondary','arrow-right',' id="clear-filters"')}</div></section>'''

def spaces():
    # Two large cards, then rows of three: eight playgrounds leave no gap.
    cards=''.join(lab_card(lab,'../',CARD_SIZES[i>1],i<2) for i,lab in enumerate(LABS+[EXTERNAL_LAB]))
    return f'''<section class="container is-wide lab-intro is-gallery"><span class="eyebrow" data-reveal><b>02</b>Learn by doing</span><h1 data-split>{split_words('Interactive machine learning <em>visualizations.</em>')}</h1><p data-reveal>{INTRO_TEXT['Spaces']}</p></section><section class="container is-wide archive-section"><div class="lab-gallery">{cards}</div></section>'''

def articles():
    cards=''.join(f'''<article class="article-feature surface" data-spotlight data-reveal><div class="article-art">{diagram(a['visual'])}<span class="mono">Field notes / {i+1:02}</span></div><div class="article-feature-copy"><span class="category-label">{a['category']} / {a['format']}</span><h2>{a['title']}</h2><p class="article-subtitle">{a['subtitle']}</p><p>{a['description']}</p>{button('Read '+('on Medium' if i==0 else 'and explore'),a['url'],'secondary','arrow',' target="_blank" rel="noopener noreferrer"')}</div></article>''' for i,a in enumerate(ARTICLES))
    intro=page_intro('03','Field notes','Machine learning, <em>unpacked.</em>',INTRO_TEXT['Articles'],True)
    return f'''{intro}<section class="container archive-section article-features">{cards}</section>'''

def contact():
    email=PROFILE['email']
    intro=page_intro('04','Open a channel','Let’s <em>connect.</em>',INTRO_TEXT['Contact'])
    channels=f'''<div class="contact-channels"><a href="{PROFILE['linkedin']}" target="_blank" rel="noopener noreferrer"><span class="mono">01</span><div><strong>LinkedIn</strong><span>Professional connections</span></div><span class="arrow-circle">{icon('arrow',18)}</span></a><a href="{PROFILE['github']}" target="_blank" rel="noopener noreferrer"><span class="mono">02</span><div><strong>GitHub</strong><span>Explore my code</span></div><span class="arrow-circle">{icon('arrow',18)}</span></a><a href="tel:+4915560812680"><span class="mono">03</span><div><strong>{PROFILE['phone']}</strong><span>Phone</span></div><span class="arrow-circle">{icon('arrow',18)}</span></a></div>'''
    return f'''{intro}<section class="container contact-grid archive-section"><div class="contact-main" data-reveal><span class="eyebrow">Direct line</span><h2>Good things start<br>with a <em>conversation.</em></h2><a class="email-link" href="mailto:{email}"><span>{email}</span>{icon('arrow',26)}</a><div class="contact-buttons">{button('Write an email','mailto:'+email,'primary','mail')}{button('Copy address','','secondary','copy',f' id="copy-email" data-email="{email}"')}</div><p class="copy-status" id="copy-status" role="status" aria-live="polite"></p>{channels}</div><aside class="contact-profile surface" data-spotlight data-tilt data-reveal><div class="profile-glyph" aria-hidden="true">SG</div><span class="eyebrow">The person behind the code</span><h2>Srinjoy Ghosh</h2><p class="profile-role">AI &amp; ML Engineer</p><p>Over five years building intelligent systems. Creator of RICHES, a multimodal, cross-lingual RAG system.</p><div class="location-card">{icon('location',24)}<div><span class="category-label">Based in</span><strong>Nuremberg, Germany</strong><span class="local-time mono" data-local-time></span></div></div></aside></section>'''

def data_table(columns, rows, caption=''):
    """A plain table: the first cell of each row is its heading."""
    head=''.join(f'<th scope="col">{E(c)}</th>' for c in columns)
    body=''.join('<tr>'+f'<th scope="row">{E(r[0])}</th>'+''.join(f'<td>{E(c)}</td>' for c in r[1:])+'</tr>' for r in rows)
    label=f' role="region" aria-label="{E(caption)}" tabindex="0"' if caption else ''
    return f'<div class="table-scroll surface"{label}><table class="data-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def step_list(items):
    """Numbered steps; titles are plain text, bodies may hold links and emphasis."""
    return '<ol class="steps">'+''.join(f'<li class="surface" data-spotlight data-reveal><span class="step-number mono" aria-hidden="true">{i+1:02}</span><h3>{E(t)}</h3><p>{text}</p></li>' for i,(t,text) in enumerate(items))+'</ol>'

def lab_page(lab, i):
    slug=lab['slug'];how=lab['how']
    notice=f'<p class="lab-notice">{E(lab["note"])}</p>' if lab['note'] else ''
    extra=f'''<section class="explainer"><div class="explainer-head"><span class="eyebrow">Which one to use</span><h2>{E(CLUSTERING['title'])}</h2><p>{E(CLUSTERING['intro'])}</p></div>{data_table(CLUSTERING['columns'],CLUSTERING['rows'],CLUSTERING['title'])}</section>''' if slug=='k-means' else ''
    nextlab=LABS[(i+1)%len(LABS)]
    concepts=''.join('<li>'+E(c)+'</li>' for c in lab['concepts'])
    source=f'../../labs/{slug}.html'
    launch=button('Launch playground','','primary','play',f' data-launch-lab="{source}"')
    poster=lab_picture(slug,'../../',lab['picture'],'100vw')
    tools=f'''<div class="lab-tools"><span data-lab-tools hidden><button type="button" data-lab-link>{icon('link',16)}<span aria-live="polite">Copy link</span></button><button type="button" data-lab-full>{icon('expand',16)}<span>Full screen</span></button></span><a href="{source}" target="_blank" rel="noopener">{icon('arrow',16)}<span>New tab</span></a></div>'''
    notes=''.join(f'<p>{n}</p>' for n in how['notes'])
    keys='<p class="lab-keys">Rest your pointer on any control to see what it does. Press <kbd>H</kbd> to see only the picture, and <kbd>?</kbd> for a list of everything.</p>'
    explainer=f'''<section class="explainer"><div class="explainer-head"><span class="eyebrow">The idea</span><h2>{E(how['title'])}</h2><p>{how['intro']}</p></div>{step_list(how['steps'])}<div class="explainer-notes">{notes}</div></section>'''
    return f'''<section class="container is-wide lab-intro has-action"><div><div class="lab-trail"><a class="back-link mono" href="../">{icon('arrow-left',15)}All spaces</a><span class="category-label">{E(lab['kind'])}</span></div><h1 data-split>{split_words(lab['heading'])}</h1><p data-reveal>{E(lab['description'])}</p></div><div class="lab-intro-action" data-reveal>{launch}</div></section><section class="container lab-section"><div class="lab-shell surface"><div class="lab-shell-bar"><span class="lab-shell-name"><span class="status-dot"></span>{E(lab['title'])}</span>{tools}</div><button class="lab-poster" type="button" data-lab-placeholder data-launch-lab="{source}" aria-label="Launch the {E(lab['title'])} playground"><span class="lab-poster-image" style="view-transition-name:lab-{slug}">{poster}</span><span class="lab-poster-play">{icon('play',30)}</span></button><iframe class="lab-frame" title="{lab['title']} interactive playground" data-lab-frame data-height="{lab['height']}" style="height:{lab['height']}px" hidden sandbox="allow-scripts allow-downloads"></iframe><noscript><p><a href="{source}">Open the playground in a new tab.</a></p></noscript></div>{notice}<div class="lab-guide"><div class="surface" data-spotlight><h2>Quick start</h2><p>{lab['controls']}</p>{keys}</div><div class="surface" data-spotlight><h2>What to look for</h2><ul>{concepts}</ul></div></div>{explainer}{extra}<div class="next-lab"><a class="text-link" href="../">{icon('arrow-left',18)}All experiments</a><a class="text-link" href="../{nextlab['slug']}/">Next: {nextlab['short']}{icon('arrow',18)}</a></div></section>'''

def figure(image, eager=False):
    """A screenshot from assets/projects/. Sizes are written out so the page doesn't jump while it loads."""
    loading='fetchpriority="high"' if eager else 'loading="lazy"'
    return f'''<figure class="shot"><div class="shot-frame surface"><img src="../../assets/projects/{image['file']}" width="{image['width']}" height="{image['height']}" alt="{E(image['alt'])}" {loading} decoding="async"></div><figcaption>{E(image['caption'])}</figcaption></figure>'''

def project_section(section):
    kind=section['kind']
    text=f'<p>{E(section["text"])}</p>' if section.get('text') else ''
    if kind=='cards': body='<div class="feature-grid">'+''.join(f'<div class="surface" data-spotlight data-reveal><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t,d in section['items'])+'</div>'
    elif kind=='steps': body=step_list([(t,E(d)) for t,d in section['items']])
    elif kind=='table': body=data_table(section['columns'],section['rows'],section['heading'])
    elif kind=='code': body=f'''<pre class="code-block surface" tabindex="0"><code>{E(section['code'])}</code></pre><p class="after-code">{E(section['after'])}</p>'''
    elif kind=='image': body=figure(section['image'])
    else: body='<div class="explainer-notes">'+''.join(f'<p>{E(p)}</p>' for p in section['paragraphs'])+'</div>'
    return f'<section class="explainer"><div class="explainer-head"><h2>{E(section["heading"])}</h2>{text}</div>{body}</section>'

def project_page(p, details):
    actions=''.join(button(label,url,'primary' if i==0 else 'secondary','arrow',' target="_blank" rel="noopener noreferrer"') for i,(label,url) in enumerate(details['links']))
    slugs=[q for q in PROJECTS if q.get('page')]
    other=slugs[(slugs.index(p)+1)%len(slugs)]
    sections=''.join(project_section(s) for s in details['sections'])
    portrait=' is-portrait' if details['image']['height']>details['image']['width'] else ''
    return f'''<div class="project-hero container{portrait}"><section class="lab-intro"><a class="back-link mono" href="../">{icon('arrow-left',15)}All projects</a><span class="eyebrow" data-reveal>{E(p['category'])}</span><h1 data-split>{split_words(details['heading'])}</h1><p data-reveal>{E(details['description'])}</p><div class="hero-actions project-actions">{actions}</div></section>{figure(details['image'],True)}</div><section class="container lab-section">{sections}<div class="next-lab"><a class="text-link" href="../">{icon('arrow-left',18)}All projects</a><a class="text-link" href="../{other['page']}/">Next: {E(other['name'])}{icon('arrow',18)}</a></div></section>'''

def redirect_stub(path, title):
    """Old address of a renamed page. An instant refresh counts as a permanent redirect for search engines."""
    url=SITE_URL+path
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | Srinjoy Ghosh</title>
<link rel="canonical" href="{E(url)}"><meta http-equiv="refresh" content="0; url=../../{E(path)}"></head>
<body><p>This page has moved to <a href="../../{E(path)}">{E(title)}</a>.</p></body></html>'''

def other_repo_pages():
    # Pages on this host that other repositories publish (project web apps, articles, the external
    # lab). This repo does not build them, but the sitemap at the host root may list them, and the
    # portfolio links to them, so Google should get them in the same list.
    urls=[p['demo'] for p in PROJECTS if p.get('demo')]+[a['url'] for a in ARTICLES]+[EXTERNAL_LAB['url']]
    return [u[len(SITE_URL):] for u in urls if u.startswith(SITE_URL)]

def sitemap(paths):
    urls=''.join(f'<url><loc>{E(SITE_URL+p)}</loc></url>\n' for p in dict.fromkeys(paths))
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'

def build():
    paths=[]
    def publish(path,html):
        # Directory URLs ('projects/') are what GitHub Pages serves for index.html, and what
        # the canonical links and the sitemap both name.
        write(Path(path)/'index.html',html);paths.append(path)
    home_description=f"{PROFILE['name']}, AI/ML engineer and researcher in {PROFILE['location']}. {PROFILE['intro']}"
    publish('',page('AI/ML Engineer & Researcher','Home',home(),0,home_description,'',
                    f"{PROFILE['name']} | {PROFILE['role']}",person_schema()))
    for name,renderer in [('Projects',projects),('Spaces',spaces),('Articles',articles),('Contact',contact)]:
        path=name.lower()+'/'
        publish(path,page(SECTION_TITLES[name],name,renderer(),1,INTRO_TEXT[name],path,
                          head=page_schema(SECTION_TITLES[name],INTRO_TEXT[name],path,[(name,path)]),
                          preview=SPACES_PREVIEW if name=='Spaces' else PREVIEW))
    for p in PROJECTS:
        if not p.get('page'): continue
        details=PROJECT_PAGES[p['page']];path=f"projects/{p['page']}/"
        source={'@type':'SoftwareSourceCode','name':p['name'],'codeRepository':'https://github.com/GhoshSrinjoy/'+p['repo'],
                'author':{'@type':'Person','name':PROFILE['name'],'url':SITE_URL}}
        publish(path,page(details['title'],'Projects',project_page(p,details),2,details['description'],path,
                          head=page_schema(details['title'],details['description'],path,[('Projects','projects/'),(p['name'],path)],source,f"projects/{details['image']['file']}"),
                          preview=(f"previews/{p['page']}.jpg",details['image']['alt'])))
    for i,lab in enumerate(LABS):
        path=f"spaces/{lab['slug']}/"
        publish(path,page(lab['page_title'],'Spaces',lab_page(lab,i),2,lab['description'],path,
                          head=page_schema(lab['page_title'],lab['description'],path,[('Spaces','spaces/'),(lab['title'],path)],image=f"labs/{lab['slug']}-aurora-card.webp"),
                          preview=(f"previews/{lab['slug']}.jpg",lab['picture'])))
        # Renamed labs keep a redirect at their old address. It stays out of `paths`, so out of the sitemap.
        if lab.get('old_slug'): write(Path('spaces')/lab['old_slug']/'index.html',redirect_stub(path,lab['page_title']))
    lost=page_intro('404','Signal lost','Page not <em>found.</em>','This page has moved or doesn’t exist.')
    lost=lost.replace('</section>',button('Back to home','./','primary','arrow-right')+'</section>')
    missing=page('Page not found','',lost)
    write(Path('404.html'),missing.replace('<head>', f'<head><base href="{SITE_URL}">', 1))
    write(Path('sitemap.xml'),sitemap(paths+other_repo_pages()))
    write(Path('robots.txt'),f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n')
    (ROOT/'.nojekyll').touch()
    print(f'Generated {len(paths)} portfolio pages, the 404 page, sitemap.xml and robots.txt.')

if __name__=='__main__':
    build()
