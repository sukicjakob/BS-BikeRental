# -*- coding: utf-8 -*-
"""Preveri, da je koda vsakega koraka v PDF-ju enaka kodi v DOCX (brez presledkov in prelomov)."""
import sys, re
import pymupdf as fitz
from prehod import parse_guide
docx_path, pdf_path = sys.argv[1], sys.argv[2]
d = fitz.open(pdf_path)
txt = []
for p in d:
    for l in p.get_text().split('\n'):
        s = l.strip()
        if s == 'Power your Business' or re.fullmatch(r'\d+', s) or s.startswith('Blok se nadaljuje') or s.startswith('(nadaljevanje,') or (s.startswith('src/') and len(d) and False):
            continue
        txt.append(l)
raw = '\n'.join(txt)
raw = re.sub(r'\n\S+\s*\n?\s*\(nadaljevanje, \d+\. del od \d+\)', '', raw)
flat = re.sub(r'\s+', '', raw)
ok = bad = 0
for sid, title, blocks, *_ in parse_guide(docx_path):
    for path, mode, rows in blocks:
        c = re.sub(r'\s+', '', ''.join(l for _, l in rows))
        if c in flat:
            ok += 1
        else:
            bad += 1
            # poišči prvo neujemanje
            i = 0
            while i < len(c) and c[:i+1] in flat: i += 1
            print(f'NI V PDF: {sid} {path} – ujemanje do znaka {i}: …{c[max(0,i-40):i+40]}')
print(f'bloki kode v PDF enaki DOCX: {ok}, različni: {bad}, strani: {d.page_count}')
