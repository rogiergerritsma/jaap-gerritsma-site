# Wordt door build.py uitgevoerd (exec) met dezelfde variabelen: HERE, pages, layout, write, html, json, re.
# Medisch Contact-columns: elke column een eigen pagina, de pagina Columns als overzicht per reeks (BG-76).
# Bron: columns_src/<reeks>.json, gemaakt met make_columns_src.py uit de e-books.

COL_SRC = HERE / 'columns_src'
UPLOADS = '/wp-content/uploads/2020/05/'
# Op volgorde van verschijnen. Lepra in Nigeria heeft nog geen bron: die staat als 'binnenkort' in het overzicht.
REEKSEN = [
    dict(slug='uncle-sam-md', titel='Uncle Sam MD', jaren='1987', zip='Uncle-Sam-MD.zip'),
    dict(slug='meester-dokter', titel='Meester Dokter', jaren='1988–1990', zip='Meester-Dokter.zip'),
    dict(slug='lepra-in-nigeria', titel='Lepra in Nigeria', jaren='1991–1992', zip=None),
    dict(slug='tjeb-de-gier', titel='Tjeb de Gier', jaren='1994–1996', zip='Tjeb-de-Gier.zip'),
]
column_paths = []

# Foto's uit Jaaps dia-verzameling bij een reeks (BG-79)
REEKS_FOTO = {
    'lepra-in-nigeria': ('/assets/columns/nigeria-bureau.jpg', 'Jaap aan zijn bureau in Nigeria. Dia uit zijn verzameling.'),
}

# Lepra in Nigeria volgens de jaarregisters van Medisch Contact 1991 (46e jaargang) en 1992 (47e jaargang).
# Alleen gebruikt zolang columns_src/lepra-in-nigeria.json ontbreekt; de teksten staan sinds 24-12-2026 in dat bestand (OCR van de MC-pdf's).
LEPRA = [('Prof. P', '36', '1991', 1048), ('Lagos', '41', '1991', 1202), ('Mrs. B', '42', '1991', 1257),
         ('Malaria', '44', '1991', 1328), ('Orde en tucht', '45', '1991', 1356), ('Zelfwerkzaamheid', '46', '1991', 1392),
         ('In de leprakliniek', '47', '1991', 1428), ('De dood voor de dood', '48', '1991', 1456),
         ('Bureaucratie en corruptie', '49', '1991', 1487), ('Naar de ‘out-patient clinics’', '50', '1991', 1524),
         ('Geneeskunde in de verste verte', '51/52', '1991', 1558), ('‘Tacit knowledge’', '1', '1992', 19),
         ('Epiloog', '2', '1992', 55)]

TIJDLIJN = '''<section class="ontstaan columns-tijdlijn" aria-labelledby="tijdlijn-kop">
<header class="ontstaan-titel"><h2 id="tijdlijn-kop">Tien jaar columns</h2><p>Waar Jaap was toen hij ze schreef, van Michigan tot Londen.</p></header>
<ol class="tijdlijn">
<li><span class="wanneer">1986</span><div><h3>Naar Michigan</h3><p>Michigan State University vraagt Jaap als gasthoogleraar. Hij werkt mee aan een examen voor artsen in de spoedeisende geneeskunde. Medisch Contact vraagt hem om er columns over te schrijven.</p></div></li>
<li class="groot"><span class="wanneer">1987</span><div><h3><a href="#uncle-sam-md">Uncle Sam MD</a></h3><p>Elke week een column, van januari tot juni: 24 stukken over Amerika, de geneeskunde en het onderwijs daar.</p></div></li>
<li class="groot"><span class="wanneer">1988–1990</span><div><h3><a href="#meester-dokter">Meester Dokter</a></h3><p>Terug in Utrecht schrijft hij over de opleiding tot arts. De zestiende en laatste verschijnt op 12 januari 1990. Onder zijn eigen lijstje van deze columns schreef Jaap: ‘En toen ben ik vertrokken!’</p></div></li>
<li class="groot"><span class="wanneer">1991–1992</span><div><h3><a href="#lepra-in-nigeria">Lepra in Nigeria</a></h3><p>Dertien columns uit Nigeria, waar hij helpt een opleiding op te zetten voor de bestrijding van lepra en tuberculose. Van het eerste bezoek aan Lagos tot een tweede reis, bijna een jaar later.</p></div></li>
<li class="groot"><span class="wanneer">1994–1996</span><div><h3><a href="#tjeb-de-gier">Tjeb de Gier</a></h3><p>Vanuit de London School of Hygiene and Tropical Medicine, onder een schuilnaam naar zijn zonen Tjebbo en Rogier.</p></div></li>
</ol>
</section>'''


