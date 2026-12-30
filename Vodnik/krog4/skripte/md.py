import re
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def md(p):
    out=[]
    for r in p._p.iter(W+'r'):
        t=''.join((x.text or '') if x.tag==W+'t' else ('\t' if x.tag==W+'tab' else '') for x in r)
        if not t: continue
        rpr=r.find(W+'rPr')
        b = rpr is not None and rpr.find(W+'b') is not None
        f = rpr is not None and rpr.find(W+'rFonts') is not None and 'Consolas' in (rpr.find(W+'rFonts').get(W+'ascii') or '')
        if f: t='`'+t+'`'
        if b: t='**'+t+'**'
        out.append(t)
    s=''.join(out)
    return s.replace('****','').replace('``','')
