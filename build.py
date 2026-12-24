#!/usr/bin/env python3
"""Zet de WordPress-export van jaapgerritsma.nl om naar een statische site.

Gebruik: python3 build.py src/export.xml site/
De beelden (wp-content/uploads) worden apart in site/wp-content/uploads gezet.
Alle oude adressen blijven werken (zelfde paden als in WordPress).
"""
import html, json, re, shutil, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import date

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
HERE = Path(__file__).parent
NS = {'wp': 'http://wordpress.org/export/1.2/',
      'content': 'http://purl.org/rss/1.0/modules/content/'}
BASE = 'https://jaapgerritsma.nl'
# GitHub Pages cannot send response headers, so the CSP and referrer policy go in a <meta> tag.
# (frame-ancestors, HSTS and X-Frame-Options are not possible this way; they need a proxy in front.)
# YouTube embeds (youtube-nocookie.com) are the only external resource.
CSP = "default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; frame-src https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests"
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli',
           'augustus', 'september', 'oktober', 'november', 'december']

SKIP_POSTS = {'welkom-bij-het-blog'}          # standaard WordPress-welkomstbericht
SKIP_PAGES = {'privacybeleid-2', 'blog'}      # geen tracking meer; blog wordt gegenereerd

NAV = [('/', 'Over Jaap'), ('/boeken/', 'Boeken'), ('/verhalen/', 'Verhalen'),
       ('/columns/', 'Columns'), ('/in-de-media/', 'In de media'),
       ('/wetenschap/', 'Wetenschap')]

# Boeken in volgorde van verschijnen (jaartallen uit de pagina "Over Jaap")
BOEKEN = [
    ('het-vliegende-laatje', 'Het vliegende laatje', '2002', 'Sprookjes'),
    ('bittere-maretak', 'Bittere maretak', '2009', 'Roman'),
    ('opa-vertelt', 'Opa vertelt', '2014', 'Fantastische verhalen'),
    ('ontstemde-liefde', 'Ontstemde liefde', '2015', 'Roman'),
    ('klabbertoet', 'Klabbertoet', '2020', 'Roman'),
    ('ongedachte-belevenissen', 'Ongedachte belevenissen', '2022', 'Roman'),
    ('sluitsteen', 'Sluitsteen', '2023', 'Korte verhalen'),
    ('fabeltjesboot', 'De Fabeltjesboot', '2024', 'Fabels'),
]


def nl_datum(s):
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MAANDEN[int(m) - 1]} {y}'


def path_of(link):
    p = link.replace(BASE, '') or '/'
    return p if p.endswith('/') else p + '/'


used_files = set()


def yt(m):
    url = m.group(1)
    vid = re.search(r'(?:youtu\.be/|v=)([\w-]{11})', url).group(1)
    return (f'<figure class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
            f'title="Video" loading="lazy" allow="encrypted-media; picture-in-picture" '
            f'allowfullscreen></iframe></figure>')


def clean(body):
    body = re.sub(r'<figure class="wp-block-embed[^"]*"><div class="wp-block-embed__wrapper">\s*(\S+)\s*</div></figure>', yt, body)
    body = re.sub(r'<!--.*?-->', '', body, flags=re.S)
    body = re.sub(r'\s(?:style|width|height|data-type|data-id|srcset|sizes)="[^"]*"', '', body)

    def keep_class(m):
        keep = [c for c in m.group(1).split() if re.match(r'^(align(left|right|center)|wp-block-gallery|video)$', c)]
        return f' class="{" ".join(keep)}"' if keep else ''
    body = re.sub(r'\sclass="([^"]*)"', keep_class, body)
    # interne links en beelden relatief maken
    body = re.sub(r'https?://(?:www\.)?jaapgerritsma\.nl', '', body)
    body = re.sub(r'Google Sites: <a href="https://sites\.google\.com/gerritsma\.net/problem-based-learning/?">[^<]*</a>', 'online als e-book: <a href="/pbl/">jaapgerritsma.nl/pbl</a>', body)
    body = re.sub(r'(/wp-content/uploads/[^"]+)\.heic', r'\1.jpg', body)  # browsers tonen geen HEIC
    body = body.replace('href="/over-jaap/"', 'href="/"').replace('/sprookjes/het-vliegende-laatje/', '/het-vliegende-laatje/')  # oude adressen
    for f in re.findall(r'/wp-content/uploads/[^"\'\s)<>]+', body):
        used_files.add(f)
    body = re.sub(r'<img ', '<img loading="lazy" ', body)
    body = re.sub(r'<p>\s*(&nbsp;)?\s*</p>', '', body)
    body = re.sub(r'\n{3,}', '\n\n', body)
    # losse regels zonder <p> (oudere berichten) netjes in alinea's
    if '<p' not in body:
        body = ''.join(f'<p>{x.strip()}</p>\n' for x in re.split(r'\n\s*\n', body) if x.strip())
    return body.strip()