def met_columns(page):
    """Tijdlijn tussen de inleiding en de reeksen, met de tijdlijn-opmaak."""
    page = page.replace('<h2 id="uncle-sam-md">', '</article>\n' + TIJDLIJN + '\n<article class="tekst">\n<h2 id="uncle-sam-md">', 1)
    css = '<link rel="stylesheet" href="/assets/site.css">'
    return page.replace(css, css + '\n<link rel="stylesheet" href="/assets/tijdlijn.css">', 1)


def column_pagina(reeks, cols, i):
    c = cols[i]
    vorige = cols[i - 1] if i > 0 else None
    volgende = cols[i + 1] if i + 1 < len(cols) else None
    nav = '<nav class="buren" aria-label="Meer columns uit deze reeks">'
    nav += (f'<a class="ouder" href="{vorige["path"]}"><span class="label">Vorige column</span>{html.escape(vorige["titel"])}</a>'
            if vorige else f'<a class="ouder" href="/columns/#{reeks["slug"]}"><span class="label">Reeks</span>Alle columns {html.escape(reeks["titel"])}</a>')
    nav += (f'<a class="nieuwer" href="{volgende["path"]}"><span class="label">Volgende column</span>{html.escape(volgende["titel"])}</a>'
            if volgende else f'<a class="nieuwer" href="/columns/"><span class="label">Columns</span>Alle reeksen</a>')
    nav += '</nav>'
    doc = f'''<article class="tekst column">
<header class="titel"><p class="label">Column {i + 1} van {len(cols)}</p>
<h1>{html.escape(c["titel"])}</h1>
<p class="bron">{html.escape(c["bron"])}</p></header>
{c["body"]}
</article>
{nav}'''
    desc = f'Column van Jaap Gerritsma uit de reeks {reeks["titel"]}, {c["bron"]}.'
    write(c['path'], layout(c['titel'], doc, c['path'], desc))


def reeks_blok(reeks):
    kop = f'<h2 id="{reeks["slug"]}">{html.escape(reeks["titel"])}</h2>\n<p class="label">{reeks["jaren"]}'
    bron = COL_SRC / f'{reeks["slug"]}.json'
    if not bron.exists():
        lijst = ''.join(f'<li><span class="label">MC nr. {nr}, {jaar}</span><span class="lijst-titel">{html.escape(t)}</span></li>'
                        for t, nr, jaar, blz in LEPRA)
        return (kop + f' · {len(LEPRA)} columns</p>\n<p>Deze columns schreef Jaap in Nigeria, waar hij werkte voor de leprabestrijding. '
                'Ze worden nog uit het archief van Medisch Contact gehaald en komen hier binnenkort te staan.</p>\n'
                f'<ul class="lijst columns-lijst nog-niet">{lijst}</ul>')
    d = json.loads(bron.read_text(encoding='utf-8'))
    cols = d['columns']
    for c in cols:
        c['path'] = f'/columns/{reeks["slug"]}/{c["slug"]}/'
    for i in range(len(cols)):
        column_pagina(reeks, cols, i)
        column_paths.append(cols[i]['path'])
    lijst = ''.join(f'<li><a href="{c["path"]}"><span class="label">{html.escape(c["datum"])}</span>'
                    f'<span class="lijst-titel">{html.escape(c["titel"])}</span></a></li>' for c in cols)
    download = (f'\n<p class="download"><a href="{UPLOADS}{reeks["zip"]}">Alle columns {html.escape(reeks["titel"])} als e-book (EPUB, zip-bestand)</a></p>'
                if reeks['zip'] else '')
    foto = REEKS_FOTO.get(reeks['slug'])
    fig = (f'<figure class="reeks-foto"><img src="{foto[0]}" alt="{html.escape(foto[1])}">'
           f'<figcaption>{html.escape(foto[1])}</figcaption></figure>\n' if foto else '')
    return (kop + f' · {len(cols)} columns</p>\n{fig}<div class="inleiding">{d["intro"]}</div>\n'
            f'<ul class="lijst columns-lijst">{lijst}</ul>' + download)


if COL_SRC.exists() and 'columns' in pages:
    oud = pages['columns']['body']
    # De inleiding blijft; de losse downloadregels maken plaats voor het overzicht per reeks.
    inleiding = oud.split('<p><a href=')[0].rstrip()
    pages['columns']['body'] = inleiding + '\n\n' + '\n\n'.join(reeks_blok(r) for r in REEKSEN)
