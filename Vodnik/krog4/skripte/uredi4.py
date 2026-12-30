# -*- coding: utf-8 -*-
"""Krog 4: vse odločitve iz komentarjev vnese v kopijo komentarji.docx.
python -X utf8 uredi4.py komentarji.docx izhod.docx"""
import sys, re, copy, pickle
import docx
from docx.oxml import parse_xml
import docbuilder
from docbuilder import Guide, runs, _t, NS
from dopolnitve import diff_rows2
from ekstrakt import extract
from mesta import MESTO

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SRC, OUT = sys.argv[1], sys.argv[2]
STYLE_MAP = {'KodaDatoteka': 'Kodadatoteka', 'KodaNova': 'Kodanova', 'KodaBrisana': 'Kodabrisana',
             'KodaIzpust': 'Kodaizpust', 'KodaOpomba': 'Kodaopomba'}

d, blocks_doc, steptext = extract(SRC)
assert d is not None
doc = docx.Document(SRC)
E = [p._p for p in doc.paragraphs]          # izvirno oštevilčenje
TBL = [t._tbl for t in doc.tables]
log = []


def txt(el):
    return ''.join(x.text or '' for x in el.iter(W + 't'))


def xml_list(items):
    out = []
    for x in items:
        for k, v in STYLE_MAP.items():
            x = x.replace(f'w:val="{k}"', f'w:val="{v}"')
        out.append(parse_xml(x))
    return out


def gen(fn):
    g = Guide()
    fn(g)
    return xml_list(g.items)


def insert_after(el, new):
    for n in new:
        el.addnext(n)
        el = n
    return el


def insert_before(el, new):
    for n in new:
        el.addprevious(n)


def remove(el):
    el.getparent().remove(el)


def clear_runs(el):
    for ch in list(el):
        if ch.tag != W + 'pPr':
            el.remove(ch)


def set_md(el, text, base=''):
    clear_runs(el)
    for r in parse_xml(f'<w:p {NS}>{runs(text, base)}</w:p>'):
        el.append(r)


def set_num(el, n, text, base=''):
    clear_runs(el)
    x = f'<w:p {NS}><w:r><w:rPr><w:color w:val="000000"/>{base}</w:rPr>{_t(n)}</w:r><w:r><w:tab/></w:r>{runs(text, base)}</w:p>'
    for r in parse_xml(x):
        el.append(r)


def check(i, start):
    assert txt(E[i]).startswith(start), (i, txt(E[i])[:80], start)


def numbered_el(items, start=1):
    """Oštevilčeni odstavki brez razmika na koncu."""
    res = []
    for k, it in enumerate(items, start):
        res.append(parse_xml(f'<w:p {NS}><w:pPr><w:tabs><w:tab w:val="left" w:pos="600"/></w:tabs><w:spacing w:after="30"/><w:ind w:left="600" w:hanging="300"/><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:color w:val="000000"/></w:rPr>{_t(str(k) + ".")}</w:r><w:r><w:tab/></w:r>{runs(it)}</w:p>'))
    return res


def para_el(text, keep_next=False):
    return gen(lambda g: g.p(text, keep_next=keep_next))


def slika_el(sid, opis):
    return gen(lambda g: g.slika(sid, opis))


def list_like(tmpl_i, text):
    n = copy.deepcopy(E[tmpl_i])
    set_md(n, text)
    return n


# ---------------------------------------------------------------- 0. komentarji ven
body = doc.element.body
for tag in ('commentRangeStart', 'commentRangeEnd'):
    for x in list(body.iter(W + tag)):
        x.getparent().remove(x)
for x in list(body.iter(W + 'commentReference')):
    r = x.getparent()
    r.getparent().remove(r)
for rid, rel in list(doc.part.rels.items()):
    if rel.reltype.split('/')[-1] in ('comments', 'commentsExtended', 'commentsIds', 'commentsExtensible'):
        del doc.part.rels[rid]
log.append('komentarji odstranjeni')