def excerpt(body, n=32):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    words = t.split()
    return ' '.join(words[:n]) + (' …' if len(words) > n else '')


def first_img(body):
    m = re.search(r'<img[^>]+src="([^"]+)"', body)
    return m.group(1) if m else None


# ---------- kruimelpad (BG-78) ----------
# Elke pagina hoort bij een van de zes menukopjes. kruimels() geeft de bovenliggende pagina's,
# van menukopje naar beneden; de huidige pagina komt er in layout() achter.
def kruimels(path):
    boek = {f'/{b[0]}/': b[1] for b in BOEKEN}
    if path in ('/', '/404/') or path in [h for h, _ in NAV]:
        return []
    if path in boek:
        return [('/boeken/', 'Boeken')]
    if path.startswith('/opa-vertelt/'):
        return [('/boeken/', 'Boeken'), ('/opa-vertelt/', 'Opa vertelt')]
    if path in ('/blog/', '/sprookjes/'):
        return [('/verhalen/', 'Verhalen')]
    if re.match(r'/\d{4}/', path):
        return [('/verhalen/', 'Verhalen'), ('/blog/', 'Blog')]
    if path.startswith('/columns/'):
        reeks = next((r for r in REEKSEN if path.startswith(f'/columns/{r["slug"]}/')), None)
        return [('/columns/', 'Columns')] + ([(f'/columns/#{reeks["slug"]}', reeks['titel'])] if reeks else [])
    if path == '/pbl/':
        return [('/wetenschap/', 'Wetenschap')]
    if path.startswith('/pbl/'):
        return [('/wetenschap/', 'Wetenschap'), ('/pbl/', 'Problem Based Learning')]
    if path.startswith('/wetenschap/'):
        return [('/wetenschap/', 'Wetenschap')]
    if path == '/hoe-schrijft-de-schrijver/':
        return [('/in-de-media/', 'In de media')]
    return []


def kruimel_html(path, title):
    ks = kruimels(path)
    if not ks:
        return ''
    li = ''.join(f'<li itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">'
                 f'<a itemprop="item" href="{h}"><span itemprop="name">{html.escape(t)}</span></a>'
                 f'<meta itemprop="position" content="{i + 1}"></li>' for i, (h, t) in enumerate(ks))
    kort = title.split('. ')[0] if len(title) > 40 and '. ' in title else title
    li += f'<li aria-current="page">{html.escape(kort)}</li>'
    return (f'<nav class="kruimel" aria-label="Kruimelpad"><ol itemscope itemtype="https://schema.org/BreadcrumbList">'
            f'{li}</ol></nav>\n')


def sectie_van(path):
    ks = kruimels(path)
    return ks[0][0] if ks else path


def layout(title, content, path, desc='', bodyclass=''):
    sectie = sectie_van(path)
    navhtml = ''.join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == sectie else ""}>{t}</a>'
        for h, t in NAV)
    content = kruimel_html(path, title) + content
    full_title = 'Jaap Gerritsma' if path == '/' else f'{title} · Jaap Gerritsma'
    desc = html.escape(desc or 'Jaap Gerritsma (1942–2025), medisch wetenschapper en schrijver.')
    return f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<link rel="preload" href="/assets/fonts/newsreader-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
</head>
<body class="{bodyclass}">
<a class="skip" href="#inhoud">Naar de inhoud</a>
<header class="kop">
  <div class="kop-binnen">
    <a class="merk" href="/"><span class="merk-naam">Jaap Gerritsma</span><span class="merk-jaren">1942 – 2025</span></a>
    <nav aria-label="Hoofdmenu">{navhtml}</nav>
  </div>
</header>
<main id="inhoud">
{content}
</main>
<footer class="voet">
  <p class="voet-naam">Jaap Gerritsma <span>1942 – 2025</span></p>
  <p>Deze site wordt in zijn herinnering bewaard door zijn familie.</p>
