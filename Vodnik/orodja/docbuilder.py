# -*- coding: utf-8 -*-
"""Gradnik DOCX vodnika na osnovi BS predloge (izvirna naloga)."""
import copy, difflib, re
from xml.sax.saxutils import escape
import docx
from docx.oxml import parse_xml

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = f'xmlns:w="{W}"'

BLACK = '000000'
CODE_BG = 'F2F2F2'
NEW_BG = 'FFF2CC'
CODE_BORDER = 'BFBFBF'
NOTE_BG = 'EAF1FB'
WARN_BG = 'FDECEA'
SLIKA_COLOR = 'C00000'


def _t(text):
    return f'<w:t xml:space="preserve">{escape(text)}</w:t>'


def runs(text, base_rpr=''):
    """Preprosta oznaka: **krepko**, `koda`."""
    out = []
    parts = re.split(r'(\*\*.+?\*\*|`.+?`)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            inner = part[2:-2]
            # znotraj krepkega dovolimo `kodo`
            for sub in re.split(r'(`.+?`)', inner):
                if not sub:
                    continue
                if sub.startswith('`'):
                    out.append(f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:b/><w:color w:val="{BLACK}"/><w:sz w:val="19"/></w:rPr>{_t(sub[1:-1])}</w:r>')
                else:
                    out.append(f'<w:r><w:rPr><w:b/><w:color w:val="{BLACK}"/>{base_rpr}</w:rPr>{_t(sub)}</w:r>')
        elif part.startswith('`') and part.endswith('`'):
            out.append(f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:color w:val="{BLACK}"/><w:sz w:val="19"/></w:rPr>{_t(part[1:-1])}</w:r>')
        else:
            out.append(f'<w:r><w:rPr><w:color w:val="{BLACK}"/>{base_rpr}</w:rPr>{_t(part)}</w:r>')
    return ''.join(out)


GAP = '…'


def _count(hay, needle):
    k = len(needle)
    return sum(1 for i in range(len(hay) - k + 1) if hay[i:i + k] == needle)


def _slide(old, new, ops):
    """Vstavljeni blok, ki se začne z zaključnim oklepajem obstoječega elementa (npr. '}'),
    premakne za vrstico navzdol, da je rumeno obarvan natanko nov element."""
    ops = [list(o) for o in ops]
    closing = {'}', '{ }', '} }', 'end;'}
    k = 0
    while k < len(ops):
        t, i1, i2, j1, j2 = ops[k]
        if t == 'insert' and k + 1 < len(ops) and ops[k + 1][0] == 'equal':
            nx = ops[k + 1]
            while (new[j1].strip() in closing and new[j1] == new[j2] and nx[2] - nx[1] > 1):
                if k > 0 and ops[k - 1][0] == 'equal':
                    ops[k - 1][2] += 1; ops[k - 1][4] += 1
                else:
                    ops.insert(k, ['equal', i1, i1 + 1, j1, j1 + 1]); k += 1
                i1 += 1; i2 += 1; j1 += 1; j2 += 1
                ops[k] = [t, i1, i2, j1, j2]
                nx[1] += 1; nx[3] += 1
        k += 1
    return [tuple(o) for o in ops]


def diff_rows(old_text, new_text):
    """Vrstice za prikaz dopolnitve: sidro (ctx), nove (new), brisane (del), izpust (gap).
    Sidro vsake spremembe je razširjeno, dokler ni v stari datoteki enolično in ne vsebuje
    vsaj ene vsebinske vrstice pred in za spremembo."""
    old = old_text.split('\n'); new = new_text.split('\n')
    ops = difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes()
    ops = _slide(old, new, ops)
    # vsebinska vrstica: ne samo ključna beseda (var, begin, end; …), da novinec sidro prepozna
    _bare = {'var', 'begin', 'end;', 'end', '{', '}', 'else', 'repeat', 'trigger', 'actions', 'fields', 'keys', 'layout'}
    has = lambda ls: any(re.search(r'[A-Za-z0-9]', l) and l.strip() not in _bare for l in ls)
    hunks = []
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal':
            continue
        cb = ca = 1
        while True:
            a, b = max(0, i1 - cb), min(len(old), i2 + ca)
            before, after = old[a:i1], old[i2:b]
            nb = lambda ls: [l.strip() for l in ls if l.strip()]
            # sidro mora biti enolično tudi brez praznih vrstic in zamikov (tako ga išče novinec s Ctrl+F)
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
        hunks.append([a, b])
    merged = []
    for h in hunks:
        if merged and h[0] <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], h[1])
        else:
            merged.append(h)
    rows = []
    def indent_of(l):
        return l[:len(l) - len(l.lstrip())]
    for hi, (a, b) in enumerate(merged):
        if a > 0:
            ref = old[a] if old[a].strip() else (old[a + 1] if a + 1 < len(old) else '')
            rows.append(('gap', indent_of(ref) + GAP))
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
        if b < len(old) and hi == len(merged) - 1:
            ref = old[b - 1] if old[b - 1].strip() else old[b]
            rows.append(('gap', indent_of(old[b]) + GAP))
    return rows

PAGE_PT = 668  # uporabna višina za vrstice bloka kode na prazni strani (pt), brez glave
HEADER_PT = 20  # glava bloka
NOTE_PT = 12   # vrstica »Blok se nadaljuje …«


CHARS_PER_LINE = 88  # znakov Consolas 8,5 pt v eni vrstici bloka; daljša vrstica se prelomi


def _h(row):
    """Višina vrstice bloka v pt: vrstica s kodo 10 pt (prelomljena 10 pt na vsak del), prazna 5 pt."""
    t = row[1]
    if not t.strip():
        return 5
    return 10 * (1 + max(0, len(t) - 1) // CHARS_PER_LINE)


def split_rows(rows, first_limit=PAGE_PT):
    """Blok razdeli na dele: prvi del do first_limit pt, ostali do PAGE_PT.
    Prelom je na prazni vrstici ali za vrstico '}', če je ta v zadnji tretjini dela."""
    if block_height(rows) <= first_limit:
        return [rows]
    parts, cur, h, best = [], [], 0, None
    limit = (first_limit - NOTE_PT - 8) / 1.03
    for r in rows:
        if h + _h(r) > limit:
            cut = best if (best and best > len(cur) * 2 // 3) else len(cur)
            parts.append(cur[:cut]); cur = cur[cut:]
            h = sum(_h(x) for x in cur); best = None
            limit = (PAGE_PT - NOTE_PT - 8) / 1.03
        cur.append(r); h += _h(r)
        if not r[1].strip() or r[1].strip() == '}':
            best = len(cur)
    if cur:
        parts.append(cur)
    return parts


def block_height(rows):
    """Ocenjena višina bloka od spodnjega roba glave do zadnje vrstice (umerjeno na PDF iz Worda)."""
    return int(sum(_h(r) for r in rows) * 1.03 + 8)


class Guide:
    def __init__(self):
        self.items = []          # xml nizi
        self.steps = []          # (id, naslov)
        self.code_blocks = []    # (step, path, content)
        self.slike = []          # (id, opis)
        self.current_step = None
        self.long_blocks = []    # indeksi blokov, daljših od ene strani (razdeljeni z oznako)

    # --- osnovni elementi
    def add(self, xml):
        self.items.append(xml)

    def h1(self, text, page_break=True):
        pb = '<w:pageBreakBefore/>' if page_break else ''
        self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="Heading1"/>{pb}<w:spacing w:after="200"/><w:ind w:left="0" w:firstLine="0"/></w:pPr><w:r>{_t(text)}</w:r></w:p>')

    def _gap_before_heading(self):
        """Pred naslovom naloge ali koraka je natanko ena prazna vrstica (Jakobova ročna ureditev v Wordu),
        razen neposredno za drugim naslovom."""
        while self.items and self._is_empty_par(self.items[-1]):
            self.items.pop()
        if self.items and 'w:pStyle w:val="Heading' not in self.items[-1]:
            self.add(f'<w:p {NS}><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:p>')

    @staticmethod
    def _is_empty_par(xml):
        return xml.startswith('<w:p') and '<w:t' not in xml and 'w:pStyle w:val="Koda' not in xml and 'fldChar' not in xml

    def h2(self, label, title=None):
        self._gap_before_heading()
        if title is None:
            body = f'<w:r>{_t(label)}</w:r>'
        else:
            body = f'<w:r>{_t(label)}</w:r><w:r><w:tab/></w:r><w:r>{_t(title)}</w:r>'
        self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="Heading2"/><w:tabs><w:tab w:val="left" w:pos="2000"/></w:tabs><w:spacing w:before="200" w:after="100" w:line="249" w:lineRule="auto"/><w:ind w:left="0" w:firstLine="0"/></w:pPr>{body}</w:p>')

    def h3(self, step_id, title):
        self._gap_before_heading()
        self.current_step = step_id
        self.steps.append((step_id, title))
        self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="Heading3"/><w:spacing w:before="220" w:after="80"/><w:ind w:left="0" w:firstLine="0"/></w:pPr><w:r>{_t("Korak " + step_id + " – " + title)}</w:r></w:p>')

    def h3plain(self, title):
        self._gap_before_heading()
        self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="Heading3"/><w:spacing w:before="220" w:after="80"/><w:ind w:left="0" w:firstLine="0"/></w:pPr><w:r>{_t(title)}</w:r></w:p>')

    def p(self, text, keep_next=False, after=110, italic=False):
        kn = '<w:keepNext/>' if keep_next else ''
        rpr = '<w:i/>' if italic else ''
        self.add(f'<w:p {NS}><w:pPr>{kn}<w:spacing w:after="{after}"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>{runs(text, rpr)}</w:p>')

    def lead(self, label, text):
        """Odstavek z oznako, npr. **Kaj naredite:** besedilo."""
        self.p(f'**{label}** {text}' if text else f'**{label}**', keep_next=not text, after=60 if not text else 100)

    def bullets(self, items):
        for it in items:
            self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="24"/></w:numPr><w:spacing w:after="30"/><w:ind w:left="600" w:hanging="300"/><w:jc w:val="left"/></w:pPr>{runs(it)}</w:p>')
        self._spacer()

    def numbered(self, items):
        for i, it in enumerate(items, 1):
            self.add(f'<w:p {NS}><w:pPr><w:tabs><w:tab w:val="left" w:pos="600"/></w:tabs><w:spacing w:after="30"/><w:ind w:left="600" w:hanging="300"/><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:color w:val="{BLACK}"/></w:rPr>{_t(str(i) + ".")}</w:r><w:r><w:tab/></w:r>{runs(it)}</w:p>')
        self._spacer()

    def _spacer(self):
        self.add(f'<w:p {NS}><w:pPr><w:spacing w:after="0" w:line="120" w:lineRule="exact"/><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:p>')

    def box(self, label, paras, bg=NOTE_BG, border='8EAADB'):
        """Okvir (Pomembno, Namig, Zahteve iz naloge). paras: seznam nizov; niz, ki se začne z '- ', je alineja."""
        bdr = f'<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="{border}"/><w:left w:val="single" w:sz="18" w:space="6" w:color="{border}"/><w:bottom w:val="single" w:sz="4" w:space="4" w:color="{border}"/><w:right w:val="single" w:sz="4" w:space="4" w:color="{border}"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>'
        allp = [('**' + label + '**', False)] + [(x, x.startswith('- ')) for x in paras]
        for i, (text, is_b) in enumerate(allp):
            last = i == len(allp) - 1
            kn = '<w:keepNext/>' if i == 0 else ''
            if is_b:
                text = text[2:]
                self.add(f'<w:p {NS}><w:pPr>{kn}{bdr}<w:tabs><w:tab w:val="left" w:pos="540"/></w:tabs><w:spacing w:after="20"/><w:ind w:left="540" w:right="120" w:hanging="300"/><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:color w:val="{BLACK}"/></w:rPr>{_t("•")}</w:r><w:r><w:tab/></w:r>{runs(text, '<w:sz w:val="19"/>')}</w:p>')
            else:
                self.add(f'<w:p {NS}><w:pPr>{kn}{bdr}<w:spacing w:after="40"/><w:ind w:left="240" w:right="120" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>{runs(text, '<w:sz w:val="19"/>')}</w:p>')
        self._spacer()
        self._spacer()

    def zahteve(self, paras):
        self.box('Zahteve iz naloge', paras, bg='F2F2F2', border='A6A6A6')

    def pomembno(self, paras):
        self.box('Pomembno', paras, bg=WARN_BG, border='C00000')

    def namig(self, paras, label='Namig'):
        self.box(label, paras)

    def slika(self, sid, opis):
        self.slike.append((sid, opis))
        bdr = f'<w:pBdr><w:top w:val="dashed" w:sz="6" w:space="6" w:color="{SLIKA_COLOR}"/><w:left w:val="dashed" w:sz="6" w:space="6" w:color="{SLIKA_COLOR}"/><w:bottom w:val="dashed" w:sz="6" w:space="6" w:color="{SLIKA_COLOR}"/><w:right w:val="dashed" w:sz="6" w:space="6" w:color="{SLIKA_COLOR}"/></w:pBdr>'
        self.add(f'<w:p {NS}><w:pPr>{bdr}<w:spacing w:before="120" w:after="240"/><w:ind w:left="240" w:right="240" w:firstLine="0"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{SLIKA_COLOR}"/></w:rPr>{_t(f"[SLIKA {sid}: {opis}]")}</w:r></w:p>')

    def table(self, rows, widths, header=True, font_sz=18):
        total = sum(widths)
        grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        trs = []
        for ri, row in enumerate(rows):
            tcs = []
            for ci, cell in enumerate(row):
                hdr = header and ri == 0
                shd = '<w:shd w:val="clear" w:color="auto" w:fill="404040"/>' if hdr else ''
                rpr_extra = f'<w:sz w:val="{font_sz}"/>'
                if hdr:
                    cell_runs = f'<w:r><w:rPr><w:b/><w:color w:val="FFFFFF"/><w:sz w:val="{font_sz}"/></w:rPr>{_t(cell)}</w:r>'
                else:
                    cell_runs = runs(cell, rpr_extra)
                tcs.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[ci]}" w:type="dxa"/>{shd}</w:tcPr><w:p><w:pPr><w:spacing w:before="20" w:after="20"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>{cell_runs}</w:p></w:tc>')
            trpr = '<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' if (header and ri == 0) else '<w:trPr><w:cantSplit/></w:trPr>'
            trs.append(f'<w:tr>{trpr}{"".join(tcs)}</w:tr>')
        b = '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="A6A6A6"/><w:left w:val="single" w:sz="4" w:color="A6A6A6"/><w:bottom w:val="single" w:sz="4" w:color="A6A6A6"/><w:right w:val="single" w:sz="4" w:color="A6A6A6"/><w:insideH w:val="single" w:sz="4" w:color="A6A6A6"/><w:insideV w:val="single" w:sz="4" w:color="A6A6A6"/></w:tblBorders>'
        self.add(f'<w:tbl {NS}><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/>{b}<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl>')
        self._spacer()
        self._spacer()

    def code(self, path, content, prev=None, mode=None, label_extra=''):
        """prev=None: celotna vsebina nove datoteke. prev=niz: samo spremembe s sidrom."""
        if prev is None:
            if mode is None:
                mode = 'nova datoteka'
            rows = [('ctx', l) for l in content.split('\n')]
        else:
            if mode is None:
                mode = 'dopolnitev – vpišite rumene vrstice'
            rows = diff_rows(prev, content)
        idx = len(self.code_blocks)
        self.code_blocks.append((self.current_step, path, content, prev))
        self._keep_previous_with_code(block_height(rows))
        # Blok drži skupaj Word (Keep with next na vseh vrsticah razen zadnje): če ne gre na preostanek
        # strani, se premakne na novo stran. Razdeli se samo blok, daljši od ene strani.
        parts = split_rows(rows) if block_height(rows) > PAGE_PT else [rows]
        if len(parts) > 1:
            self.long_blocks.append(idx)
        probe = False
        for pi, part in enumerate(parts):
            if pi == 0:
                hdr = (f"   ({mode}, 1. del od {len(parts)})" if len(parts) > 1 else f"   ({mode})") + label_extra
            else:
                hdr = f"   (nadaljevanje, {pi + 1}. del od {len(parts)})"
            self._code_header(path, hdr, page_break=pi > 0)
            self._code_rows(part, cont_note=pi < len(parts) - 1, keep_all=not probe)
        self._spacer()

    def _keep_previous_with_code(self, block_h):
        """Kratek odstavek tik pred blokom kode (npr. »Zakaj: …«) ostane na isti strani kot koda,
        če skupaj z glavo in blokom še gre na eno stran."""
        if not self.items:
            return
        last = self.items[-1]
        text = re.sub(r'<[^>]+>', '', last)
        if last.startswith('<w:p') and '<w:pPr>' in last and 'w:pStyle w:val="Heading' not in last \
                and 'keepNext' not in last and 0 < len(text) <= 350 \
                and block_h + HEADER_PT + 14 * (len(text) // 95 + 1) + 8 <= PAGE_PT:
            self.items[-1] = last.replace('<w:pPr>', '<w:pPr><w:keepNext/>', 1)

    def _code_header(self, path, hdr, page_break=False):
        hdr_bdr = f'<w:pBdr><w:top w:val="single" w:sz="4" w:space="2" w:color="404040"/><w:left w:val="single" w:sz="4" w:space="4" w:color="404040"/><w:bottom w:val="single" w:sz="4" w:space="2" w:color="404040"/><w:right w:val="single" w:sz="4" w:space="4" w:color="404040"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="404040"/>'
        pb = '<w:pageBreakBefore/>' if page_break else ''
        self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="KodaDatoteka"/><w:keepNext/>{pb}{hdr_bdr}<w:spacing w:before="100" w:after="0"/><w:ind w:left="80" w:right="80" w:firstLine="0"/><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:b/><w:color w:val="FFFFFF"/><w:sz w:val="17"/></w:rPr>{_t(path)}</w:r><w:r><w:rPr><w:color w:val="D9D9D9"/><w:sz w:val="16"/></w:rPr>{_t(hdr)}</w:r></w:p>')

    def _code_rows(self, rows, cont_note=False, keep_all=True):
        bdr = f'<w:pBdr><w:top w:val="single" w:sz="4" w:space="2" w:color="{CODE_BORDER}"/><w:left w:val="single" w:sz="4" w:space="4" w:color="{CODE_BORDER}"/><w:bottom w:val="single" w:sz="4" w:space="2" w:color="{CODE_BORDER}"/><w:right w:val="single" w:sz="4" w:space="4" w:color="{CODE_BORDER}"/></w:pBdr>'
        styles = {'ctx': ('Koda', CODE_BG, '1F1F1F', ''), 'new': ('KodaNova', NEW_BG, '1F1F1F', ''),
                  'del': ('KodaBrisana', 'FBE3E3', 'C00000', '<w:strike/>'), 'gap': ('KodaIzpust', CODE_BG, '404040', '<w:b/>'),
                  'note': ('KodaOpomba', '404040', 'FFFFFF', '<w:i/>')}
        if cont_note:
            rows = rows + [('note', 'Blok se nadaljuje na naslednji strani ↓')]
        n = len(rows)
        for j, (kind, line) in enumerate(rows):
            sid, fill, color, extra = styles[kind]
            # celoten blok ostane na isti strani
            kn = '<w:keepNext/>' if (j < n - 1 and (keep_all or j < 4)) else ''
            if line.strip():
                spacing = '<w:spacing w:before="0" w:after="0" w:line="200" w:lineRule="exact"/>'
            else:
                spacing = '<w:spacing w:before="0" w:after="0" w:line="100" w:lineRule="exact"/>'
            txt = _t(line) if line else ''
            # prelomljeno nadaljevanje dolge vrstice je zamaknjeno 6 znakov globlje od začetka vrstice
            lead = len(line) - len(line.lstrip(' ')) if kind not in ('gap', 'note') else 0
            hang = round((lead + 6) * 93.5)
            ind = f'<w:ind w:left="{80 + hang}" w:right="80" w:hanging="{hang}"/>'
            font = 'Calibri' if kind in ('gap', 'note') else 'Consolas'
            size = 22 if kind == 'gap' else (16 if kind == 'note' else 17)
            self.add(f'<w:p {NS}><w:pPr><w:pStyle w:val="{sid}"/>{kn}{bdr}<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>{spacing}{ind}<w:jc w:val="{"right" if kind == "note" else "left"}"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>{extra}<w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr>{txt}</w:r></w:p>')

    def tree(self, text):
        bdr = f'<w:pBdr><w:top w:val="single" w:sz="4" w:space="2" w:color="{CODE_BORDER}"/><w:left w:val="single" w:sz="4" w:space="4" w:color="{CODE_BORDER}"/><w:bottom w:val="single" w:sz="4" w:space="2" w:color="{CODE_BORDER}"/><w:right w:val="single" w:sz="4" w:space="4" w:color="{CODE_BORDER}"/></w:pBdr>'
        lines = text.split('\n')
        for j, line in enumerate(lines):
            kn = '<w:keepNext/>' if j < len(lines) - 1 else ''
            self.add(f'<w:p {NS}><w:pPr>{kn}{bdr}<w:shd w:val="clear" w:color="auto" w:fill="{CODE_BG}"/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="80" w:right="80" w:firstLine="0"/><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:color w:val="1F1F1F"/><w:sz w:val="16"/></w:rPr>{_t(line)}</w:r></w:p>')
        self._spacer()
        self._spacer()

    def toc(self):
        self.add(f'<w:p {NS}><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Kazalo se posodobi ob odprtju dokumenta (desni klik → Update Field).</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


EXTRA_STYLES = f'''
<w:style {NS} w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="9"/><w:unhideWhenUsed/><w:qFormat/><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="280" w:after="100"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:eastAsia="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:b/><w:color w:val="404040"/><w:sz w:val="26"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8308"/></w:tabs><w:spacing w:before="200" w:after="60"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr><w:rPr><w:b/><w:color w:val="404040"/><w:sz w:val="24"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="left" w:pos="1250"/><w:tab w:val="right" w:leader="dot" w:pos="8308"/></w:tabs><w:spacing w:before="0" w:after="60"/><w:ind w:left="240" w:firstLine="0"/><w:jc w:val="left"/></w:pPr><w:rPr><w:color w:val="333132"/><w:sz w:val="19"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:customStyle="1" w:styleId="Koda"><w:name w:val="Koda"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:noProof/><w:sz w:val="16"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:customStyle="1" w:styleId="KodaNova"><w:name w:val="Koda nova"/><w:basedOn w:val="Koda"/><w:qFormat/><w:rPr><w:sz w:val="17"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:customStyle="1" w:styleId="KodaBrisana"><w:name w:val="Koda brisana"/><w:basedOn w:val="Koda"/><w:qFormat/><w:rPr><w:strike/><w:sz w:val="17"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:customStyle="1" w:styleId="KodaIzpust"><w:name w:val="Koda izpust"/><w:basedOn w:val="Koda"/><w:qFormat/><w:rPr><w:sz w:val="17"/></w:rPr></w:style>
|<w:style {NS} w:type="paragraph" w:customStyle="1" w:styleId="KodaOpomba"><w:name w:val="Koda opomba"/><w:basedOn w:val="Koda"/><w:qFormat/></w:style>
|<w:style {NS} w:type="paragraph" w:customStyle="1" w:styleId="KodaDatoteka"><w:name w:val="Koda datoteka"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:after="0"/><w:ind w:left="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:noProof/><w:sz w:val="17"/></w:rPr></w:style>
'''


def build_docx(template, out_path, guide, cover):
    """cover: {(besedilo prejšnjega nepraznega odstavka ali None, besedilo odstavka v predlogi): novo besedilo}
    za naslovnico (vse pojavitve, tudi v obeh različicah okvirjev)."""
    d = docx.Document(template)
    body = d.element.body
    children = list(body.iterchildren())
    wtag = lambda el: el.tag.split('}')[1]

    # 1. poišči naslov Kazalo in odstavek z mejo prvega razdelka
    kaz_idx = sect_idx = None
    for i, el in enumerate(children):
        if wtag(el) == 'p':
            txt = ''.join(t.text or '' for t in el.iter(f'{{{W}}}t'))
            if kaz_idx is None and txt.strip() == 'Kazalo':
                kaz_idx = i
            if el.find(f'{{{W}}}pPr/{{{W}}}sectPr') is not None:
                sect_idx = i
                break
    assert kaz_idx is not None and sect_idx is not None
    # odstrani statično kazalo
    for el in children[kaz_idx + 1:sect_idx]:
        body.remove(el)
    # odstrani zeleno barvo naslova Kazalo (če je)
    kaz = children[kaz_idx]
    for c in kaz.iter(f'{{{W}}}color'):
        c.set(f'{{{W}}}val', '404040')
    # naslov Kazalo ne sme biti v kazalu: slog Heading1 zamenjamo z enakim neposrednim oblikovanjem
    kppr = kaz.find(f'{{{W}}}pPr')
    ps = kppr.find(f'{{{W}}}pStyle')
    if ps is not None:
        kppr.remove(ps)
    kppr.insert(0, parse_xml(f'<w:keepNext {NS}/>'))
    for e in kppr.findall(f'{{{W}}}ind'):
        kppr.remove(e)
    sp = kppr.find(f'{{{W}}}spacing')
    (sp if sp is not None else kppr[-1]).addnext(parse_xml(f'<w:ind {NS} w:left="0" w:firstLine="0"/>'))
    for r in kaz.iter(f'{{{W}}}r'):
        rpr = r.find(f'{{{W}}}rPr')
        if rpr is None:
            rpr = parse_xml(f'<w:rPr {NS}/>'); r.insert(0, rpr)
        for tag in ('rFonts', 'b', 'color', 'sz'):
            for e in rpr.findall(f'{{{W}}}{tag}'):
                rpr.remove(e)
        rpr.insert(0, parse_xml(f'<w:sz {NS} w:val="56"/>'))
        rpr.insert(0, parse_xml(f'<w:color {NS} w:val="404040"/>'))
        rpr.insert(0, parse_xml(f'<w:b {NS}/>'))
        rpr.insert(0, parse_xml(f'<w:rFonts {NS} w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'))
    # vstavi polje TOC
    tg = Guide(); tg.toc()
    toc_el = parse_xml(tg.items[0])
    kaz.addnext(toc_el)
    # 2. odstrani vse za mejo razdelka (razen končnega sectPr)
    children = list(body.iterchildren())
    sect_p = [el for el in children if wtag(el) == 'p' and el.find(f'{{{W}}}pPr/{{{W}}}sectPr') is not None][0]
    idx = children.index(sect_p)
    final_sect = children[-1]
    assert wtag(final_sect) == 'sectPr'
    for el in children[idx + 1:-1]:
        body.remove(el)
    # 3. dodaj vsebino
    for xml in guide.items:
        final_sect.addprevious(parse_xml(xml))
    # 4. naslovnica
    prev = ''
    for par in body.iter(f'{{{W}}}p'):
        ts = list(par.iter(f'{{{W}}}t'))
        txt = ''.join(t.text or '' for t in ts).strip()
        if not txt:
            continue
        new = cover.get((prev, txt), cover.get((None, txt)))
        if new is not None:
            ts[0].text = new
            for t in ts[1:]:
                t.text = ''
        prev = txt
    # 5. stili
    styles = d.styles.element
    existing = {s.get(f'{{{W}}}styleId') for s in styles.iter(f'{{{W}}}style')}
    for sx in EXTRA_STYLES.split('|'):
        el = parse_xml(sx.strip())
        if el.get(f'{{{W}}}styleId') not in existing:
            styles.append(el)
    d.core_properties.title = 'AL vodnik po korakih – Sistem za izposojo koles'
    d.save(out_path)