# ---------------------------------------------------------------- 1. bloki kode
new_blocks, _, _ = pickle.load(open('nova.pkl', 'rb'))
assert len(new_blocks) == len(blocks_doc)
docbuilder.diff_rows = diff_rows2
nreg = 0
for bd, bn in zip(blocks_doc, new_blocks):
    assert bd['paras'] == bn['paras'] and bd['path'] == bn['path']
    dop = bd['mode'].startswith('dopolnitev')
    if dop:
        rows = diff_rows2(bn['prev'], bn['new'])
    else:
        rows = [('ctx', l) for l in bn['new'].split('\n')]
    if rows == bd['rows']:
        continue
    mode = re.sub(r', \d+\. del od \d+$', '', bd['mode'])
    g = Guide()
    g.current_step = bd['step']
    g.code(bd['path'], bn['new'], prev=bn['prev'] if dop else None, mode=mode)
    items = g.items[:-1]                       # brez zadnjega razmika
    new = xml_list(items)
    first = E[bd['paras'][0]]
    ppr = first.find(W + 'pPr')
    if ppr is not None and ppr.find(W + 'pageBreakBefore') is not None:
        new[0].find(W + 'pPr').insert(1, parse_xml(f'<w:pageBreakBefore {NS}/>'))
    insert_before(first, new)
    for i in bd['paras']:
        remove(E[i])
    nreg += 1
log.append(f'obnovljenih blokov: {nreg}')

# ---------------------------------------------------------------- 2. mesto v »Kaj naredite«
kaj = {}
step = None
for i, el in enumerate(E):
    p = doc.paragraphs  # noqa (samo za slog spodaj)
heads = {}
for i, p in enumerate(docx.Document(SRC).paragraphs):
    if p.style.name.startswith('Heading 3'):
        m = re.match(r'Korak (\S+) – ', p.text)
        step = m.group(1) if m else None
    elif step and p.text.startswith('Kaj naredite:') and step not in kaj:
        kaj[step] = i
dop_steps = sorted({b['step'] for b in blocks_doc if b['mode'].startswith('dopolnitev')})
missing = [s for s in dop_steps if s not in MESTO]
assert not missing, missing
F1_NEW = sorted({b['step'] for b in blocks_doc if not b['mode'].startswith('dopolnitev')
                 and b['step'].startswith('1.') and b['step'] not in ('1.0.3', '1.0.4', '1.1.1')})

KAJ_112 = ('**Kaj naredite:** polju Requires Deposit dodate trigger `OnValidate`, ki ob odznačitvi ponastavi znesek na 0, '
           'polju Deposit Amount pa trigger `OnValidate`, ki preveri znesek. Besedilo napake zapišete v Label.')


def md_of(el):
    from md import md

    class _P:
        _p = el
    return md(_P)


for s in dop_steps + F1_NEW:
    i = kaj[s]
    cur = KAJ_112 if s == '1.1.2' else md_of(E[i])
    add = []
    if s in MESTO:
        add.append(MESTO[s])
    if s in F1_NEW:
        add.append('Datoteko ustvarite kot v Koraku 1.1.1.')
    set_md(E[i], cur.rstrip() + ' ' + ' '.join(add))
log.append(f'mesto opisano v {len(dop_steps)} korakih, sklic na 1.1.1 v {len(F1_NEW)} korakih')

# ---------------------------------------------------------------- 3. besedilne spremembe
# 3a paket
check(73, 'Vodnik prejmete kot paket')
m = md_of(E[73])
m = m.replace('Razširite ga zunaj mape svojega projekta, npr. na namizje.',
              'Razširite ga **zunaj** mape svojega projekta, npr. na namizje. Če je mapa `Vodnik` v mapi projekta, prevajalnik prebere tudi datoteke `.al` iz `koda_po_fazah`, zato se projekt ne prevede (podvojeni objekti).')
m = m.replace('(`app.json`, `.gitignore` in mapa `src`)', '(`app.json` in mapa `src`)')
assert '**zunaj**' in m and '.gitignore' not in m, m
set_md(E[73], m)