</footer>
</body>
</html>
'''


def write(path, doc):
    target = OUT / path.lstrip('/') / 'index.html' if path.endswith('/') else OUT / path.lstrip('/')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding='utf-8')


# ---------- inlezen ----------
ch = ET.parse(SRC).getroot().find('channel')
pages, posts = {}, []
for it in ch.findall('item'):
    pt = it.findtext('wp:post_type', namespaces=NS)
    if it.findtext('wp:status', namespaces=NS) != 'publish' or pt not in ('page', 'post'):
        continue
    slug = it.findtext('wp:post_name', namespaces=NS)
    rec = dict(
        title=html.unescape(it.findtext('title') or '').strip(),
        slug=slug, path=path_of(it.findtext('link')),
        date=it.findtext('wp:post_date', namespaces=NS),
        body=clean(it.findtext('content:encoded', namespaces=NS) or ''),
        comments=[dict(author=c.findtext('wp:comment_author', namespaces=NS),
                       date=c.findtext('wp:comment_date', namespaces=NS),
                       text=c.findtext('wp:comment_content', namespaces=NS))
                  for c in it.findall('wp:comment', namespaces=NS)
                  if c.findtext('wp:comment_approved', namespaces=NS) == '1'
                  and c.findtext('wp:comment_type', namespaces=NS) not in ('pingback', 'trackback')])
    if pt == 'page':
        if slug not in SKIP_PAGES:
            pages[slug] = rec
    elif slug not in SKIP_POSTS:
        posts.append(rec)
posts.sort(key=lambda p: p['date'], reverse=True)


def comments_html(cs):
    if not cs:
        return ''
    items = ''.join(
        f'<li><p class="reactie-kop"><strong>{html.escape(c["author"])}</strong> · {nl_datum(c["date"])}</p>'
        f'{"".join(f"<p>{html.escape(html.unescape(x))}</p>" for x in c["text"].split(chr(10)) if x.strip())}</li>'
        for c in cs)
    return f'<section class="reacties"><h2>Reacties van lezers</h2><ol>{items}</ol></section>'


# ---------- boeken-kaartjes ----------
OMSLAG = {'sluitsteen': '/assets/omslag-sluitsteen.jpg', 'klabbertoet': '/assets/omslag-klabbertoet.jpg'}


def boek_kaart(slug, titel, jaar, soort):
    p = pages.get(slug)
    img = OMSLAG[slug] if slug in OMSLAG else (first_img(p['body']) if p else None)
    href = p['path'] if p else f'/{slug}/'
    cover = f'<img src="{img}" alt="Omslag {html.escape(titel)}" loading="lazy">' if img else f'<span class="omslag-leeg"><span>{titel}</span><span class="omslag-auteur">Jaap Gerritsma</span></span>'
    return (f'<a class="boek" href="{href}"><span class="omslag">{cover}</span>'
            f'<span class="label">{jaar} · {soort}</span><span class="boek-titel">{titel}</span></a>')


boeken_grid = '<div class="boeken">' + ''.join(boek_kaart(*b) for b in reversed(BOEKEN)) + '</div>'


def post_lijst(ps, kort=False):
    out = ['<ul class="lijst">']
    for p in ps:
        ex = '' if kort else f'<p class="ex">{html.escape(excerpt(p["body"]))}</p>'
        out.append(f'<li><a href="{p["path"]}"><span class="label">{nl_datum(p["date"])}</span>'
                   f'<span class="lijst-titel">{html.escape(p["title"])}</span>{ex}</a></li>')
    out.append('</ul>')
    return ''.join(out)


# ---------- home ----------
over = pages.pop('over-jaap', None) or next(p for p in pages.values() if p['path'] == '/')
pages = {k: v for k, v in pages.items() if v['path'] != '/'}
portret = first_img(over['body'])
over_body = re.sub(r'<figure[^>]*>(?:(?!</figure>).)*' + re.escape(portret) + r'.*?</figure>', '', over['body'], count=1, flags=re.S) if portret else over['body']
# de losse 'Kijk/Luister ... hier'-regels vervangen door een eigen blok met de radiofragmenten
over_body = re.sub(r'<hr/>\s*(?:<p>(?:Kijk|Luister)[^\n]*?</p>\s*)+', '<hr/>\n', over_body)
media = pages.get('in-de-media')
# Radio L1, januari 2015: de twee delen samengevoegd tot één bestand (BG-80).
# De twee delen lopen naadloos in elkaar over (deel 2 begint op 363,1 s). Golfvorm (120 balken) berekend uit het mp3-bestand.
RADIO = '/assets/audio/opa-vertelt-l1-2015.mp3'
RADIO_DUUR = 659.5
RADIO_GOLF = "[0.76, 0.72, 0.51, 0.65, 0.66, 0.67, 0.6, 0.58, 0.7, 0.71, 0.66, 0.73, 0.7, 0.73, 0.68, 0.89, 0.78, 0.88, 0.77, 0.78, 0.73, 0.77, 0.63, 0.63, 0.66, 0.74, 0.8, 0.83, 0.89, 0.7, 0.75, 0.64, 0.69, 0.74, 0.72, 0.72, 0.9, 0.74, 0.67, 0.83, 0.69, 0.55, 0.64, 0.64, 0.58, 0.83, 0.83, 0.79, 0.81, 0.77, 0.89, 0.81, 0.63, 0.6, 1.0, 0.93, 0.84, 0.78, 0.64, 0.6, 0.68, 0.7, 0.71, 0.84, 0.83, 0.63, 0.6, 0.67, 0.67, 0.67, 0.8, 0.65, 0.74, 0.65, 0.79, 0.7, 0.7, 0.68, 0.8, 0.71, 0.71, 0.7, 0.81, 0.74, 0.78, 0.69, 0.82, 0.67, 0.67, 0.69, 0.61, 0.77, 0.69, 0.65, 0.84, 0.8, 0.75, 0.67, 0.64, 0.67, 0.71, 0.78, 0.7, 0.8, 0.67, 0.67, 0.9, 0.92, 0.83, 0.74, 0.86, 0.79, 0.62, 0.63, 0.74, 0.71, 0.83, 0.74, 0.97, 0.64]"
RADIO_SPELER = f'''    <div class="radiospeler" data-duur="{RADIO_DUUR}" data-golf="{html.escape(RADIO_GOLF)}">
      <div class="speler">
        <button class="grootspeel" type="button" aria-label="Afspelen of pauzeren">
          <svg class="ic-speel" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg>
          <svg class="ic-pauze" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4h4v16H7zM13 4h4v16h-4z" fill="currentColor"/></svg>
        </button>
        <div class="golfvak">
          <div class="nu"><span>Opa vertelt<span class="breed"> · Radio L1</span></span><span class="tijd">0:00</span></div>
          <div class="golf" aria-hidden="true"></div>
        </div>
      </div>
      <audio preload="metadata" src="{RADIO}"></audio>
    </div>
