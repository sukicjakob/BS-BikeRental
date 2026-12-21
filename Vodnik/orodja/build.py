# -*- coding: utf-8 -*-
"""Ustvari AL_VODNIK.docx iz content.py.  Uporaba: build.py <izhod.docx>"""
import sys, json, os, io, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from docbuilder import build_docx
from content import build

REF = r'C:\Users\jakob.sukic\OneDrive - Business Solutions d.o.o\Desktop\bikrental\BS-BikeRental'
V5 = 'AL_PROGRAMIRANJE_NALOGA_dopolnjena_v5.docx'

# Naslovnica: besedila iz predloge v5 -> besedila, ki jih je Jakob vpisal v Wordu (18. 12. 2026)
COVER = {
    (None, 'NALOGA: Sistem za izposojo koles'): 'VODNIK: Sistem za izposojo koles',
    (None, 'Ime dokumenta'): 'AL VODNIK',
    (None, 'Javno / Interno / Zaupno'): 'Interno',
    ('Izdelal:', 'Ime in Priimek'): 'Jakob Sukič',   # samo polje Izdelal, ostala ostanejo
}


def template():
    """Predloga v5. Če je datoteka zaklenjena (OneDrive/Word), se vzame zadnja različica iz gita."""
    try:
        return io.BytesIO(open(os.path.join(REF, V5), 'rb').read())
    except OSError:
        return io.BytesIO(subprocess.run(['git', '-C', REF, 'show', 'HEAD:' + V5], capture_output=True, check=True).stdout)


def zapisi(out, g):
    build_docx(template(), out, g, COVER)
    meta = {'steps': g.steps, 'slike': g.slike, 'code_blocks': [(b[0], b[1]) for b in g.code_blocks],
            'long_blocks': g.long_blocks}
    json.dump(meta, open(out + '.meta.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('korakov:', len(g.steps), 'slik:', len(g.slike), 'blokov kode:', len(g.code_blocks), 'blokov, daljših od strani:', len(g.long_blocks))


if __name__ == '__main__':
    zapisi(sys.argv[1], build())