# 3b zapis dopolnitve
check(84, 'sive vrstice')
n1 = list_like(84, '**sive glave elementov** nad vrsticami (npr. `field(…)`, `trigger OnValidate()`, `procedure …`) povedo, v katerem polju, triggerju ali proceduri je mesto vstavljanja. Med glavo in sidrom je lahko »…«;')
E[84].addnext(n1)
check(86, 'rdeče prečrtane')
set_md(E[86], '**rdeče prečrtane vrstice** (pojavijo se v kasnejših fazah) zamenjate z rumenimi vrsticami, ki sledijo;')
E[86].addnext(list_like(86, '**vrstni red** spremenljivk, Label-ov, procedur in lastnosti v AL ne vpliva na delovanje. Nove vrstice vseeno vpišite na prikazano mesto, da lahko svojo datoteko primerjate z datoteko v `koda_po_fazah`.'))
check(88, 'Postopek:')
rest = md_of(E[88])
rest = rest[rest.index('Celotna vsebina'):]
set_md(E[88], '**Postopek:** datoteko odprite s **Ctrl+P** (vpišete del imena, npr. `RentalType.Table`, in izberete zadetek) ali v Raziskovalcu po poti iz temne glave bloka. Odstavek »Kaj naredite« z besedami pove, kam spadajo nove vrstice. '
       'V datoteki poiščite sive vrstice (**Ctrl+F** odpre iskanje v datoteki, vpišete del sive vrstice), med njimi oziroma za njimi vpišite rumene vrstice natanko tako, kot so prikazane, in datoteko shranite (Ctrl+S). Sivih vrstic in »…« ne vpisujete znova. '
       'Projekt se prevede šele, ko vpišete **vse** rumene vrstice koraka. Dokler korak ni končan, VS Code lahko kaže napake (rdeče podčrtana koda, okno Problems). To je pričakovano: prevedete na koncu koraka, ne vmes. ' + rest)

# 3c struktura projekta
check(102, '├─ .vscode/launch.json')
set_md(E[102], '`├─ .vscode/launch.json            povezava na okolje BC (Korak 1.0.4)`')
check(123, '├─ .gitignore')
remove(E[123])
check(1129, '├─ .gitignore')
remove(E[1129])

# 3d snippeti in bližnjice (Jakob jih je prečrtal): razdelek odstranjen
check(143, 'Snippeti')
for i in (143, 144, 145, 146, 147, 148, 149):
    remove(E[i])
remove(TBL[1])
remove(TBL[2])

# 3e priprava
check(157, 'Navodila predpostavljajo')
m = md_of(E[157])
assert 'to je opisano v ločenih navodilih' in m
set_md(E[157], m.replace('to je opisano v ločenih navodilih', 'to je opisano v navodilih **Priprava razvojnega okolja – postopki** (BS-TP-001)'))

# 3f FAZA 1 uvod: bližnjice
check(168, 'Pri tej fazi spoznate')
E[168].addnext(para_el('**Bližnjice v tej fazi:** F1 ali Ctrl+Shift+P (ukazna paleta), Ctrl+Shift+E (Raziskovalec), Ctrl+P (odpiranje datoteke po imenu), Ctrl+F (iskanje v datoteki), Ctrl+C, Ctrl+V, Ctrl+A in Ctrl+Z (kopiranje, lepljenje, izbira vsega in razveljavitev), Ctrl+S (shranjevanje), Ctrl+Shift+B (prevajanje), Ctrl+Shift+M (okno Problems) ter F5 in Ctrl+F5 (objava). Vsaka je razložena v koraku, v katerem jo prvič uporabite.')[0])

