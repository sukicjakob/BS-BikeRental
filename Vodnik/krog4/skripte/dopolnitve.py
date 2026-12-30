# -*- coding: utf-8 -*-
"""Krog 4: prikaz dopolnitve z jasnim mestom vstavljanja.
- vstavljen element je v celoti rumen (premik vstavka na naravno mejo elementa),
- nad vsakim delom so sive glave elementov (field/trigger/procedure/action …), v katere spada,
  oziroma glava prejšnjega elementa, za katerega se nov element doda."""
import difflib, re
from docbuilder import _count, GAP

DECL = re.compile(r'^(field|key|fieldgroup|trigger|procedure|local procedure|internal procedure|action|actionref|group|repeater|part|area|'
                  r'dataitem|column|requestpage|tableelement|fieldelement|textelement|fieldattribute|value|modify|addafter|addbefore|addlast|addfirst|'
                  r'layout|actions|fields|keys|views|elements|schema|dataset|rendering|labels|var|permissions|'
                  r'\[EventSubscriber|\[IntegrationEvent|\[BusinessEvent)\b')
OBJ = re.compile(r'^(table|tableextension|page|pageextension|codeunit|report|query|xmlport|enum|enumextension|permissionset)\s+\d+')
CLOSE = {'}', 'end;', 'end'}
NEAR = 6   # glava, oddaljena največ toliko vrstic od sidra, se priključi sidru


def ind(l):
    return len(l) - len(l.lstrip(' '))


def is_decl(l):
    s = l.strip()
    return bool(DECL.match(s)) and not OBJ.match(s)


def badness(blk):
    ne = [l for l in blk if l.strip()]
    if not ne:
        return 0
    first, last = ne[0], ne[-1]
    mi = min(ind(l) for l in ne)
    b = (ind(first) - mi) + (ind(last) - mi) + abs(ind(first) - ind(last))
    if first.strip() in CLOSE or first.strip().startswith('end;') or first.strip().startswith('until '):
        b += 4
    if last.strip() in ('{', 'begin', 'var') or (is_decl(last) and len(ne) > 1):
        b += 4
    return b + (ind(first) + ind(last)) / 100.0


def _shift_inserts(old, new, ops):
    """Vstavek postavi tako, da je v celoti en element: premik (enake vrstice pred/za njim)
    ali razdelitev na dva vstavka okoli vrstice, ki je enaka prvi naslednji nespremenjeni."""
    ops = [list(o) for o in ops]
    k = 0
    while k < len(ops):
        t, i1, i2, j1, j2 = ops[k]
        if t != 'insert':
            k += 1
            continue
        lo = 0
        while (k > 0 and ops[k - 1][0] == 'equal' and j1 - lo - 1 >= ops[k - 1][3]
               and new[j1 - lo - 1] == new[j2 - lo - 1]):
            lo += 1
        hi = 0
        while (k + 1 < len(ops) and ops[k + 1][0] == 'equal' and j2 + hi < ops[k + 1][4]
               and new[j1 + hi] == new[j2 + hi]):
            hi += 1
        cands = [(badness(new[j1 + s:j2 + s]), -s, ('shift', s)) for s in range(-lo, hi + 1)]
        if k + 1 < len(ops) and ops[k + 1][0] == 'equal':
            for p in range(j1, j2):
                if new[p] == new[j2] and p > j1:
                    cands.append((badness(new[j1:p]) + badness(new[p + 1:j2 + 1]) + 0.5, 1, ('split', p)))
        best = min(cands)[2]
        prev = ops[k - 1] if k > 0 and ops[k - 1][0] == 'equal' else None
        nxt = ops[k + 1] if k + 1 < len(ops) and ops[k + 1][0] == 'equal' else None
        if best[0] == 'shift' and best[1] != 0:
            s_ = best[1]
            ops[k] = ['insert', i1 + s_, i2 + s_, j1 + s_, j2 + s_]
            if prev:
                prev[2] += s_; prev[4] += s_
            if nxt:
                nxt[1] += s_; nxt[3] += s_
        elif best[0] == 'split':
            p = best[1]
            # A = new[j1:p] vstavljen pred stari i1; stara vrstica i1 = new[p]; B = new[p+1:j2+1] vstavljen za njo
            new_ops = [['insert', i1, i1, j1, p], ['equal', i1, i1 + 1, p, p + 1], ['insert', i1 + 1, i1 + 1, p + 1, j2 + 1]]
            nxt[1] += 1; nxt[3] += 1
            ops[k:k + 1] = new_ops
            k += 2
        k += 1
    return [tuple(o) for o in ops if not (o[0] == 'equal' and o[1] == o[2]) and not (o[0] == 'insert' and o[3] == o[4])]


def ancestors(old, pos, level):
    """Glave elementov nad vrstico pos (v stari datoteki), od najbližje navzven, za vrstice z zamikom level.
    Zaključen sosednji element (} ali end; na nižjem zamiku) se preskoči do njegove glave."""
    out = []
    cur = level
    skip = None
    for i in range(pos - 1, -1, -1):
        l = old[i]
        if not l.strip():
            continue
        if skip is not None:
            if ind(l) == skip and is_decl(l) and l.strip() != 'var':
                skip = None
                continue
            elif ind(l) < skip:
                skip = None
            else:
                continue
        if ind(l) < cur:
            st = l.strip()
            if st in ('}', 'end;'):
                skip = ind(l)
                continue
            if st in ('{', 'begin', 'var'):
                continue
            if OBJ.match(st) or ind(l) == 0:
                break
            if is_decl(l):
                out.append(i)
            cur = ind(l)
    return out


