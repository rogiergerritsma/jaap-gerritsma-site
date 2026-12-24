# Overzicht Verhalen (BG-78) met korte verhalen uit de bundels van het Heerlens Schrijfcafé (BG-82).
# Teksten in verhalen_src/<slug>.txt, uit Jaaps archief. Bundel en jaar volgens zijn eigen lijst van publicaties.
# In "Tom Dom" is de naam van zijn vrouw vervangen door "mijn vrouw" (keuze Rogier, 24-12-2026).
VERHAAL_SRC = HERE / 'verhalen_src'
KORTE_VERHALEN = [
    dict(slug='klamkil', titel='Klamkil', jaar='2009', bundel='Woord Beeld',
         inleiding='Een droom in de jungle, tot Roda scoort.'),
    dict(slug='toen-sloeg-ze-haar-armen-om-me-heen', titel='Toen sloeg ze haar armen om me heen', jaar='2010', bundel='Sporen',
         inleiding='Een bezoek aan de rotsgraven van de Toraja op Celebes.'),
    dict(slug='van-woorden-beroofd', titel='Van woorden beroofd', jaar='2011', bundel='Letter & lijn',
         inleiding='Een rollenspel over stemmenhoren, van binnenuit beleefd.'),
    dict(slug='wilde-koeien-korte-hoorns', titel='Wilde koeien, korte hoorns', jaar='2013', bundel='Plek van herinnering',
         inleiding='Een koe op de A2, bij Gronsveld.'),
    dict(slug='tom-dom', titel='Tom Dom', jaar='2015', bundel='Mijn Tijd',
         inleiding='Met de camper vast op een Franse markt.'),
    dict(slug='point-forty-four', titel='Point forty four', jaar='2015', bundel='Mijn Tijd',
         inleiding='Een avond in het Utrechtse studentencafé het Pandje, en wat er twintig jaar later van kwam.'),
    dict(slug='kappers-jacht', titel='Kapper’s jacht', jaar='2015', bundel='Mijn Tijd',
         inleiding='Bij de kapper op de campus van Michigan State University.'),
]
verhaal_paths = []


def verhaal_pagina(v, i):
    alinea = [p.strip() for p in (VERHAAL_SRC / f'{v["slug"]}.txt').read_text(encoding='utf-8').split('\n\n') if p.strip()]
    body = '\n'.join(f'<h2>{html.escape(p[3:])}</h2>' if p.startswith('## ') else f'<p>{html.escape(p)}</p>' for p in alinea)
    vorige = KORTE_VERHALEN[i - 1] if i > 0 else None
    volgende = KORTE_VERHALEN[i + 1] if i + 1 < len(KORTE_VERHALEN) else None
    nav = '<nav class="buren" aria-label="Meer verhalen">'
    nav += (f'<a class="ouder" href="/verhalen/{vorige["slug"]}/"><span class="label">Vorig verhaal</span>{html.escape(vorige["titel"])}</a>'
            if vorige else '<a class="ouder" href="/verhalen/"><span class="label">Verhalen</span>Terug naar het overzicht</a>')
    nav += (f'<a class="nieuwer" href="/verhalen/{volgende["slug"]}/"><span class="label">Volgend verhaal</span>{html.escape(volgende["titel"])}</a>'
            if volgende else '<span></span>')
    nav += '</nav>'
    doc = f'''<article class="tekst verhaal">
<header class="titel"><p class="label">Kort verhaal · {v["jaar"]}</p><h1>{html.escape(v["titel"])}</h1>
<p class="bron">Verschenen in de bundel <em>{html.escape(v["bundel"])}</em> van het Heerlens Schrijfcafé ({v["jaar"]})</p></header>
{body}
</article>
{nav}'''
    path = f'/verhalen/{v["slug"]}/'
    write(path, layout(v['titel'], doc, path, f'{v["titel"]}, kort verhaal van Jaap Gerritsma ({v["jaar"]}). {v["inleiding"]}'))
    verhaal_paths.append(path)


if VERHAAL_SRC.exists():
    for i, v in enumerate(KORTE_VERHALEN):
        verhaal_pagina(v, i)