# 3g Korak 1.0.1
check(177, '1.')
set_num(E[177], '1.', 'Ustvarite prazno mapo za projekt, npr. `C:\\Projects\\BSBikeRental` (v vodniku se imenuje `BSBikeRental`, ime lahko izberete sami). Mapa naj bo zunaj mape, v katero ste razširili paket vodnika (glejte Kako brati vodnik).')
set_num(E[178], '2.', 'V Visual Studio Code pritisnite **F1** ali **Ctrl+Shift+P**. Odpre se ukazna paleta, vrstica na vrhu okna, v katero vpisujete ukaze. Vpišite `AL: Go!` in pritisnite Enter.')
check(179, '3.')
set_num(E[179], '3.', 'Kot pot projekta vpišite pot do mape iz 1. točke (npr. `C:\\Projects\\BSBikeRental`) in pritisnite Enter.')
check(180, '4.')
remove(E[180])
check(181, '5.')
set_num(E[181], '4.', 'Kot ciljno platformo (Target Platform) izberite najnovejšo ponujeno različico. Vrednosti v app.json boste v Koraku 1.0.3 tako ali tako zamenjali.')
check(182, '6.')
set_num(E[182], '5.', 'Kot strežnik izberite **Your own server**. Povezavo na svoj container nastavite v Koraku 1.0.4. Podrobno je opisana v navodilih **Priprava razvojnega okolja – postopki** (BS-TP-001).')

# 3h Korak 1.0.3: postopek GUID
check(197, 'Zakaj:')
E[197].find(W + 'pPr').insert(0, parse_xml(f'<w:keepNext {NS}/>')) if E[197].find(W + 'pPr').find(W + 'keepNext') is None else None
nn = para_el('**Postopek:**', keep_next=True) + numbered_el([
    'V `app.json` v vrstici `"id"` označite svoj GUID (besedilo med narekovajema) in ga kopirajte s **Ctrl+C** (kopiranje v odložišče). Prilepite ga s **Ctrl+V** (lepljenje) npr. v Beležnico, da ga boste imeli pri roki.',
    'V DOCX označite vse vrstice bloka pod temno glavo in jih kopirajte s Ctrl+C.',
    'V `app.json` pritisnite **Ctrl+A** (izbere celotno vsebino datoteke) in nato Ctrl+V: vsebina se zamenja s kodo iz vodnika.',
    'V vrstici `"id"` označite besedilo `VSTAVITE-SVOJ-GUID` in namesto njega prilepite svoj GUID iz Beležnice. Narekovaja ostaneta.',
    'Datoteko shranite s Ctrl+S. Če se pri urejanju zmotite, s **Ctrl+Z** razveljavite zadnjo spremembo (z večkratnim pritiskom tudi več sprememb).'])
for x in nn[:-1]:
    x.find(W + 'pPr').insert(0, parse_xml(f'<w:keepNext {NS}/>'))
insert_after(E[197], nn)

# 3i Korak 1.0.4 (.gitignore) – prečrtan, odstranjen
check(251, 'Korak 1.0.4 – Dodajte datoteko .gitignore')
for i in range(251, 269):
    remove(E[i])


def renum_heading(i, old, new):
    for t in E[i].iter(W + 't'):
        if old in (t.text or ''):
            t.text = t.text.replace(old, new)
            return
    raise AssertionError((i, old))


# 3j Korak 1.0.5 → 1.0.4
check(269, 'Korak 1.0.5')
renum_heading(269, '1.0.5', '1.0.4')
check(270, 'Kaj naredite:')
set_md(E[270], '**Kaj naredite:** nastavite povezavo na svoj container, prenesete simbole, projekt prvič prevedete in ga objavite.')
check(272, '1.')
for r in E[272].findall(W + 'r'):
    for t in r.findall(W + 't'):
        r.remove(t)
# slika ostane na zamiku 600 (tabulator namesto »1.«), Jakobov okvir na sliki ostane na mestu
E[272].find(W + 'pPr').addnext(parse_xml(f'<w:r {NS}><w:tab/></w:r>'))
insert_before(E[272], numbered_el(['V Raziskovalcu odprite datoteko `.vscode/launch.json`. V nastavitev `"server"` vpišite naslov svojega containerja: `http://` in ime containerja, npr. `"http://BCSandbox"` (AL: Go! vpiše privzeto vrednost `"http://bcserver"`). Ime containerja preverite v Docker Desktop (zavihek Containers). Preverite še, da ima `"breakOnError"` vrednost `"None"`, da se objava ob napaki ne ustavi v razhroščevalniku. Datoteko shranite (Ctrl+S).']))
check(275, '2.')
insert_after(E[275], gen(lambda g: g.pomembno([
    'Če je ime containerja v nastavitvi `"server"` napačno, se VS Code ne more povezati: AL: Download Symbols javi napako, mapa `.alpackages` ostane prazna in projekt se ne prevede. Ime containerja preverite v Docker Desktop in ga popravite v `launch.json`.'])))
