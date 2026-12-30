# -*- coding: utf-8 -*-
"""Iz DOCX izlušči bloke kode z indeksi odstavkov ter stanje datotek pred/po vsakem bloku."""
import sys, re, os, json, pickle, uuid
import docx
from prehod import apply_change, KINDS, REF, LAYOUTS

def extract(path):
    d = docx.Document(path)
    P = d.paragraphs
    blocks = []; step = None; cur = None; steptext = {}
    for i, p in enumerate(P):
        st = p.style.name; t = p.text
        if st in ('heading 3', 'Heading 3'):
            m = re.match(r'Korak (\d+\.\d+\.\d+) – (.*)', t)
            step = m.group(1) if m else None; cur = None
            if step: steptext[step] = []
            continue
        if st == 'Koda datoteka':
            m = re.match(r'(\S+)\s+\((.*)\)', t)
            if m.group(2).startswith('nadaljevanje'):
                cur['paras'].append(i)
            else:
                cur = dict(step=step, path=m.group(1), mode=m.group(2), paras=[i], rows=[])
                blocks.append(cur)
        elif st == 'Koda opomba':
            cur['paras'].append(i)
        elif st in KINDS:
            cur['paras'].append(i); cur['rows'].append((KINDS[st], t))
        else:
            cur = None
            if step: steptext[step].append(t)
    return d, blocks, steptext

def simulate(blocks, steptext):
    files = {}
    done_steps = set()
    for b in blocks:
        s = b['step']
        if s not in done_steps:
            done_steps.add(s)
            text = ' '.join(steptext.get(s, []))
            if all(l in text for l in LAYOUTS) and 'kopirajte' in text.lower():
                for l in LAYOUTS: files[l] = '<binary>'
        old = files.get(b['path'])
        if b['mode'].startswith('dopolnitev'):
            new, _ = apply_change(old, b['rows'], s + ' ' + b['path'])
        else:
            new = '\n'.join(l for _, l in b['rows'])
            if b['path'] == 'app.json': pass
        b['prev'] = old; b['new'] = new
        files[b['path']] = new
    return files

if __name__ == '__main__':
    d, blocks, steptext = extract(sys.argv[1])
    files = simulate(blocks, steptext)
    pickle.dump((blocks, steptext, files), open(sys.argv[2], 'wb'))
    print(len(blocks), 'blokov;', sum(1 for b in blocks if b['mode'].startswith('dopolnitev')), 'dopolnitev')
