import sys, zipfile, shutil, re
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
AFTER=['u','effect','bdr','shd','fitText','vertAlign','rtl','cs','em','lang','eastAsianLayout','specVanish','oMath','rPrChange']
src,out=sys.argv[1],sys.argv[2]
zin=zipfile.ZipFile(src)
xml=etree.fromstring(zin.read('word/document.xml'))
n=0
for ins in xml.iter(W+'ins'):
    for r in ins.iter(W+'r'):
        rpr=r.find(W+'rPr')
        if rpr is None:
            rpr=etree.SubElement(r,W+'rPr'); r.remove(rpr); r.insert(0,rpr)
        h=rpr.find(W+'highlight')
        if h is not None: rpr.remove(h)
        h=etree.Element(W+'highlight'); h.set(W+'val','green')
        pos=None
        for k,ch in enumerate(rpr):
            if etree.QName(ch).localname in AFTER: pos=k; break
        if pos is None: rpr.append(h)
        else: rpr.insert(pos,h)
        n+=1
zout=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    data=zin.read(it.filename)
    if it.filename=='word/document.xml':
        data=etree.tostring(xml,xml_declaration=True,encoding='UTF-8',standalone=True)
    zout.writestr(it,data)
zout.close(); print('obarvanih tekov',n)
