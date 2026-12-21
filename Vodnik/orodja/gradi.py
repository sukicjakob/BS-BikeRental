# -*- coding: utf-8 -*-
"""Celotna gradnja vodnika:  gradi.py <izhod.docx> <izhod.pdf>
build.py ustvari DOCX, topdf.ps1 v Wordu posodobi kazalo in izvozi PDF."""
import sys, os, subprocess
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__))
out_docx, out_pdf = [os.path.abspath(a) for a in sys.argv[1:3]]


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True, encoding='utf8')
    if r.returncode:
        raise SystemExit(r.stdout + r.stderr)
    return r.stdout


print(run(sys.executable, '-X', 'utf8', os.path.join(HERE, 'build.py'), out_docx).strip())
run('powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HERE, 'topdf.ps1'), '-Docx', out_docx, '-Pdf', out_pdf)
print('PDF:', out_pdf, 'strani:', fitz.open(out_pdf).page_count)
