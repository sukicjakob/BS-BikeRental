# -*- coding: utf-8 -*-
"""Prehod: gradnja projekta od nič samo iz besedila vodnika (DOCX), prevajanje po vsakem koraku."""
import sys, os, re, shutil, subprocess, uuid, json, difflib
import docx

REF = r'C:\Users\jakob.sukic\OneDrive - Business Solutions d.o.o\Desktop\bikrental\BS-BikeRental'
ALC = r'C:\Users\jakob.sukic\.vscode\extensions\ms-dynamics-smb.al-18.1.2842859\bin\alc.exe'
TPL = r'C:\Users\jakob.sukic\.vscode\extensions\ms-dynamics-smb.al-18.1.2842859\templates\Hello World'


KINDS = {'Koda': 'ctx', 'Koda nova': 'new', 'Koda brisana': 'del', 'Koda izpust': 'gap'}


def parse_guide(path):
    """Vrne [(korak, naslov, [(pot, način, [(vrsta, besedilo)])])] samo iz besedila DOCX."""
    d = docx.Document(path)
    steps = []
    cur = None
    block = None
    for p in d.paragraphs:
        st = p.style.name
        txt = p.text
        if st in ('heading 3', 'Heading 3'):
            m = re.match(r'Korak (\d+\.\d+\.\d+) – (.*)', txt)
            cur = (m.group(1), m.group(2), [], []) if m else None
            if cur:
                steps.append(cur)
            block = None
            continue
        elif st == 'Koda datoteka':
            m = re.match(r'(\S+)\s+\((.*)\)', txt)
            if m.group(2).startswith('nadaljevanje'):
                assert cur[2] and cur[2][-1][0] == m.group(1), 'nadaljevanje brez začetka bloka'
                block = cur[2][-1]
            else:
                block = [m.group(1), m.group(2), []]
                cur[2].append(block)
        elif st == 'Koda opomba':
            pass
        elif st in KINDS:
            block[2].append((KINDS[st], txt))
        else:
            block = None
        if cur is not None and st not in KINDS and st not in ('Koda datoteka', 'Koda opomba'):
            cur[3].append(txt)
    return [(sid, t, [(b[0], b[1], b[2]) for b in bl], ' '.join(tx)) for sid, t, bl, tx in steps]


def count(hay, needle):
    k = len(needle)
    return [i for i in range(len(hay) - k + 1) if hay[i:i + k] == needle]


def apply_change(old_text, rows, where):
    """Uporabi dopolnitev: segmenti med »…«; sidro (sive + prečrtane vrstice) mora biti v datoteki enolično."""
    old = old_text.split('\n')
    segs, cur = [], []
    for kind, line in rows:
        if kind == 'gap':
            if cur:
                segs.append(cur); cur = []
        else:
            cur.append((kind, line))
    if cur:
        segs.append(cur)
    lines = list(old)
    report = []
    pos_prev = 0
    for seg in segs:
        anchor = [l for k, l in seg if k in ('ctx', 'del')]
        repl = [l for k, l in seg if k in ('ctx', 'new')]
        if not any(k in ('new', 'del') for k, _ in seg):
            # glava elementa (samo sive vrstice): prva pojavitev za prejšnjim delom, poišče se s Ctrl+F
            occ = [p for p in count(lines, anchor) if p >= pos_prev]
            assert occ, f'{where}: glave {anchor[:1]} ni za prejšnjim delom'
            pos_prev = occ[0] + len(anchor)
            report.append(f'glava {anchor[0].strip()[:30]}')
            continue
        assert any(k == 'new' or k == 'del' for k, _ in seg) or True
        pos_old = count(old, anchor)
        pos = count(lines, anchor)
        assert len(pos_old) == 1, f'{where}: sidro ni enolično v izvirni datoteki ({len(pos_old)} zadetkov): {anchor[:3]}'
        assert len(pos) == 1, f'{where}: sidro ni enolično v trenutni datoteki ({len(pos)} zadetkov)'
        nb = lambda ls: [l.strip() for l in ls if l.strip()]
        assert len(count(nb(old), nb(anchor))) == 1, f'{where}: sidro brez praznih vrstic ni enolično'
        first_new = next(i for i, (k, _) in enumerate(seg) if k in ('new', 'del'))
        before = [l for k, l in seg[:first_new]]
        assert any(re.search(r'[A-Za-z0-9]', l) for l in before) or pos_old[0] == 0, f'{where}: pred spremembo ni vsebinske vrstice sidra'
        i = pos[0]
        assert i >= pos_prev, f'{where}: sidro je pred glavo elementa'
        lines[i:i + len(anchor)] = repl
        pos_prev = i + len(repl)
        report.append(f'sidro {len(anchor)} vrstic, +{sum(1 for k, _ in seg if k == "new")}')
    return '\n'.join(lines), report


def compile_(work):
    r = subprocess.run([ALC, f'/project:{work}', f'/packagecachepath:{os.path.join(REF, ".alpackages")}', f'/out:{os.path.join(work, "out.app")}'],
                       capture_output=True, text=True, encoding='utf8', errors='replace')
    diags = [l for l in r.stdout.splitlines() if re.search(r': (error|warning) ', l)]
    return r.returncode, diags


LAYOUTS = ['src/Layouts/RentalReport.docx', 'src/Layouts/RentalReport.rdl']


