# -*- coding: utf-8 -*-
"""Primerja gradnjo (posnetek prehoda) s koda_po_fazah/fazaN.  Uporaba: primerjava_faza.py <mapa> <N>
Datoteke morajo biti bajtno identične; v app.json se GUID gradnje zamenja z VSTAVITE-SVOJ-GUID."""
import sys, os, json
KODA = r'C:\Users\jakob.sukic\OneDrive - Business Solutions d.o.o\Desktop\bikrental\BS-BikeRental\Vodnik\koda_po_fazah'
work, n = sys.argv[1], sys.argv[2]
ref = os.path.join(KODA, 'faza' + n)


def files(root, skip=('Translations', '.vscode', '.alpackages')):
    out = set()
    for r, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in skip]
        for f in fs:
            if not f.endswith('.app'):
                out.add(os.path.relpath(os.path.join(r, f), root).replace('\\', '/'))
    return out


a, b = files(ref), files(work)
print(f'samo v faza{n}:', sorted(a - b)); print('samo v gradnji:', sorted(b - a))
bad = len(a ^ b)
for f in sorted(a & b):
    x = open(os.path.join(ref, f), 'rb').read(); y = open(os.path.join(work, f), 'rb').read()
    if f == 'app.json':
        y = y.replace(json.loads(y.decode('utf8'))['id'].encode(), b'VSTAVITE-SVOJ-GUID')
    bad += x != y
    print(('IDENTIČNO ' if x == y else 'RAZLIČNO  ') + f)
print('neidentičnih:', bad)
