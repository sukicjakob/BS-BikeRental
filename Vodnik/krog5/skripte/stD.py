# -*- coding: utf-8 -*-
"""Krog 5: drobni popravki, napisi pod slikami (slog Caption) in kazalo slik.
python -X utf8 stD.py k5c.docx k5d.docx stD_log.txt"""
import sys, re, copy
import docx
from docx.oxml import parse_xml
from docbuilder import runs, _t, NS
from md import md

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
SRC, OUT, LOG = sys.argv[1], sys.argv[2], sys.argv[3]
doc = docx.Document(SRC)
P = doc.paragraphs
log = []


def clear_runs(el):
    for ch in list(el):
        if ch.tag != W + 'pPr':
            el.remove(ch)


def fill(el, text):
    if text.startswith('**[SLIKA') and text.rstrip().endswith(']**'):
        clear_runs(el)
        el.append(parse_xml(f'<w:r {NS}><w:rPr><w:b/><w:color w:val="C00000"/></w:rPr>{_t(text.strip()[2:-2])}</w:r>'))
        return
    return _fill(el, text)


def _fill(el, text):
    clear_runs(el)
    for r in parse_xml(f'<w:p {NS}>{runs(text)}</w:p>'):
        el.append(r)


def has_img(p):
    return bool(p._p.findall('.//' + W + 'drawing'))


# ---------------------------------------------------------------- drobni popravki (po besedilu)
FIX = [
    ('[SLIKA 1.3-b: Prazen seznam Rental Type List z akcijo New]', '[SLIKA 1.3-b: Prazen seznam Rental Type List z gumbom New]'),
    ('[SLIKA 2.5-b: Kartica izposoje s statusom Active: polja in vrstice niso urejljivi, Start Rental ni omogočena]',
     '[SLIKA 2.5-b: Kartica izposoje s statusom Active: polja in vrstice niso urejljivi, gumb Start Rental ni omogočen]'),
    ('[SLIKA 5.4-c: Napaka ob akciji Start Rental, ko je stranka dosegla največje število aktivnih izposoj]',
     '[SLIKA 5.4-c: Napaka ob gumbu Start Rental, ko je stranka dosegla največje število aktivnih izposoj]'),
    ('Akcije na kartici izposoje preizkusite v naslednjem koraku.', 'Gumbe na kartici izposoje preizkusite v naslednjem koraku.'),
    ('vse akcije se izvedejo brez napake o manjkajočih pravicah.', 'vsi gumbi se izvedejo brez napake o manjkajočih pravicah.'),
]
for a, b in FIX:
    hits = [p for p in P if a in md(p)]
    assert len(hits) == 1, (a, len(hits))
    p = hits[0]
    if has_img(p):
        # besedilo zamenjamo samo v tekstovnih tekih
        for t in p._p.iter(W + 't'):
            if t.text and a.strip('[]') in t.text:
                t.text = t.text.replace(a.strip('[]'), b.strip('[]'))
    else:
        s = md(p)
        fill(p._p, s.replace(a, b))
    log.append(f'FIX {a[:60]} -> {b[:60]}')

hits = [p for p in P if md(p).startswith('Oznake v obliki **[SLIKA 1.3-a: …]**')]
assert len(hits) == 1
fill(hits[0]._p, md(hits[0]) + ' Pod vsako oznako je napis slike (npr. »Slika 1.3-a: …«), ki ostane, ko oznako zamenjate s sliko. Seznam vseh slik je v kazalu slik za kazalom vsebine.')
log.append('uvod: opis napisov')

# ---------------------------------------------------------------- slog Caption
styles = doc.styles.element
if styles.find(f'{W}style[@{W}styleId="Caption"]') is None:
    styles.append(parse_xml(
        f'<w:style {NS} w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="35"/><w:unhideWhenUsed/><w:qFormat/>'
        '<w:pPr><w:spacing w:before="40" w:after="200"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>'
        '<w:rPr><w:i/><w:iCs/><w:color w:val="44546A"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>'))
    log.append('slog Caption dodan')
if styles.find(f'{W}style[@{W}styleId="TableofFigures"]') is None:
    styles.append(parse_xml(
        f'<w:style {NS} w:type="paragraph" w:styleId="TableofFigures"><w:name w:val="table of figures"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/>'
        '<w:pPr><w:spacing w:after="20"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>'
        '<w:rPr><w:sz w:val="19"/></w:rPr></w:style>'))
    log.append('slog Table of Figures dodan')


