# Razbije predolg blok 6.4.14 pred action(CancelRental). python -X utf8 stE.py in.docx out.docx
import sys, copy, docx
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
d=docx.Document(sys.argv[1]); P=d.paragraphs
s=[i for i,p in enumerate(P) if p.text.startswith('Korak 6.4.14')][0]
h=[j for j in range(s,s+10) if P[j].style.name=='Koda datoteka'][0]
c=[j for j in range(h,h+60) if P[j].text=='            action(CancelRental)'][0]
cont=[i for i,p in enumerate(P) if p.style.name=='Koda datoteka' and 'RentalCard.Page.al' in p.text and 'nadaljevanje' in p.text][0]
op=[j for j in range(cont-1,cont-5,-1) if P[j].style.name=='Koda opomba'][0]
# prva glava
t=[x for x in P[h]._p.iter(W+'t')][-1]
assert t.text.strip()=='(dopolnitev – vpišite rumene vrstice)', t.text
t.text='   (dopolnitev – vpišite rumene vrstice, 1. del od 2)'
prev=P[c-1]._p
n1=copy.deepcopy(P[op]._p); n2=copy.deepcopy(P[cont]._p)
prev.addnext(n1); n1.addnext(n2)
print('razbito pred odstavkom', c)
d.save(sys.argv[2])