check(276, '3.')
set_num(E[276], '3.', 'Projekt prevedite s **Ctrl+Shift+B** (AL: Package). V oknu Output se na koncu izpiše `Success: The package is created.`')
insert_after(E[276], slika_el('1.0-c', 'izpis v oknu Output po uspešnem prevajanju (Success) in mapa .alpackages s simboli'))
check(278, '4.')
set_num(E[278], '4.', 'Aplikacijo objavite s tipko **F5**. Business Central se odpre v brskalniku. Aplikacija še nima objektov, zato v njem še ne vidite ničesar novega, objava pa preveri povezavo na container.')
insert_after(E[278], slika_el('1.0-d', 'Business Central v brskalniku po prvi objavi'))
check(282, 'Prevajanje')
set_md(E[282], '**Prevajanje** (Ctrl+Shift+B) preveri kodo in ustvari paket `Default Publisher_BSBikeRental_1.0.0.0.app` v korenu projekta. **Objava** (F5) paket prevede in namesti v Business Central ter odpre brskalnik. Ctrl+F5 naredi enako brez razhroščevanja; v nadaljevanju vodnika objavljate s Ctrl+F5.')
check(284, 'Preverjanje:')
set_md(E[284], md_of(E[284]).rstrip() + ' Business Central se odpre brez napake.')

# 3k Naloga 1.1 okvir
check(292, '•')
set_num(E[292], '•', 'Če je Requires Deposit označen, mora biti Deposit Amount večji od 0. Deposit Amount lahko vnesete šele, ko je Requires Deposit označen, kartice z označeno varščino brez zneska pa ni mogoče zapreti. Ob odznačitvi se znesek ponastavi na 0.', '<w:sz w:val="19"/>')

# 3l Korak 1.1.1
check(300, 'Postopek:')
set_md(E[300], '**Postopek:** v Raziskovalcu VS Code (Ctrl+Shift+E) kliknite ikono **New File** (ali desni klik na prazen del Raziskovalca → New File), vpišite celotno pot `src/Tables/BikeRental/RentalType.Table.al` in pritisnite Enter. VS Code ustvari mape in odpre prazno datoteko. '
       'V DOCX označite vse vrstice bloka pod temno glavo in jih kopirajte (Ctrl+C), v prazni datoteki pa jih prilepite (Ctrl+V). Datoteko shranite s **Ctrl+S**. Neshranjena datoteka ima na zavihku namesto × bel krogec. Ob shranjevanju krogec izgine, razširitev AL pa datoteko takoj preveri. Morebitne napake so rdeče podčrtane in navedene v oknu Problems (**Ctrl+Shift+M**). '
       'Nato projekt prevedite s **Ctrl+Shift+B**. Enako ustvarite vse nove datoteke v nadaljevanju.')
assert txt(E[361]) == '' and len(list(E[361].iter(W + 'drawing'))) == 1
insert_before(E[361], slika_el('1.1-a', 'zavihek neshranjene datoteke z belim krogcem'))
check(375, 'Preverjanje:')
set_md(E[375], '**Preverjanje:** Ctrl+Shift+B prevede celoten projekt (AL: Package). V oknu Output se izpiše potek, na koncu pa `Success: The package is created.` V korenu projekta se osveži datoteka `.app`. V oknu Problems ni napak. Objave v Business Central prevajanje ne spremeni, za to je F5 (oziroma Ctrl+F5).')
insert_after(E[375], gen(lambda g: g.box('Če se projekt ne prevede', [
    'Odprite okno Problems (Ctrl+Shift+M) in z dvoklikom na napako skočite na mesto v kodi. Najpogostejši vzroki:',
    '- datoteka nima končnice `.al` ali je v napačni mapi;',
    '- koda je kopirana iz PDF-ja, zato so dolge vrstice prelomljene;',
    '- manjka del kode, npr. zaključni `}`;',
    '- datoteka ni shranjena (bel krogec na zavihku).',
    'Če napake ne najdete, svojo datoteko primerjajte z isto datoteko v mapi `koda_po_fazah/faza1`.'], bg='FDECEA', border='C00000')))