def sibling(old, pos, level):
    """Glava prejšnjega elementa na isti ravni (za vstavljanje novega elementa za njim)."""
    for i in range(pos - 1, -1, -1):
        l = old[i]
        if not l.strip():
            continue
        if ind(l) < level and l.strip() not in ('{', '}', 'begin', 'end;'):
            return None
        if ind(l) == level and l.strip() == 'var':
            prevl = next((old[k] for k in range(i - 1, -1, -1) if old[k].strip()), '')
            if re.match(r'^(local |internal )?(procedure|trigger) ', prevl.strip()):
                continue
            return None
        if ind(l) == level and is_decl(l):
            return i
    return None


def uniq(old, i):
    s = old[i].strip()
    return sum(1 for l in old if l.strip() == s) == 1


def headers_for(old, new, tag, i1, i2, j1, j2):
    """Vrne indekse glav (v stari datoteki), ki povedo, kam spada sprememba."""
    lines = new[j1:j2] if tag == 'insert' else old[i1:i2] + new[j1:j2]
    ne = [l for l in lines if l.strip()]
    if not ne:
        return []
    level = min(ind(l) for l in ne)
    first = ne[0]
    hs = []
    anc = ancestors(old, i1, level)
    # veriga glav navzven do prve enolične
    for a in anc:
        hs.append(a)
        if uniq(old, a):
            break
    # nov element na isti ravni: glava prejšnjega elementa
    if is_decl(first) or first.strip().startswith('//') or first.strip().startswith('['):
        s = sibling(old, i1, level)
        if s is not None:
            hs.append(s)
    return sorted(set(hs))


def diff_rows2(old_text, new_text):
    old = old_text.split('\n'); new = new_text.split('\n')
    ops = difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes()
    ops = _shift_inserts(old, new, ops)
    _bare = {'var', 'begin', 'end;', 'end', '{', '}', 'else', 'repeat', 'trigger', 'actions', 'fields', 'keys', 'layout'}
    has = lambda ls: any(re.search(r'[A-Za-z0-9]', l) and l.strip() not in _bare for l in ls)
    nb = lambda ls: [l.strip() for l in ls if l.strip()]
    hunks = []
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal':
            continue
        cb = ca = 1
        while True:
            a, b = max(0, i1 - cb), min(len(old), i2 + ca)
            before, after = old[a:i1], old[i2:b]
            ok = _count(old, old[a:b]) == 1 and _count(nb(old), nb(old[a:b])) == 1 \
                and (a == 0 or has(before)) and (b == len(old) or has(after))
            if ok or (a == 0 and b == len(old)):
                break
            if (a > 0) and (not has(before) or cb <= ca):
                cb += 1
            elif b < len(old):
                ca += 1
            else:
                cb += 1
        hs = headers_for(old, new, tag, i1, i2, j1, j2)
        # bližnje glave priključi sidru
        hs = [h for h in hs if not (a <= h < b)]
        while hs and a - hs[-1] <= NEAR:
            a = hs.pop()
        hunks.append([a, b, hs])
    # združi prekrivajoče se ali sosednje dele
    merged = []
    for a, b, hs in hunks:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
            merged[-1][2] = sorted(set(merged[-1][2]) | {h for h in hs if h < merged[-1][0]})
        else:
            merged.append([a, b, hs])
    rows = []
    shown_end = 0
    for hi, (a, b, hs) in enumerate(merged):
        hs = [h for h in hs if h >= shown_end and h < a]
        # skupine glav: sosednje (≤ NEAR) v enem odseku
        groups = []
        for h in hs:
            if groups and h - groups[-1][1] <= NEAR:
                groups[-1][1] = h + 1
            else:
                groups.append([h, h + 1])
        def first_after(g0, g1, start):
            seq = [l.strip() for l in old[g0:g1]]
            for p in range(start, len(old) - len(seq) + 1):
                if [l.strip() for l in old[p:p + len(seq)]] == seq:
                    return p
            return None
        ok_groups = []
        start = shown_end
        for g0, g1 in groups:
            if first_after(g0, g1, start) == g0:
                ok_groups.append((g0, g1)); start = g1
        for g0, g1 in ok_groups:
            if g0 > 0:
                rows.append(('gap', ' ' * ind(old[g0]) + GAP))
            for i in range(g0, g1):
                rows.append(('ctx', old[i]))
        if a > 0:
            ref = old[a] if old[a].strip() else (old[a + 1] if a + 1 < len(old) else '')
            rows.append(('gap', ' ' * ind(ref) + GAP))
        for tag, i1, i2, j1, j2 in ops:
            if i2 < a or i1 > b:
                continue
            if tag == 'equal':
                for i in range(max(i1, a), min(i2, b)):
                    rows.append(('ctx', old[i]))
            else:
                if not (a <= i1 and i2 <= b):
                    continue
                for i in range(i1, i2):
                    rows.append(('del', old[i]))
                for j in range(j1, j2):
                    rows.append(('new', new[j]))
        shown_end = b
        if b < len(old) and hi == len(merged) - 1:
            rows.append(('gap', ' ' * ind(old[b]) + GAP))
    return rows