'''
radio_blok = f'''<section class="blok smal">
  <h2 class="sectie"><span class="label">Op de radio</span></h2>
  <div class="tekst radio">
    <p>In januari 2015 ging Radio L1 met Jaap in gesprek over <a href="/opa-vertelt/">Opa vertelt</a>, moderne sprookjes met een wijze les.</p>
{RADIO_SPELER}    <p class="meer"><a href="/in-de-media/">Meer in de media, ook over Ontstemde liefde</a></p>
  </div>
</section>'''
over_body = re.sub(r'(Het vliegende Laatje(?:&nbsp;|\s)*)\(\s*2001\)', r'\1(2002)', over_body)  # jaar volgens het boek
home = f'''
<section class="held">
  <div class="held-tekst">
    <p class="label">Medisch wetenschapper en schrijver</p>
    <h1>Jaap Gerritsma</h1>
    <p class="jaren">1942 – 2025</p>
  </div>
  {f'<img class="portret" src="{portret}" alt="Jaap Gerritsma">' if portret else ''}
</section>
{(HERE / 'leven_sectie.html').read_text(encoding='utf-8')}
<article class="tekst">{over_body}</article>
<section class="blok">
  <h2 class="sectie"><span class="label">Boeken</span></h2>
  {boeken_grid}
</section>
<section class="blok smal">
  <h2 class="sectie"><span class="label">Laatst geschreven</span></h2>
  {post_lijst(posts[:5])}
  <p class="meer"><a href="/blog/">Alle {len(posts)} verhalen en columns</a></p>
