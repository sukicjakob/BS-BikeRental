# -*- coding: utf-8 -*-
"""Primerjava zgrajenega projekta z referenčnim src/:  primerjava.py <mapa>
Datoteke .al morajo biti enake po normalizaciji (CRLF -> LF, brez praznih vrstic na začetku in koncu),
postavitvi poročila (src/Layouts) bajtno enaki, app.json enak razen id."""
import sys, os, json
REF = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
work = sys.argv[1]


def files(root):
    out = {}
    for dp, _, fs in os.walk(os.path.join(root, 'src')):
        for f in fs:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root).replace('\\', '/')] = open(p, 'rb').read()
    return out


def norm(x):
    return x.decode('utf-8-sig').replace('\r\n', '\n').strip('\n')


ref, got = files(REF), files(work)
bad = []
for k in sorted(set(ref) | set(got)):
    a, b = ref.get(k), got.get(k)
    if a is None or b is None:
        bad.append(('samo v ' + ('gradnji' if a is None else 'referenci'), k))
    elif k.endswith('.al') and norm(a) != norm(b):
        bad.append(('razlika', k))
    elif not k.endswith('.al') and a != b:
        bad.append(('bajti', k))
for b in bad:
    print(' ', *b)
aj = json.load(open(os.path.join(REF, 'app.json'), encoding='utf-8-sig'))
bj = json.load(open(os.path.join(work, 'app.json'), encoding='utf-8-sig'))
aj.pop('id', None); bj.pop('id', None)
print(f'datotek v src: {len(ref)}, razlik: {len(bad)}, app.json enak razen id: {aj == bj}')