# 3m Korak 1.1.2
check(379, 'Zakaj:')
set_md(E[379], '**Zakaj:** pravila »če je potrebna varščina, mora biti znesek večji od 0« ni mogoče izraziti z lastnostjo, ker je odvisno od dveh polj. Zato ga izvedete s kodo. Ob označitvi Requires Deposit znesek še ni vnesen, zato se ob označitvi ne preveri. Da varščina ne ostane brez zneska, poskrbi kartica (Korak 1.3.1).')
insert_after(E[379], para_el('**Postopek:** datoteko odprite s **Ctrl+P**: vpišite del imena, npr. `RentalType.Table`, in izberite zadetek. S **Ctrl+F** poiščite sivo vrstico, npr. `field(5;`, in pod njo vpišite rumene vrstice. Enako naredite za ostala mesta v bloku. Na koncu datoteko shranite (Ctrl+S) in projekt prevedite (Ctrl+Shift+B).', keep_next=True))
check(426, '`Validate'[1:])
remove(E[426])
check(428, '`and`'[1:4])
set_md(E[428], '**`not`, `and`, `<=`** – `not` in `and` sta logična operatorja, `<=` je primerjalni operator. `not` obrne vrednost: `not "Requires Deposit"` je resnično, ko polje ni označeno. Oklepaji določajo vrstni red izračuna.')
check(433, 'Zaporedje dogodkov')
set_md(E[433], 'Zaporedje dogodkov na kartici: uporabnik najprej označi Requires Deposit (preverjanja ni, polje Deposit Amount pa postane urejljivo), nato vnese Deposit Amount (kontrola zahteva znesek večji od 0). Ob odznačitvi se znesek nastavi na 0 brez kontrole. Če uporabnik varščino označi in zneska ne vnese, kartice ne more zapreti (Korak 1.3.1).')

# 3n Korak 1.3.1
check(676, 'Zakaj:')
set_md(E[676], '**Zakaj:** na kartici uporabnik vnese in ureja posamezno vrsto kolesa. Polja so razporejena v tri skupine. V skupini Deposit Info je Requires Deposit pred Deposit Amount: uporabnik najprej označi varščino, šele nato lahko vnese znesek.')
check(744, 'Napis in ToolTip')
insert_after(E[744], [
    list_like(744, '**`Editable = Rec."Requires Deposit"`** – polje je urejljivo samo, ko je izraz resničen. Ko uporabnik označi Requires Deposit, se polje Deposit Amount odklene, ob odznačitvi pa spet zaklene.'),
    list_like(744, '**`trigger OnQueryClosePage(CloseAction: Action): Boolean`** – se izvede, ko uporabnik zapira stran. Če je varščina označena brez zneska, `Error` zapiranje prepreči; `exit(true)` zapiranje dovoli.'),
    list_like(744, '**`var` na strani** – tudi stran ima lahko globalne spremenljivke in Label-e. `%1` v besedilu Label-a nadomesti prvi parameter funkcije `Error` (koda vrste kolesa), `Comment` pa pove, kaj parameter pomeni.')])

# 3o Naloga 1.4, 1.5
check(1025, '3.')
set_num(E[1025], '3.', 'V skupini Deposit Info najprej označite Requires Deposit in nato vnesite Deposit Amount. Polje Deposit Amount se odklene šele po označitvi.')
check(1053, '•')
set_num(E[1053], '•', 'Deposit Amount je urejljiv samo pri označenem Requires Deposit, kartice z označeno varščino brez zneska ni mogoče zapreti, ob odznačitvi se znesek ponastavi na 0;', '<w:sz w:val="19"/>')
check(1061, 'Korak 1.5.1')
for i in range(1061, 1069):
    remove(E[i])
for i, k in ((1069, 2), (1078, 3), (1089, 4), (1098, 5), (1106, 6)):
    check(i, f'Korak 1.5.{k}')
    renum_heading(i, f'1.5.{k}', f'1.5.{k - 1}')