</section>
{radio_blok}'''
CSS_SITE = '<link rel="stylesheet" href="/assets/site.css">'
write('/', layout('Over Jaap', home, '/', bodyclass='home')
      .replace(CSS_SITE, CSS_SITE + '\n<link rel="stylesheet" href="/assets/leven.css">', 1)
      .replace('</body>', '<script src="/assets/leven.js"></script>\n<script src="/assets/radio.js"></script>\n</body>', 1))

# ---------- boeken ----------
write('/boeken/', layout('Boeken', f'''
<header class="titel"><p class="label">Romans, sprookjes en verhalen</p><h1>Boeken</h1></header>
{boeken_grid}
<p class="meer tekst"><a href="/hoe-schrijft-de-schrijver/">Hoe schrijft de schrijver? Jaap over zijn manier van werken</a></p>
<p class="meer tekst"><a href="/sprookjes/">Over de sprookjes</a></p>''', '/boeken/', 'De boeken van Jaap Gerritsma.'))
SCHRIJVER = '/hoe-schrijft-de-schrijver/'
write(SCHRIJVER, layout('Hoe schrijft de schrijver?', (HERE / 'schrijver_sectie.html').read_text(encoding='utf-8'), SCHRIJVER,
                        'Jaap Gerritsma over zijn manier van schrijven: sigaren, afzondering, eerste zinnen en kritiek.')
      .replace(CSS_SITE, CSS_SITE + '\n<link rel="stylesheet" href="/assets/schrijver.css">', 1))

# ---------- blog ----------
per_jaar = {}
for p in posts:
    per_jaar.setdefault(p['date'][:4], []).append(p)
blog = '<header class="titel"><p class="label">Verhalen en columns</p><h1>Blog</h1></header>'
blog += '<p class="intro tekst">Jaap schreef zo nu en dan een verhaal op zijn blog. Hier staan ze allemaal, de nieuwste bovenaan.</p>'
for jaar, ps in per_jaar.items():
    blog += f'<section class="jaar"><h2 class="sectie"><span class="label">{jaar}</span></h2>{post_lijst(ps)}</section>'
write('/blog/', layout('Blog', blog, '/blog/', 'Verhalen en columns van Jaap Gerritsma.'))

# ---------- verhalen (BG-78): blog, sprookjes en het sprookje uit Opa vertelt op één plek ----------
verhalen = f'''<header class="titel"><p class="label">Blog, sprookjes en verhalen</p><h1>Verhalen</h1></header>
<div class="tekst">
<p class="intro">Naast zijn boeken schreef Jaap korte verhalen voor zijn blog en sprookjes voor kinderen. Hier staan ze bij elkaar.</p>
<h2 class="sectie"><span class="label">Uit het blog</span></h2>
{post_lijst(posts[:5])}
<p class="meer"><a href="/blog/">Alle {len(posts)} verhalen van het blog (2023–2025)</a></p>
<h2 class="sectie"><span class="label">Sprookjes</span></h2>
<ul class="lijst verhalen-lijst">
<li><a href="/opa-vertelt/mijnheer-sjattodo/"><span class="label">Uit Opa vertelt · 2014</span><span class="lijst-titel">Mijnheer Sjattodo</span></a></li>
<li><a href="/sprookjes/"><span class="label">Jaap over sprookjes</span><span class="lijst-titel">Sprookjes</span></a></li>
</ul>
</div>'''
write('/verhalen/', layout('Verhalen', verhalen, '/verhalen/', 'Verhalen en sprookjes van Jaap Gerritsma: zijn blog, Mijnheer Sjattodo en meer.'))

# ---------- berichten ----------
for i, p in enumerate(posts):
    nieuwer = posts[i - 1] if i > 0 else None
    ouder = posts[i + 1] if i + 1 < len(posts) else None
    nav = '<nav class="buren" aria-label="Meer verhalen">'
    nav += f'<a class="ouder" href="{ouder["path"]}"><span class="label">Vorige</span>{html.escape(ouder["title"])}</a>' if ouder else '<span></span>'
    nav += f'<a class="nieuwer" href="{nieuwer["path"]}"><span class="label">Volgende</span>{html.escape(nieuwer["title"])}</a>' if nieuwer else '<span></span>'
    nav += '</nav>'
    doc = f'''<article class="tekst">
