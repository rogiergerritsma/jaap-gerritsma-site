# Artikelen van Jaap in Medisch Contact (1984-2014), elk als leesbare pagina onder /wetenschap/ (BG-77).
# Bron: artikelen_src/<slug>.txt, OCR van de MC-pdf's, met de hand nagekeken. Opmaak:
#   "> " inleiding, "## " / "### " kop, ">> " citaat, [[box titel]]...[[/box]] kader,
#   [[fig bestand | onderschrift]] figuur, [[html]]...[[/html]] tabel, "## Literatuur" gevolgd door "1. ..." regels.
ART_SRC = HERE / 'artikelen_src'
ARTIKELEN = [
    dict(slug='besliskunde', titel='Besliskunde. Een nieuwe loot aan de boom van het medisch onderwijs',
         auteurs='Dr. J.G.M. Gerritsma en Dr. J.A. Smal', bron='Medisch Contact nr. 6, 10 februari 1984, blz. 179', jaar='1984'),
    dict(slug='computer-als-deus-ex-machina', titel='Computer als deus ex machina?',
         auteurs='Dr. J.G.M. Gerritsma', bron='Medisch Contact nr. 19, 10 mei 1985, blz. 580', jaar='1985'),
    dict(slug='studenten-en-computers', titel='Studenten en computers',
         auteurs='J.G.M. Gerritsma en Mw. M. Kuilboer', bron='Medisch Contact nr. 13, 28 maart 1986, blz. 396', jaar='1986'),
    dict(slug='attitude', titel='Attitude, is dat aan te leren?', ondertitel='Attitude- en persoonlijkheidsvorming in de medische opleiding',
         auteurs='V. Batenburg en J.G.M. Gerritsma', bron='Medisch Contact nr. 35, 31 augustus 1990, blz. 1016', jaar='1990'),
    dict(slug='stemmenhoren', titel='Behandel ‘stemmenhoren’ en niet ‘schizofrenie’',
         ondertitel='Concrete symptomen zijn beter aan te pakken dan hypothetisch ziektebeeld',
         auteurs='Prof. dr. Marius Romme en Dr. Jaap Gerritsma', bron='Medisch Contact, jaargang 69, april 2014', jaar='2014',
         noot='Tekst uit het archief van Jaap, zoals hij die naar Medisch Contact stuurde. De gedrukte versie kan iets afwijken.'),
]
MC_NOOT = ('Overgenomen uit Medisch Contact. De tekst is ingelezen uit het archief van het blad; '
           'opmaak en afbeeldingen kunnen afwijken van het origineel.')
artikel_paths = []


def artikel_html(tekst):
    out, in_box, lit = [], False, False
    for blok in re.split(r'\n\s*\n', tekst.strip()):
        b = blok.strip()
        if not b:
            continue
        if b.startswith('[[html]]'):
            out.append(b.replace('[[html]]', '').replace('[[/html]]', ''))
            continue
        m = re.match(r'\[\[fig (\S+) \| (.*?)\]\]$', b)
        if m:
            out.append(f'<figure class="mc-figuur"><img src="/assets/wetenschap/{m.group(1)}" alt="{html.escape(m.group(2))}">'
                       f'<figcaption>{m.group(2)}</figcaption></figure>')
            continue
        m = re.match(r'\[\[box (.*?)\]\]\s*(.*)$', b, re.S)
        if m:
            out.append(f'<aside class="kader"><p class="label">{html.escape(m.group(1))}</p>')
            in_box = True
            b = m.group(2).strip()
            if not b:
                continue
        sluit = b.endswith('[[/box]]')
        b = b.replace('[[/box]]', '').strip()
        if b.startswith('[[noot]]'):
            out.append(f'<p class="voetnoot">{b[8:]}</p>')
        elif b.startswith('> '):
            out.append(f'<p class="lead">{b[2:]}</p>')
        elif b.startswith('>> '):
            out.append(f'<blockquote><p>{b[3:]}</p></blockquote>')
        elif b.startswith('### '):
            out.append(f'<h3>{b[4:]}</h3>')
        elif b.startswith('## '):
            lit = b[3:] == 'Literatuur'
            out.append(f'<h2>{b[3:]}</h2>' + ('<ol class="literatuur">' if lit else ''))
        elif lit and re.match(r'\d+\.\s', b):
            nr, rest = b.split('.', 1)
            out.append(f'<li value="{nr}">{rest.strip()}</li>')
        elif b:
            out.append(f'<p>{b}</p>')
        if sluit and in_box:
            out.append('</aside>')
            in_box = False
    if lit:
        out.append('</ol>')
    return '\n'.join(out)


