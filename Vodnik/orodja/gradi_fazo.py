# -*- coding: utf-8 -*-
"""Delovna gradnja ene faze (za pisanje in preverjanje poglavja): DOCX vsebuje samo FAZO N.
Uporaba:  python -X utf8 gradi_fazo.py N <izhod.docx>
Nato:     python -X utf8 prehod.py <izhod.docx> <prazna mapa> --start ../koda_po_fazah/faza<N-1>
          python -X utf8 primerjava_faza.py <prazna mapa>_faza<N> N"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docbuilder import Guide
from build import zapisi

n = int(sys.argv[1])
g = Guide()
importlib.import_module(f'faza{n}').faza(g)
zapisi(sys.argv[2], g)