<header class="titel"><p class="label">{nl_datum(p["date"])}</p><h1>{html.escape(p["title"])}</h1></header>
{p["body"]}
</article>
{comments_html(p["comments"])}
{nav}'''
    write(p['path'], layout(p['title'], doc, p['path'], excerpt(p['body'], 25)))

def met_tijdlijn(page):
    """Zet tijdlijn en reiskaart (ontstemde_liefde_sectie.html) voor de lezersreacties."""
    sectie = (HERE / 'ontstemde_liefde_sectie.html').read_text(encoding='utf-8')
    page = page.replace('<blockquote>', '</article>\n' + sectie + '\n<article class="tekst">\n<h2>Lezers over het boek</h2>\n<blockquote>', 1)
    page = page.replace('<link rel="stylesheet" href="/assets/site.css">',
                        '<link rel="stylesheet" href="/assets/site.css">\n<link rel="stylesheet" href="/assets/tijdlijn.css">', 1)
    return page.replace('</body>', '<script src="/assets/tijdlijn.js"></script>\n</body>', 1)


def met_maretak(page):
    """Zet tijdlijn, foto en reiskaart (bittere_maretak_sectie.html) voor de lezersreacties."""
    sectie = (HERE / 'bittere_maretak_sectie.html').read_text(encoding='utf-8')
    page = page.replace('<section class="reacties">', sectie + '<section class="reacties">', 1)
    css = '<link rel="stylesheet" href="/assets/site.css">'
    page = page.replace(css, css + ''.join(f'\n<link rel="stylesheet" href="/assets/{n}.css">' for n in ('tijdlijn', 'maretak')), 1)
    return page.replace('</body>', '<script src="/assets/tijdlijn.js"></script>\n</body>', 1)


L1_RADIO = 'https://www.l1.nl/kijk/2385412/jaap-gerritsma-over-zijn-boek-ontstemde-liefde-op-l1-radio'
L1_TEKST = f'''<p><a href="{L1_RADIO}" target="_blank" rel="noopener">Luister "Jaap Gerritsma over zijn boek 'Ontstemde liefde' op L1 Radio"</a> (3 juni 2015)</p>

<p>Op 11 juni 2015 was Jaap te gast in <a href="https://www.l1.nl/kijk/2386145/avondgasten-over-schizofrenie" target="_blank" rel="noopener">AvondGasten op L1 TV</a>, in een gesprek over schizofrenie. De video staat niet meer op die pagina.</p>'''


def zonder_l1_links(body):
    """Oude l1.nl-links zijn dood (24-12-2026). Radio-item staat op een nieuw adres, de tv-video niet meer."""
    body = re.sub(r'<p><a href="http://www\.l1\.nl/video/[^>]*>.*?</a></p>',
                  lambda m: L1_TEKST, body, flags=re.S)
    body = re.sub(r'<p><a href="http://www\.l1\.nl/nieuws/288352[^>]*>.*?</a></p>\s*', '', body, flags=re.S)
    return re.sub(r'<a href="http://www\.l1\.nl/[^>]*>(.*?)</a>', r'\1', body, flags=re.S)


def klabbertoet_body(body):
    """Dode links weg (TIC-shop, boekenroute.nl, Leestafel; 24-12-2026). De opdrachtfoto staat in klabbertoet_sectie.html."""
    body = re.sub(r'<br\s*/?>\s*<a [^>]*boekenroute\.nl/[^>]*>.*?</a>\s*<br\s*/?>\s*Of bij de uitgever zelf <a [^>]*ticshop\.nl/[^>]*>.*?</a>\s*',
                  '', body, flags=re.S)
    body = re.sub(r'<p>Lees de recensie van de Leestafel <a [^>]*>.*?</a></p>\s*', '', body, flags=re.S)
    return re.sub(r'<figure[^>]*><a [^>]*IMG_0253[^>]*>.*?</figure>\s*', '', body, flags=re.S)


def met_klabbertoet(page):
    """Zet het ontstaan van het boek (klabbertoet_sectie.html) onder de tekst."""
    sectie = (HERE / 'klabbertoet_sectie.html').read_text(encoding='utf-8')
    page = page.replace('</article>', '</article>\n' + sectie, 1)
    css = '<link rel="stylesheet" href="/assets/site.css">'
    return page.replace(css, css + ''.join(f'\n<link rel="stylesheet" href="/assets/{n}.css">' for n in ('tijdlijn', 'klabbertoet')), 1)


# ---------- artikelen Medisch Contact (BG-77) ----------
exec((HERE / 'artikelen_section.py').read_text(encoding='utf-8'))

# ---------- columns Medisch Contact (eigen pagina per column) ----------
exec((HERE / 'columns_section.py').read_text(encoding='utf-8'))

MEDIA_STUDIO = '''<figure class="studio"><img src="/wp-content/uploads/2015/01/opa_vertelt.jpg" alt="Jaap Gerritsma in de studio van L1 met Opa vertelt" width="1000" height="750">
<figcaption>Jaap Gerritsma in de studio van L1</figcaption></figure>
'''
MEDIA_INTERVIEW = '''
<hr/>
<p><strong>Interview</strong><br><a href="/hoe-schrijft-de-schrijver/">Hoe schrijft de schrijver?</a> In mei 2020, rond het verschijnen van Klabbertoet, beantwoordde Jaap vragen van zijn uitgever over zijn manier van schrijven.</p>'''

# ---------- pagina's ----------
for slug, p in pages.items():
    if slug == 'klabbertoet':
        p['body'] = klabbertoet_body(p['body'])
    if slug == 'in-de-media':
        p['body'] = zonder_l1_links(p['body'])
        p['body'] = re.sub(r'<p>Deel 1:</p>\s*<figure><audio[^>]*>.*?</audio></figure>\s*<p>Deel 2:</p>\s*<figure><audio[^>]*>.*?</audio></figure>\s*'
                           r'<p>Jaap Gerritsma in de studio van L1</p>\s*<figure class="alignleft">.*?</figure>',
                           lambda m: MEDIA_STUDIO + RADIO_SPELER, p['body'], count=1, flags=re.S)
        p['body'] += MEDIA_INTERVIEW
    doc = f'''<article class="tekst">