# Werkmap van Klabbertoet: twee fragmenten uit de map "Bekentenissen aan de walnoot" (bestanden van maart 2018 en augustus 2019).
WALNOOT = '/klabbertoet/bekentenissen-aan-de-walnoot/'
if (VERHAAL_SRC / 'bekentenissen-aan-de-walnoot.txt').exists():
    alinea = [p.strip() for p in (VERHAAL_SRC / 'bekentenissen-aan-de-walnoot.txt').read_text(encoding='utf-8').split('\n\n') if p.strip()]
    body = '\n'.join(f'<h2>{html.escape(p[3:])}</h2>' if p.startswith('## ') else f'<p>{html.escape(p)}</p>' for p in alinea)
    doc = f'''<article class="tekst verhaal">
<header class="titel"><p class="label">Uit de werkmap van Klabbertoet · 2018–2019</p><h1>Bekentenissen aan de walnoot</h1>
<p class="bron">Twee fragmenten uit Jaaps map met deze werktitel. Zo begon het verhaal dat in 2020 als <a href="/klabbertoet/">Klabbertoet</a> verscheen.</p></header>
{body}
<p class="noot">Uit het archief van Jaap, zoals hij het schreef. Het bestand ‘De noot ziek’ is van augustus 2019, ‘De walnoot zagen’ van maart 2018.</p>
</article>
<nav class="buren" aria-label="Klabbertoet"><a class="ouder" href="/klabbertoet/"><span class="label">Het boek</span>Klabbertoet</a><span></span></nav>'''
    write(WALNOOT, layout('Bekentenissen aan de walnoot', doc, WALNOOT, 'Twee fragmenten uit de werkmap van Klabbertoet (2018–2019) van Jaap Gerritsma.'))
    verhaal_paths.append(WALNOOT)

korte_lijst = ''.join(
    f'<li><a href="/verhalen/{v["slug"]}/"><span class="label">{v["jaar"]} · bundel {html.escape(v["bundel"])}</span>'
    f'<span class="lijst-titel">{html.escape(v["titel"])}</span><p class="ex">{html.escape(v["inleiding"])}</p></a></li>'
    for v in KORTE_VERHALEN) if VERHAAL_SRC.exists() else ''

verhalen = f'''<header class="titel"><p class="label">Blog, sprookjes en verhalen</p><h1>Verhalen</h1></header>
<div class="tekst">
<p class="intro">Naast zijn boeken schreef Jaap korte verhalen, voor zijn blog, voor de bundels van het Heerlens Schrijfcafé en sprookjes voor kinderen. Hier staan ze bij elkaar.</p>
<h2 class="sectie"><span class="label">Uit het blog</span></h2>
{post_lijst(posts[:5])}
<p class="meer"><a href="/blog/">Alle {len(posts)} verhalen van het blog (2023–2025)</a></p>
<h2 class="sectie"><span class="label">Korte verhalen</span></h2>
<ul class="lijst verhalen-lijst">{korte_lijst}</ul>
<h2 class="sectie"><span class="label">Uit de werkmap</span></h2>
<ul class="lijst verhalen-lijst">
<li><a href="/klabbertoet/bekentenissen-aan-de-walnoot/"><span class="label">2018–2019 · voor Klabbertoet</span><span class="lijst-titel">Bekentenissen aan de walnoot</span><p class="ex">De zieke notelaar en het vellen van de boom: zo begon Klabbertoet.</p></a></li>
</ul>
<h2 class="sectie"><span class="label">Sprookjes</span></h2>
<ul class="lijst verhalen-lijst">
<li><a href="/opa-vertelt/mijnheer-sjattodo/"><span class="label">Uit Opa vertelt · 2014</span><span class="lijst-titel">Mijnheer Sjattodo</span></a></li>
<li><a href="/sprookjes/"><span class="label">Jaap over sprookjes</span><span class="lijst-titel">Sprookjes</span></a></li>
</ul>
</div>'''
write('/verhalen/', layout('Verhalen', verhalen, '/verhalen/', 'Verhalen en sprookjes van Jaap Gerritsma: zijn blog, korte verhalen, Mijnheer Sjattodo en meer.'))


# Meerlingen in Nigeria: stuk over zijn ere ibeji-tweeling, geschreven voor een blad over meerlingen (bestand april 2011).
MEERLINGEN = '/bittere-maretak/meerlingen-in-nigeria/'
if (VERHAAL_SRC / 'meerlingen-in-nigeria.txt').exists():
    alinea = [p.strip() for p in (VERHAAL_SRC / 'meerlingen-in-nigeria.txt').read_text(encoding='utf-8').split('\n\n') if p.strip()]
    body = '\n'.join(f'<p>{html.escape(p)}</p>' for p in alinea)
    doc = f'''<article class="tekst verhaal">
<header class="titel"><p class="label">Over Bittere maretak · 2011</p><h1>Meerlingen in Nigeria</h1>
<p class="bron">Jaap over de houten tweeling op zijn schoorsteen, geschreven voor een blad over meerlingen.</p></header>
<figure><img src="/assets/tweeling-zaria.jpg" alt="Twee donkere houten beelden, een vrouw en een man, met hoge kappen en kralen om hun hals en polsen" width="1100" height="1320"></figure>
{body}
<p class="noot">Uit het archief van Jaap. Het bestand is van april 2011.</p>
</article>
<nav class="buren" aria-label="Bittere maretak"><a class="ouder" href="/bittere-maretak/"><span class="label">Het boek</span>Bittere maretak</a><span></span></nav>'''
    write(MEERLINGEN, layout('Meerlingen in Nigeria', doc, MEERLINGEN, 'Jaap Gerritsma over zijn Nigeriaanse tweelingbeeldjes en de Yoruba-tweelingencultuur in Bittere maretak.'))
    verhaal_paths.append(MEERLINGEN)
