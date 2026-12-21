# -*- coding: utf-8 -*-
"""Preveri postavitev PDF:  postavitev.py <pdf> [mapa_za_slike]
- vsaka stran, ki se začne s kodo, se začne z glavo bloka (pot + oznaka v oklepaju),
- glava bloka ni zadnja vrstica na strani,
- blok, ki se nadaljuje, ima na dnu oznako in na naslednji strani glavo »(nadaljevanje …)«,
- noben naslov ni rdeč,
- poroča prazen prostor na dnu strani, za katero se naslednja začne z blokom kode."""
import sys, pymupdf as fitz
d = fitz.open(sys.argv[1])
napake, prelomi, praznine = [], [], []


def lines(p):
    out = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            txt = ''.join(s['text'] for s in sp).strip()
            if not sp or txt == 'Power your Business' or txt.isdigit():
                continue
            out.append(dict(y0=l['bbox'][1], y1=l['bbox'][3], txt=txt, font=sp[0]['font'], size=sp[0]['size'], color=sp[0]['color'], spans=sp))
    out.sort(key=lambda x: x['y0'])
    return out


def is_header(l):
    return 'Consolas' in l['font'] and 'Bold' in l['font'] and len(l['spans']) > 1 and l['spans'][1]['text'].strip().startswith('(')


pages = [lines(p) for p in d]
bottom = max(l['y1'] for ls in pages for l in ls)
for i, ls in enumerate(pages):
    if not ls:
        continue
    for l in ls:
        if l['size'] >= 12 and 'Bold' in l['font'] and l['color'] in (0xC00000, 0xFF0000) and not l['txt'].startswith('[SLIKA'):
            napake.append(f'str. {i + 1}: rdeč naslov »{l["txt"][:50]}«')
    first, last = ls[0], ls[-1]
    if 'Consolas' in first['font'] and not is_header(first) and i > 2:
        # drevo strukture projekta in koda brez glave
        napake.append(f'str. {i + 1}: stran se začne s kodo brez glave bloka: »{first["txt"][:40]}«')
    if is_header(last):
        napake.append(f'str. {i + 1}: glava bloka je sama na dnu strani')
    cont = any(l['txt'].startswith('Blok se nadaljuje') for l in ls)
    if cont:
        nxt = pages[i + 1][0] if i + 1 < len(pages) and pages[i + 1] else None
        ok = nxt and is_header(nxt) and '(nadaljevanje' in nxt['txt']
        prelomi.append(f'str. {i + 1} → {i + 2}: {ls[-1]["txt"][:0]}' + ('pravilno označen' if ok else 'NAPAKA: manjka glava nadaljevanja'))
        if not ok:
            napake.append(f'str. {i + 1}: prelom brez glave nadaljevanja')
    nxt_ls = pages[i + 1] if i + 1 < len(pages) else []
    pred = next((k for k, l in enumerate(nxt_ls) if is_header(l)), None)
    if pred is not None and pred <= 3:   # naslednja stran se začne z blokom (in kratko razlago pred njim)
        free = bottom - last['y1']
        if free > 120:
            praznine.append(f'str. {i + 1}: {free:.0f} pt prostora na dnu, blok kode se začne na str. {i + 2}')
    if len(sys.argv) > 2:
        d[i].get_pixmap(dpi=60).save(f'{sys.argv[2]}/p{i + 1:02d}.png')
print('strani:', d.page_count)
print('napake:', len(napake)); [print('  ' + x) for x in napake]
print('prelomi blokov čez stran:', len(prelomi)); [print('  ' + x) for x in prelomi]
print('večje praznine (> 120 pt) zaradi premika bloka kode:', len(praznine)); [print('  ' + x) for x in praznine]