<header class="titel"><h1>{html.escape(p["title"])}</h1></header>
{p["body"]}
</article>
{comments_html(p["comments"])}'''
    page = layout(p['title'], doc, p['path'], excerpt(p['body'], 25))
    if slug == 'ontstemde-liefde':
        page = met_tijdlijn(page)
    if slug == 'bittere-maretak':
        page = met_maretak(page)
    if slug == 'klabbertoet':
        page = met_klabbertoet(page)
    if slug == 'columns' and COL_SRC.exists():
        page = met_columns(page)
    if 'radiospeler' in page:
        page = page.replace('</body>', '<script src="/assets/radio.js"></script>\n</body>', 1)
    write(p['path'], page)

# ---------- e-book PBL ----------
exec((HERE / 'pbl_section.py').read_text(encoding='utf-8'))

# ---------- 404, sitemap, overige ----------
(OUT / '404.html').write_text(layout('Niet gevonden', '''<article class="tekst">
<header class="titel"><h1>Deze pagina bestaat niet meer</h1></header>
<p>Misschien is het adres veranderd. Begin bij <a href="/">Over Jaap</a> of kijk in het <a href="/blog/">overzicht van alle verhalen</a>.</p>
</article>''', '/404/'), encoding='utf-8')
urls = ['/', '/boeken/', SCHRIJVER, '/verhalen/', '/blog/'] + [p['path'] for p in pages.values()] + [p['path'] for p in posts] + pbl_paths + column_paths + artikel_paths
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + ''.join(f'<url><loc>{BASE}{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
(OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
(OUT / 'CNAME').write_text('jaapgerritsma.nl\n')
(OUT / '.nojekyll').write_text('')
shutil.copytree(HERE / 'assets', OUT / 'assets', dirs_exist_ok=True)
UPL = HERE / 'zip_in'
if UPL.exists():
    for f in used_files:
        src = UPL / f.replace('/wp-content/uploads/', '')
        dst = OUT / f.lstrip('/')
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
(OUT.parent / 'used_uploads.json').write_text(json.dumps(sorted(used_files), indent=1))
print(f'{len(pages)} pagina\'s, {len(posts)} berichten, {len(used_files)} beeldverwijzingen')

# ---------- relatieve paden: werkt zowel op jaapgerritsma.nl als op een tijdelijk adres ----------
import os
for f in OUT.rglob('*.html'):
    if f.name == '404.html':
        continue
    rel = os.path.relpath(OUT, f.parent).replace(os.sep, '/')
    pre = '' if rel == '.' else rel + '/'
    s = f.read_text(encoding='utf-8')
    def fix(m):
        attr, path = m.group(1), m.group(2)
        if path.startswith('//'):
            return m.group(0)
        target = path.lstrip('/')
        if target == '' or target.endswith('/'):
            target += 'index.html'
        return f'{attr}="{pre}{target}"'
    s = re.sub(r'(href|src)="(/[^"]*)"', fix, s)
    f.write_text(s, encoding='utf-8')