def artikel_pagina(a, i):
    tekst = (ART_SRC / f'{a["slug"]}.txt').read_text(encoding='utf-8')
    vorige = ARTIKELEN[i - 1] if i > 0 else None
    volgende = ARTIKELEN[i + 1] if i + 1 < len(ARTIKELEN) else None
    nav = '<nav class="buren" aria-label="Meer artikelen">'
    nav += (f'<a class="ouder" href="/wetenschap/{vorige["slug"]}/"><span class="label">Vorig artikel</span>{html.escape(vorige["titel"])}</a>'
            if vorige else '<a class="ouder" href="/wetenschap/"><span class="label">Wetenschap</span>Terug naar het overzicht</a>')
    nav += (f'<a class="nieuwer" href="/wetenschap/{volgende["slug"]}/"><span class="label">Volgend artikel</span>{html.escape(volgende["titel"])}</a>'
            if volgende else '<span></span>')
    nav += '</nav>'
    doc = f'''<article class="tekst artikel">
<header class="titel"><p class="label">Artikel · {a["jaar"]}</p>
<h1>{html.escape(a["titel"])}</h1>{f'<p class="ondertitel">{html.escape(a["ondertitel"])}</p>' if a.get("ondertitel") else ''}
<p class="bron">{html.escape(a["auteurs"])} · {html.escape(a["bron"])}</p></header>
{artikel_html(tekst)}
<p class="noot">{html.escape(a.get("noot", MC_NOOT))}</p>
</article>
{nav}'''
    path = f'/wetenschap/{a["slug"]}/'
    write(path, layout(a['titel'], doc, path, f'{a["titel"]} — artikel van Jaap Gerritsma in Medisch Contact ({a["jaar"]}).'))
    artikel_paths.append(path)


ARTIKELEN_LIJST = ('<h2>Artikelen in Medisch Contact</h2>\n<p>Een paar van zijn artikelen zijn hier te lezen. Zijn eigen lijst van publicaties tot 1995 staat op <a href="/wetenschap/publicaties/">een aparte pagina</a>.</p>\n'
                   '<ul class="lijst columns-lijst">' + ''.join(
                       f'<li><a href="/wetenschap/{a["slug"]}/"><span class="label">{a["bron"].replace("Medisch Contact ", "MC ")}</span>'
                       f'<span class="lijst-titel">{html.escape(a["titel"])}</span></a></li>' for a in ARTIKELEN) + '</ul>')

if ART_SRC.exists():
    for i, a in enumerate(ARTIKELEN):
        artikel_pagina(a, i)
    if 'wetenschap' in pages:
        body = pages['wetenschap']['body']
        m = re.search(r'(<p>[^<]*Daarnaast schreef hij veel artikelen[^<]*</p>)', body)
        pages['wetenschap']['body'] = (body.replace(m.group(1), m.group(1) + '\n' + ARTIKELEN_LIJST, 1) if m
                                       else body + '\n' + ARTIKELEN_LIJST)


# ---------- publicatielijst (BG-82): zijn eigen lijst tot 1995, overgetypt uit vier foto's ----------
PUB_LINKS = {'Besliskunde. Een nieuwe loot': 'besliskunde', 'Computer als deus ex machina': 'computer-als-deus-ex-machina',
             'Wat verwachten studenten van computers': 'studenten-en-computers'}


def publicaties_pagina():
    bron = ART_SRC / 'publicaties.txt'
    if not bron.exists():
        return
    delen, huidig = [], None
    for regel in bron.read_text(encoding='utf-8').splitlines():
        regel = regel.strip()
        if not regel:
            continue
        if regel.startswith('## '):
            huidig = (regel[3:], []); delen.append(huidig); continue
        tekst = html.escape(regel)
        for sleutel, slug in PUB_LINKS.items():
            if sleutel in regel:
                tekst += f' <a class="lees" href="/wetenschap/{slug}/">Lees het artikel</a>'
        huidig[1].append(f'<li>{tekst}</li>')
    blokken = ''.join(f'<h2>{html.escape(k)}</h2><ul class="publicaties">{"".join(items)}</ul>' for k, items in delen)
    later = ('<h2>Later</h2><ul class="publicaties">'
             '<li>Gerritsma, J.G.M., E. Parry, G. Alabi, R. Verduin: Problem Based Learning in Leprosy and Tuberculosis. E-book, 2001. '
             '<a class="lees" href="/pbl/">Lees het e-book</a></li>'
             '<li>Romme, M., J. Gerritsma: Behandel ‘stemmenhoren’ en niet ‘schizofrenie’. Medisch Contact 69, april 2014. '
             '<a class="lees" href="/wetenschap/stemmenhoren/">Lees het artikel</a></li></ul>')
    doc = f'''<article class="tekst artikel">
<header class="titel"><p class="label">1974–1995</p><h1>Publicaties</h1></header>
<p class="lead">De lijst die Jaap zelf bijhield van zijn boeken en artikelen over medisch onderwijs, zoals hij die typte. Overgenomen van vier foto's uit zijn archief.</p>
{blokken}
{later}
</article>'''
    write('/wetenschap/publicaties/', layout('Publicaties', doc, '/wetenschap/publicaties/',
                                             'Publicatielijst van Jaap Gerritsma over medisch onderwijs, 1974–1995.'))
    artikel_paths.append('/wetenschap/publicaties/')


publicaties_pagina()