def main(docx_path, work, start=None):
    if os.path.exists(work):
        shutil.rmtree(work)
    if start:
        # gradnja se začne iz stanja ob koncu prejšnje faze (koda_po_fazah/fazaN), GUID se zamenja
        shutil.copytree(start, work)
        a = os.path.join(work, 'app.json')
        t = open(a, encoding='utf8').read().replace('VSTAVITE-SVOJ-GUID', str(uuid.uuid4()))
        open(a, 'w', encoding='utf8').write(t)
    else:
        os.makedirs(work)
    steps = parse_guide(docx_path)
    log = []
    for k, (sid, title, blocks, text) in enumerate(steps):
        action = []
        # Postavitvi poročila nista koda: korak, ki naroči kopiranje obeh datotek, ju kopira iz referenčne rešitve
        if all(l in text for l in LAYOUTS) and 'kopirajte' in text.lower():
            for l in LAYOUTS:
                shutil.copyfile(os.path.join(REF, l.replace('/', os.sep)), os.path.join(work, l.replace('/', os.sep)))
            action.append('kopirani postavitvi poročila')
        if sid == '1.0.1':
            g = str(uuid.uuid4())
            app = open(os.path.join(os.path.dirname(TPL), 'agent', 'app.json'), encoding='utf8').read()
            app = app.replace('{{guid0}}', g).replace('{{projectname}}', 'BSBikeRental').replace('{{publishername}}', 'Default Publisher').replace('{{id+0}}', '50100').replace('{{id+49}}', '50149')
            j = json.loads(app); j.pop('resourceFolders', None); j.pop('target', None)
            open(os.path.join(work, 'app.json'), 'w', encoding='utf8').write(json.dumps(j, indent=2))
            hw = open(os.path.join(TPL, 'HelloWorld.al'), encoding='utf8').read()
            hw = hw.replace('{{rootnamespace}}', 'DefaultPublisher.BSBikeRental').replace('{{id+0}}', '50100').replace('{{projectname}}', 'BSBikeRental')
            open(os.path.join(work, 'HelloWorld.al'), 'w', encoding='utf8').write(hw)
            os.makedirs(os.path.join(work, '.vscode'))
            open(os.path.join(work, '.vscode', 'launch.json'), 'w').write('{"version":"0.2.0","configurations":[]}')
            action.append('AL: Go! (simulirano iz predloge Hello World)')
        if sid == '1.0.2':
            os.remove(os.path.join(work, 'HelloWorld.al'))
            action.append('izbrisan HelloWorld.al')
        for path, mode, rows in blocks:
            full = os.path.join(work, path.replace('/', os.sep))
            existed = os.path.exists(full)
            if mode.startswith('dopolnitev'):
                assert existed, f'{sid}: {path} ne obstaja, vodnik pravi dopolnitev'
                old = open(full, encoding='utf8').read().replace('\r\n', '\n')
                content, rep = apply_change(old, rows, f'{sid} {path}')
                action.append(f'dopolnjena {path} ({"; ".join(rep)})')
            else:
                assert not any(k != 'ctx' for k, _ in rows), f'{sid}: celotna datoteka vsebuje oznake sprememb'
                content = '\n'.join(l for _, l in rows)
                if path == 'app.json':
                    old_id = json.load(open(full, encoding='utf8'))['id']
                    assert 'VSTAVITE-SVOJ-GUID' in content
                    content = content.replace('VSTAVITE-SVOJ-GUID', old_id)
                    action.append('app.json zamenjan, id ohranjen')
                else:
                    assert not existed, f'{sid}: {path} že obstaja, vodnik pravi nova datoteka'
                    action.append('ustvarjena ' + path)
            os.makedirs(os.path.dirname(full) or work, exist_ok=True)
            with open(full, 'w', encoding='utf8', newline='\r\n') as f:
                f.write(content)
        rc, diags = compile_(work)
        status = 'OK' if rc == 0 and not diags else f'NAPAKA rc={rc}'
        log.append((sid, title, '; '.join(action) or '(brez spremembe kode)', status, diags))
        print(f'{sid:6} {status:12} {title} | {"; ".join(action)}')
        for dline in diags:
            print('      ', dline)
        # posnetek stanja ob koncu vsake faze: <mapa>_fazaN (za primerjavo s koda_po_fazah/fazaN)
        phase = sid.split('.')[0]
        if k == len(steps) - 1 or steps[k + 1][0].split('.')[0] != phase:
            snap = work.rstrip('\\/') + '_faza' + phase
            if os.path.exists(snap):
                shutil.rmtree(snap)
            shutil.copytree(work, snap, ignore=shutil.ignore_patterns('*.app', '.alpackages', 'Translations', '.vscode'))
            print(f'       posnetek stanja po FAZI {phase}: {snap}')
    return steps, log


if __name__ == '__main__':
    # prehod.py <docx> <prazna mapa> [--start <mapa stanja prejšnje faze>]
    a = sys.argv[1:]
    st = None
    if '--start' in a:
        i = a.index('--start'); st = a[i + 1]; del a[i:i + 2]
    steps, log = main(a[0], a[1], st)
    bad = [l for l in log if l[3] != 'OK']
    print('korakov:', len(log), 'neuspešnih:', len(bad))
