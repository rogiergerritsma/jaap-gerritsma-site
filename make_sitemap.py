#!/usr/bin/env python3
"""Maakt docs/sitemap.xml op basis van de pagina's die echt in docs/ staan.

lastmod = datum van de laatste commit die de pagina wijzigde (git log).
Draai dit na het toevoegen of wijzigen van pagina's, vóór de push:

    python3 make_sitemap.py
"""
import subprocess
from pathlib import Path

BASE = 'https://jaapgerritsma.nl'
DOCS = Path(__file__).parent / 'docs'
SKIP = {'PBL'}  # doorverwijzing, geen eigen pagina


def lastmod(f):
    out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', str(f)],
                         capture_output=True, text=True, cwd=DOCS.parent).stdout.strip()
    return out or None


urls = []
for f in sorted(DOCS.rglob('index.html')):
    rel = f.relative_to(DOCS).parent
    if rel.parts and rel.parts[0] in SKIP:
        continue
    path = '/' if str(rel) == '.' else f'/{rel.as_posix()}/'
    urls.append((path, lastmod(f)))

# home en hoofdpagina's eerst, daarna alfabetisch
volgorde = ['/', '/boeken/', '/blog/', '/pbl/']
urls.sort(key=lambda u: (volgorde.index(u[0]) if u[0] in volgorde else len(volgorde), u[0]))

regels = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, lm in urls:
    regels.append(f'<url><loc>{BASE}{path}</loc>' + (f'<lastmod>{lm}</lastmod>' if lm else '') + '</url>')
regels.append('</urlset>')
(DOCS / 'sitemap.xml').write_text('\n'.join(regels) + '\n', encoding='utf-8')
print(f'{len(urls)} adressen in docs/sitemap.xml')