def caption_el(text):
    return parse_xml(f'<w:p {NS}><w:pPr><w:pStyle w:val="Caption"/></w:pPr><w:r>{_t(text)}</w:r></w:p>')


def keep_next(el):
    ppr = el.find(W + 'pPr')
    if ppr is None:
        ppr = parse_xml(f'<w:pPr {NS}/>')
        el.insert(0, ppr)
    if ppr.find(W + 'keepNext') is None:
        kn = parse_xml(f'<w:keepNext {NS}/>')
        # keepNext mora biti zgodaj v pPr (za pStyle)
        ps = ppr.find(W + 'pStyle')
        if ps is not None:
            ps.addnext(kn)
        else:
            ppr.insert(0, kn)


SL = re.compile(r'\[SLIKA ([0-9]+\.[0-9]+-[a-z]): ?(.+?)\]')
n_cap = 0
for i, p in enumerate(P):
    s = ''.join(t.text or '' for t in p._p.iter(W + 't'))
    m = SL.search(s)
    if not m or p.style.name.startswith(('toc', 'Caption')):
        continue
    sid, opis = m.group(1), m.group(2).strip()
    if opis == '…':
        continue
    opis = opis[0].upper() + opis[1:]
    anchor = p._p
    # slika v naslednjem odstavku (brez besedila) pripada oznaki
    if not has_img(p) and i + 1 < len(P) and has_img(P[i + 1]) and not P[i + 1].text.strip():
        keep_next(anchor)
        anchor = P[i + 1]._p
    keep_next(anchor)
    sp = p._p.find(W + 'pPr/' + W + 'spacing')
    if sp is not None and sp.get(W + 'after') == '240':
        sp.set(W + 'after', '60')
    anchor.addnext(caption_el(f'Slika {sid}: {opis}'))
    n_cap += 1
log.append(f'napisov pod oznakami: {n_cap}')

# vstavljene slike brez oznake (Korak 1.0.4, 1. točka)
extra = []
for i, p in enumerate(P):
    if has_img(p) and not SL.search(''.join(t.text or '' for t in p._p.iter(W + 't'))):
        prev = ''.join(t.text or '' for t in P[i - 1]._p.iter(W + 't'))
        if SL.search(prev) or i < 10:
            continue
        extra.append(i)
log.append(f'slike brez oznake: {extra}')
assert len(extra) == 2, extra
for i, txt in zip(extra, ['Slika 1.0-e: Datoteka launch.json, kot jo ustvari AL: Go! (strežnik http://bcserver)',
                          'Slika 1.0-f: Datoteka launch.json z imenom containerja (http://BCSandbox) in container BCSandbox v Docker Desktop']):
    keep_next(P[i]._p)
    P[i]._p.addnext(caption_el(txt))
    n_cap += 1
log.append(f'napisov skupaj: {n_cap}')

# ---------------------------------------------------------------- kazalo slik za kazalom vsebine
end_i = None
for i, p in enumerate(P[:80]):
    if any(fc.get(W + 'fldCharType') == 'end' for fc in p._p.iter(W + 'fldChar')) and not p.style.name.startswith('toc') and i > 3:
        end_i = i
        break
assert end_i is not None and md(P[end_i + 1]) == '', end_i
kaz = copy.deepcopy(P[2]._p)                      # naslov »Kazalo« (z vodoravno črto)
for t in kaz.iter(W + 't'):
    if t.text and 'Kazalo' in t.text:
        t.text = 'Kazalo slik'
nid = 90000
for dp in kaz.iter(WP + 'docPr'):
    dp.set('id', str(nid)); nid += 1
ppr = kaz.find(W + 'pPr')
ppr.insert(0, parse_xml(f'<w:pageBreakBefore {NS}/>'))
field = parse_xml(
    f'<w:p {NS}><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr>'
    '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
    '<w:r><w:instrText xml:space="preserve"> TOC \\h \\z \\t "Caption" \\c </w:instrText></w:r>'
    '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
    '<w:r><w:t>Kazalo slik se posodobi ob posodobitvi polj (F9).</w:t></w:r>'
    '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')
P[end_i]._p.addnext(kaz)
kaz.addnext(field)
log.append(f'kazalo slik za odstavkom {end_i}')

doc.save(OUT)
open(LOG, 'w', encoding='utf-8').write('\n'.join(log))
print('\n'.join(log))
