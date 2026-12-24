#!/usr/bin/env python3
"""Haalt de Medisch Contact-columns uit de drie e-books (EPUB in zip) en zet ze in columns_src/<reeks>.json.

Eenmalig gebruikt (BG-76); columns_section.py bouwt de pagina's uit die JSON-bestanden.
Gebruik: python3 make_columns_src.py
"""
import html, io, json, re, zipfile
from pathlib import Path

HERE = Path(__file__).parent
ZIPS = HERE / 'docs' / 'wp-content' / 'uploads' / '2020' / '05'
OUT = HERE / 'columns_src'
REEKSEN = [('uncle-sam-md', 'Uncle-Sam-MD.zip'), ('meester-dokter', 'Meester-Dokter.zip'), ('tjeb-de-gier', 'Tjeb-de-Gier.zip')]
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december']


def tekst(s):
    s = s.replace('\u00ad', '\u00ad')
    s = re.sub(r'\u00ad-?\s*', '', s)          # afbreekstreepjes uit de scan, ook 'ver- langen'
    s = s.replace('\uFFFC', '').replace('\t', ' ')
    s = re.sub(r'[ \u00a0]{2,}', ' ', s)
    s = re.sub(r' ([.,;:!?)])', r'\1', s)
    return s


def bron(regel):
    """'MC nr. 19-8 mei 1987' -> 'Medisch Contact nr. 19, 8 mei 1987'."""
    r = re.sub(r'\s+', ' ', html.unescape(regel)).strip()
    nr = re.search(r'nr\s*\.?\s*(\d+(?:/\d+)?)', r, re.I)
    d = re.search(r'(\d{1,2})\s*(' + '|'.join(MAANDEN) + r')\s*(\d{4})', r, re.I)
    if d:
        datum = f'{int(d.group(1))} {d.group(2).lower()} {d.group(3)}'
    else:
        datum = re.search(r'(19\d\d)', r).group(1)
    return f'Medisch Contact nr. {nr.group(1)}, {datum}', datum


def omzetten(body):
    """EPUB-hoofdstuk (Pages-export) -> schone HTML: alinea's, cursief, vet, lijsten."""
    body = re.sub(r'<span id="[^"]*"/>', '', body)
    body = re.sub(r'</?bdi>', '', body)
    body = re.sub(r'<span class="c\d+ c2">(.*?)</span>', r'<em>\1</em>', body, flags=re.S)
    body = re.sub(r'<span class="c\d+ c17">(.*?)</span>', r'<strong>\1</strong>', body, flags=re.S)
    body = re.sub(r'</?span[^>]*>', '', body)
    body = re.sub(r'<(em|strong)>(\s*)</\1>', r'\2', body)
    body = re.sub(r'<br\s*/?>', '<br>', body)
    blokken = []
    for m in re.finditer(r'<(p|li|ol)\b([^>]*)>(.*?)</\1>', body, flags=re.S):
        tag, attr, inhoud = m.groups()
        if tag == 'ol':
            for li in re.finditer(r'<li class="([^"]*)"[^>]*>(.*?)</li>', inhoud, flags=re.S):
                soort = 'ol' if 'li2' in li.group(1) else 'ul'
                blokken.append((soort, tekst(li.group(2)).strip()))
            continue
        t = tekst(inhoud).strip()
        t = re.sub(r'^(<br>\s*)+|(\s*<br>)+$', '', t)
        if not re.sub(r'<[^>]+>|\s', '', t):
            continue
        if re.search(r'p1[678]', attr) and t.startswith('-'):
            blokken.append(('ul', t.lstrip('- ')))
            continue
        if 'p15' in attr:
            t = f'<em>{t}</em>'
        blokken.append(('p', t))
    uit, lijst = [], None
    for soort, t in blokken:
        if soort in ('ul', 'ol'):
            if lijst != soort:
                if lijst:
                    uit.append(f'</{lijst}>')
                uit.append(f'<{soort}>')
                lijst = soort
            uit.append(f'<li>{t}</li>')
        else:
            if lijst:
                uit.append(f'</{lijst}>')
                lijst = None
            uit.append(f'<p>{t}</p>')
    if lijst:
        uit.append(f'</{lijst}>')
    return '\n'.join(uit)


def slugify(t):
    t = html.unescape(t).lower()
    t = t.translate(str.maketrans('áàäâéèëêíïîóöôúüû', 'aaaaeeeeiiiooouuu'))
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


OUT.mkdir(exist_ok=True)
for reeks, zipnaam in REEKSEN:
    z = zipfile.ZipFile(ZIPS / zipnaam)
    epub = zipfile.ZipFile(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('.epub') and '__MACOSX' not in n))))
    opf = epub.read('OPS/epb.opf').decode('utf-8')
    hoofdstukken = [f'OPS/{c}.xhtml' for c in re.findall(r'idref="(chapter-\d+)"', opf)]
    titel = re.sub(r'<[^>]+>', ' ', epub.read('OPS/titlePageContent.xhtml').decode('utf-8'))
    intro, columns = '', []
    for i, naam in enumerate(hoofdstukken):
        s = epub.read(naam).decode('utf-8')
        b = s[s.find('<body'):]
        h1 = tekst(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', b, re.S).group(1))).strip()
        b = re.sub(r'<h1[^>]*>.*?</h1>', '', b, count=1, flags=re.S)
        if i == 0:   # Introductie, zonder de inhoudsopgave en archieflijst
            b = re.split(r'<p class="[^"]*"[^>]*>\s*(?:Inhoudsopgaven?|Het archief)', b)[0]
            intro = omzetten(b)
            continue
        bronregel = re.search(r'<p class="p1[124]"[^>]*>(?:<span[^/]*/>)?\s*(MC[^<]*)(?:<br/>)?</p>', b, re.I)
        if not bronregel:
            raise SystemExit(f"geen bronregel in {reeks} {naam}: {b[:600]}")
        b = b.replace(bronregel.group(0), '', 1)
        bron_tekst, datum = bron(bronregel.group(1))
        t = html.unescape(re.sub(r'^\d+\s*[:.]\s*', '', h1))
        columns.append(dict(titel=t, slug=slugify(t), bron=bron_tekst, datum=datum, body=omzetten(b)))
    (OUT / f'{reeks}.json').write_text(json.dumps(dict(intro=intro, columns=columns), ensure_ascii=False, indent=1), encoding='utf-8')
    print(reeks, len(columns), 'columns')