check(1079, '1.')
set_num(E[1079], '1.', 'Odprite kartico vrste TEST. Requires Deposit ni označen, polje Deposit Amount je zaklenjeno (ni ga mogoče urejati).')
set_num(E[1080], '2.', 'Označite Requires Deposit: polje Deposit Amount se odklene. Kartico poskusite zapreti brez vnosa zneska: prikaže se napaka »Rental type TEST requires a deposit. Enter a Deposit Amount greater than 0, or clear Requires Deposit.« Kartica ostane odprta.')
set_num(E[1081], '3.', 'V Deposit Amount vnesite `50`: napake ni.')
set_num(E[1082], '4.', 'V Deposit Amount vnesite `0`: prikaže se napaka »Deposit Amount must be greater than 0 when a deposit is required.« Vrednost se ne shrani.')
set_num(E[1083], '5.', 'Odznačite Requires Deposit: Deposit Amount se nastavi na 0, polje se znova zaklene.')
check(1084, '6.')
for t in E[1086].iter(W + 't'):
    if (t.text or '').startswith('[SLIKA 1.5-a'):
        t.text = '[SLIKA 1.5-a: Napaka ob zapiranju kartice z označeno varščino brez zneska]'
check(1086, '[SLIKA 1.5-a: Napaka ob zapiranju')
check(1087, 'Pričakovan rezultat:')
set_md(E[1087], '**Pričakovan rezultat:** znesek varščine lahko vnesete samo pri označeni varščini, varščina brez zneska ni mogoča, ob odznačitvi se znesek ponastavi na 0.')

# 3p FAZE 2–5 uvod: bližnjice
FAZA_SC = {
    1142: '**Nova bližnjica v tej fazi:** **Ctrl+Space** odpre predloge IntelliSense. Med pisanjem imena polja, lastnosti ali metode vam VS Code ponudi možna imena, predlog pa izberete s puščicami in tipko Enter. Tako se izognete tipkarskim napakam v imenih, npr. `"Expected Return Date"`.',
    2992: '**Nova bližnjica v tej fazi:** **F12** (Go to Definition) odpre definicijo objekta ali polja, na katerem je kazalec. Query in poročilo uporabljata standardno tabelo Customer: postavite kazalec na `"Customer"` in pritisnite F12, da vidite njena polja (npr. `Name`).',
    3641: '**Nova bližnjica v tej fazi:** **Ctrl+Shift+F** išče po vseh datotekah projekta. V tej fazi spreminjate določanje cene vrstice: z iskanjem npr. `SetDailyRate` vidite vsa mesta, kjer se procedura uporablja.',
    4742: '**Nova bližnjica v tej fazi:** **Ctrl+.** (Ctrl in pika) na rdeče podčrtani kodi ponudi hitre popravke (Quick Fix), npr. dodajanje manjkajoče spremenljivke. Predlog vedno primerjajte s kodo v vodniku: vodnik ima prednost.',
}
for i, t in FAZA_SC.items():
    assert txt(E[i - 1]).startswith('V tej fazi'), i
    E[i].addnext(para_el(t)[0])

# 3q Korak 2.1.11 Razlaga
check(1739, 'Triggerji tabele se izvedejo')
E[1739].addnext(list_like(1739, '**Vrstni red v razdelku var** – vrstni red spremenljivk in Label-ov v AL ni pomemben. Nove Label-e vseeno vpišite na prikazano mesto, da je vaša datoteka enaka datoteki v `koda_po_fazah`.'))

# 3r Delovni datum
check(2609, 'V nadaljevanju je delovni datum')
set_md(E[2609], 'V nadaljevanju je **D** datum izposoje RENT00001 (Rental Date iz Koraka 2.4.4), npr. 24. 1. 2026. Enak je delovnemu datumu (Work Date), ki ga preverite v My Settings, kot je opisano v Koraku 2.5.3. D+3 pomeni tri dni za tem datumom. Datume vnesite v obliki, ki jo uporablja vaš Business Central.')
check(2629, '1.')
set_num(E[2629], '1.', 'Delovni datum nastavite na D+2: v Business Central kliknite ikono zobnika desno zgoraj in izberite **My Settings**. V polje **Work Date** vnesite datum D+2 (npr. 26. 1. 2026, če je D 24. 1. 2026) in potrdite z **OK**.')
insert_after(E[2629], slika_el('2.5-d', 'My Settings s poljem Work Date'))
check(2631, '3.')
set_num(E[2631], '3.', 'Delovni datum nastavite nazaj na D (postopek je enak kot v 1. točki).')
insert_after(E[2631], gen(lambda g: g.pomembno(['Delovni datum velja za vašega uporabnika, dokler ga ne spremenite. Po preizkusu ga vedno nastavite nazaj na D, sicer nove izposoje dobijo napačen datum izposoje.'])))
check(2952, '1.')
m = md_of(E[2952]); assert 'nastavite na D-1 in' in m
set_num(E[2952], '1.', m.split('\t', 1)[1].replace('nastavite na D-1 in', 'nastavite na D-1 (postopek je v Koraku 2.5.3) in'))
check(6274, '4.')
m = md_of(E[6274]); assert 'Delovni datum premaknite za tri dni naprej' in m
set_num(E[6274], '4.', m.split('\t', 1)[1].replace('Delovni datum premaknite za tri dni naprej', 'Delovni datum premaknite za tri dni naprej (My Settings, Korak 2.5.3)'))

# ---------------------------------------------------------------- 4. sklici na preštevilčena koraka
REN = {'1.0.5': '1.0.4', '1.5.2': '1.5.1', '1.5.3': '1.5.2', '1.5.4': '1.5.3', '1.5.5': '1.5.4', '1.5.6': '1.5.5'}
nref = 0
for el in body.iter(W + 'p'):
    ps = el.find(W + 'pPr')
    st = ps.find(W + 'pStyle').get(W + 'val') if ps is not None and ps.find(W + 'pStyle') is not None else ''
    if st.startswith('Koda') or st.startswith('Heading') or st.startswith('TOC'):
        continue
    for t in el.iter(W + 't'):
        s = t.text or ''
        s2 = re.sub(r'(Korak\w*\s+)(1\.0\.5|1\.5\.[2-6])\b', lambda m_: m_.group(1) + REN[m_.group(2)], s)
        if s2 != s:
            t.text = s2; nref += 1
log.append(f'popravljenih sklicev na preštevilčene korake: {nref}')

# ---------------------------------------------------------------- 5. Razlaga: krepko do pomišljaja
def bold_prefix(el):
    rs = [r for r in el.findall(W + 'r') if r.find(W + 't') is not None]
    full = ''.join(txt(r) for r in rs)
    k = full.find(' – ')
    if k <= 0:
        return False
    pos = 0
    for r in rs:
        t = txt(r)
        if pos >= k:
            break
        rpr = r.find(W + 'rPr')
        if rpr is None:
            rpr = parse_xml(f'<w:rPr {NS}/>'); r.insert(0, rpr)
        if pos + len(t) > k:      # razdeli tek
            r2 = copy.deepcopy(r)
            tt = r.find(W + 't'); tt.text = t[:k - pos]; tt.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            t2 = r2.find(W + 't'); t2.text = t[k - pos:]; t2.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            r.addnext(r2)
        if rpr.find(W + 'b') is None:
            b = parse_xml(f'<w:b {NS}/>')
            fonts = rpr.find(W + 'rFonts')
            if fonts is not None:
                fonts.addnext(b)
            else:
                rpr.insert(0, b)
        pos += len(t)
    return True


nb = 0
in_raz = False
for el in list(body.iter(W + 'p')):
    t = txt(el).strip()
    ps = el.find(W + 'pPr')
    st = ps.find(W + 'pStyle').get(W + 'val') if ps is not None and ps.find(W + 'pStyle') is not None else ''
    if t.startswith('Razlaga'):
        in_raz = True
        continue
    if in_raz:
        if st == 'ListParagraph':
            if bold_prefix(el):
                nb += 1
        elif t:
            in_raz = False
log.append(f'odebeljenih predpon v Razlagah: {nb}')

doc.save(OUT)
print('\n'.join(log))
