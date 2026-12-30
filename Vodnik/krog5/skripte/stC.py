# -*- coding: utf-8 -*-
"""Krog 5: ročni popravki besedila (gumbi, »kje smo«, datumi, ceniki, 6.5.4 …).
python -X utf8 stC.py k5q.docx k5c.docx stC_log.txt"""
import sys, re, copy
import docx
from docx.oxml import parse_xml
from docbuilder import Guide, runs, _t, NS
from md import md

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SRC, OUT, LOG = sys.argv[1], sys.argv[2], sys.argv[3]
doc = docx.Document(SRC)
E = [p._p for p in doc.paragraphs]
TBL = [t._tbl for t in doc.tables]
log = []


class _P:
    def __init__(self, el):
        self._p = el


def mdel(el):
    return md(_P(el))


def txt(el):
    return ''.join((x.text or '') if x.tag == W + 't' else '\t' for r in el.iter(W + 'r') for x in r if x.tag in (W + 't', W + 'tab'))


def clear_runs(el):
    for ch in list(el):
        if ch.tag != W + 'pPr':
            el.remove(ch)


def fill(el, text):
    if text.startswith('**[SLIKA') and text.rstrip().endswith(']**'):
        clear_runs(el)
        el.append(parse_xml(f'<w:r {NS}><w:rPr><w:b/><w:color w:val="C00000"/></w:rPr>{_t(text.strip()[2:-2])}</w:r>'))
        return
    return _fill(el, text)


def _fill(el, text):
    """text v obliki md; 'N.\\t…' -> številka + tabulator."""
    clear_runs(el)
    m = re.match(r'^(\d+\.)\t(.*)$', text, re.S)
    if m:
        x = f'<w:p {NS}><w:r><w:rPr><w:color w:val="000000"/></w:rPr>{_t(m.group(1))}</w:r><w:r><w:tab/></w:r>{runs(m.group(2))}</w:p>'
    else:
        x = f'<w:p {NS}>{runs(text)}</w:p>'
    for r in parse_xml(x):
        el.append(r)


def R(i, start, new):
    el = E[i]
    old = txt(el)
    assert old.startswith(start), (i, old[:90], start)
    fill(el, new)
    log.append(f'R {i}\n  - {old}\n  + {new}')


def A(i, items, tmpl=None):
    """Za odstavek i vstavi nove odstavke (klon odstavka tmpl ali i)."""
    el = E[i]
    t = E[tmpl if tmpl is not None else i]
    for it in items:
        n = copy.deepcopy(t)
        fill(n, it)
        el.addnext(n)
        el = n
        log.append(f'A {i}\n  + {it}')
    return el


def APPEND(i, start, add):
    old = mdel(E[i])
    assert txt(E[i]).startswith(start), (i, txt(E[i])[:90], start)
    R(i, start, old + add)


def SUB(i, pairs):
    old = mdel(E[i])
    new = old
    for a, b in pairs:
        assert a in new, (i, a, new[:120])
        new = new.replace(a, b)
    fill(E[i], new)
    log.append(f'S {i}\n  - {old}\n  + {new}')


SHOT = ' (ali naredite posnetek zaslona, npr. s Win+Shift+S)'

# ======================================================== UVOD
APPEND(93, 'Po vsakem koraku shranite',
       ' Projekt lahko kadarkoli preverite tudi s tipko **F5**: VS Code projekt prevede in aplikacijo objavi v Business Central. Napake se prav tako prikažejo v oknu »Problems«.')
APPEND(152, 'Delovni datum',
       ' **Demo licenca** Business Central (npr. v containerju Docker) dovoljuje vnos datumov samo v mesecih **november, december, januar in februar**. Delovni datum in vse datume pri preizkusih zato izberite v teh mesecih. Vodnik uporablja datume od novembra 2026 do februarja 2027.')
SUB(1018, [('D (»Delete«, brisanje)', 'D (Delete, brisanje)')])

# ======================================================== FAZA 1
R(1030, '3.', '3.\tNa enak način odprite stran »Bicycle List«.')
R(1046, '1.', '1.\tV iskalniku (Alt+Q) odprite stran »Rental Type List« in izberite gumb **»New«**. Odpre se kartica »Rental Type Card«.')
R(1047, '2.', '2.\tNa kartici »Rental Type Card« vnesite »Code« in »Description«, v skupini »Rental Info« pa »Daily Rate« in »Max Rental Days«.')
R(1049, '4.', '4.\tKartico zaprite (puščica nazaj ali Esc). Zapis se shrani samodejno, vrnete se na seznam »Rental Type List«.')
R(1050, '5.', '5.\tNa seznamu »Rental Type List« ponovite postopek (gumb »New«) za ostali vrsti koles.')
R(1061, '1.', '1.\tV iskalniku (Alt+Q) odprite stran »Bicycle List« in izberite gumb **»New«**. Odpre se kartica »Bicycle Card«.')
R(1062, '2.', '2.\tNa kartici »Bicycle Card« vnesite »No.«')
R(1065, '5.', '5.\tKartico zaprite in na seznamu »Bicycle List« ponovite postopek (gumb »New«) za ostala kolesa.')
R(1085, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental Type List«, izberite gumb »New« in na kartici »Rental Type Card« vnesite »Code« `TEST`.')
R(1094, '1.', '1.\tNa seznamu »Rental Type List« odprite kartico vrste »TEST«. »Requires Deposit« ni označen, polje »Deposit Amount« je zaklenjeno (ni ga mogoče urejati).')
R(1105, '1.', '1.\tV iskalniku (Alt+Q) odprite »Bicycle List«, izberite gumb »New« in na kartici »Bicycle Card« v polje »No.« vnesite **`BIKE-TEST`**.')
R(1114, '1.', '1.\tNa seznamu »Bicycle List« odprite kartico kolesa »BIKE-TEST«.')
R(1122, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental Type List«, izberite vrstico »CITY« in gumb »Delete« (če ga ne vidite, ga poiščite v meniju z več možnostmi) ter potrdite brisanje.')
R(1124, '3.', '3.\tNa seznamu »Bicycle List« kolo »BIKE-TEST« izbrišite (gumb »Delete«), saj ga v nadaljevanju ne potrebujete.')

# tabela/stran z istim ali podobnim imenom (#803)
def WARN(i, start, tbl, pages):
    APPEND(i, start, f' Kodo vpišete v tabelo (datoteka `{tbl}`), ne v {pages}.')
WARN(826, 'Kaj naredite', 'RentalType.Table.al', 'strani `RentalTypeList.Page.al` in `RentalTypeCard.Page.al`')
WARN(980, 'Kaj naredite', 'Bicycle.Table.al', 'strani `BicycleList.Page.al` in `BicycleCard.Page.al`')
WARN(2228, 'Kaj naredite', 'RentalHeader.Table.al', 'strani `RentalList.Page.al` in `RentalCard.Page.al`')
WARN(4146, 'Kaj naredite', 'RentalPriceList.Table.al', 'istoimensko stran `RentalPriceList.Page.al`')
APPEND(5330, 'Kaj naredite', ' Pazite, da polje vpišete v tabelo (`RentalSetup.Table.al`), skupino pa v istoimensko stran (`RentalSetup.Page.al`).')

# ======================================================== FAZA 2
R(2651, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental List« in izberite gumb **»New«**. Odpre se kartica »Rental Card« z delovnim datumom v »Rental Date«.')
SUB(2652, [('2.\tV »Customer No.«', '2.\tNa kartici »Rental Card« v »Customer No.«')])
R(2659, '1.', '1.\tV iskalniku (Alt+Q) odprite **»No. Series«** in izberite gumb **»New«**.')
R(2661, '3.', '3.\tNa vrstici »RENT« izberite gumb **»Lines«**. Odpre se stran »No. Series Lines«. V novo vrstico vnesite »Starting No.« `RENT00001`. »Starting Date« pustite prazen. Stran zaprite.')
R(2667, '1.', '1.\tV iskalniku (Alt+Q) odprite **»Rental Setup«**.')
R(2668, '2.', '2.\tNa strani »Rental Setup« v polju »Rental Nos.« izberite serijo `RENT`. Stran zaprite.')
SUB(2671, [('Akcij »New« in »Delete« na strani ni.', 'Gumbov »New« in »Delete« na strani ni.')])
R(2674, '1.', '1.\tV iskalniku (Alt+Q) odprite **»Rental List«** in izberite gumb **»New«**. Odpre se kartica »Rental Card«.')
SUB(2675, [('2.\tV »Customer No.«', '2.\tNa kartici »Rental Card« v »Customer No.«')])
R(2681, '1.', '1.\tNa seznamu »Rental List« izberite gumb **»New«** in na kartici »Rental Card« v polje »No.« vpišite `TEST-001`. Ker ima serija »RENT« označen »Manual Nos.«, Business Central številko sprejme. Kartico zaprite in izposojo »TEST-001« na seznamu »Rental List« izbrišite (gumb »Delete«).')
SUB(2682, [('2.\tNa »Rental List« izberite **»New«** in kliknite', '2.\tNa seznamu »Rental List« izberite gumb **»New«** in na kartici »Rental Card« kliknite')])
APPEND(2692, 'V nadaljevanju je', ' Demo licenca dovoljuje samo datume v novembru, decembru, januarju in februarju (glejte »Priprava: Osnove dela v Business Central«), zato izberite D tako, da so tudi D+5 in ostali datumi preizkusa še v teh mesecih (npr. ne konec februarja).')
R(2695, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental List« in s klikom na številko odprite izposojo »RENT00001« iz Koraka 2.4.4. Odpre se kartica »Rental Card«.')
R(2696, '2.', '2.\tNa kartici »Rental Card« v »Expected Return Date« vnesite D+3.')
R(2704, '1.', '1.\tNa kartici »Rental Card« izberite gumb **»Process«** → **»Start Rental«** (vrstica z gumbi nad kartico).')
R(2705, '2.', '2.\tV iskalniku (Alt+Q) odprite »Bicycle List« in preverite status koles »BIKE-001« in »BIKE-003«.')
R(2714, '2.', '2.\tV iskalniku (Alt+Q) odprite »Rental List«, odprite izposojo »RENT00001« in na kartici izberite gumb **»Process«** → **»Process Return«**.')
R(2725, '1.', '1.\tNa seznamu »Rental List« ustvarite novo izposojo (gumb »New«) za isto stranko brez vrstic in na kartici izberite gumb »Process« → »Start Rental«. Prikaže se napaka »Rental RENT00002 has no rental lines.« (s številko vaše izposoje).')
R(2726, '2.', '2.\tNa isti izposoji odprite meni »Process«: gumb »Process Return« ni omogočen, ker izposoja ni »Active«.')
R(3012, '1.', '1.\tNa seznamu »Rental List« odprite odprto izposojo iz Koraka 2.5.4 in na kartici izberite gumb **»Process«** → **»Cancel Rental«**. Odpre se dialog s številko izposoje.')
R(3013, '2.', '2.\tV dialogu izberite gumb »OK« brez razloga: prikaže se napaka »Enter a reason for the cancellation.« Dialog ostane odprt.')
SUB(3017, [('Akcije »Start Rental«, »Process Return« in »Cancel Rental« niso omogočene.', 'Gumbi »Start Rental«, »Process Return« in »Cancel Rental« (meni »Process«) niso omogočeni.')])
R(3033, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental List« in ustvarite novo izposojo A (gumb »New«). Odpre se kartica »Rental Card«, »Rental Date« je D.')
SUB(3041, [('1.\tNa izposoji A v prvi vrstici', '1.\tNa kartici izposoje A v prvi vrstici')])
R(3051, '1.', '1.\tNa seznamu »Rental List« ustvarite izposojo B (gumb »New«) brez stranke in brez vrstic in na kartici izberite gumb »Process« → »Start Rental«: Business Central javi standardno napako, da mora imeti »Customer No.« vrednost. Izberite stranko (npr. 10000) in ponovno izberite gumb »Process« → »Start Rental«: napaka »Rental … has no rental lines.«')
R(3059, '2.', '2.\tZačnite izposojo A (gumb »Process« → »Start Rental«): status A je »Active«, kolesi »BIKE-002« in »BIKE-004« sta »Rented«, polja in vrstice kartice niso urejljivi, gumb »Start Rental« ni omogočen.')
R(3061, '4.', '4.\tV iskalniku (Alt+Q) odprite »Bicycle List« in poskusite izbrisati kolo »BIKE-002« (gumb »Delete«): napaka »The bicycle BIKE-002 cannot be deleted because it is currently on rental … with status Active.« (izpiše se prva izposoja z »Open« ali »Active«, na kateri je kolo).')
R(3066, '1.', '1.\tDelovni datum nastavite na D-1 (postopek je v Koraku 2.5.3), na seznamu »Rental List« odprite izposojo A in izberite gumb »Process« → »Process Return«: napaka »Actual Return Date cannot be before Rental Date.« »Status« ostane »Active«.')
R(3073, '1.', '1.\tNa seznamu »Rental List« odprite odprto izposojo B in jo prekličite (gumb »Process« → »Cancel Rental«, razlog `Preizkus`): status je »Cancelled«, kolesi »BIKE-002« in »BIKE-005« ostaneta »Available«.')
R(3074, '2.', '2.\tNa seznamu »Rental List« ustvarite izposojo C s stranko in kolesom `BIKE-001` ter jo začnite (gumb »Process« → »Start Rental«; »BIKE-001« je »Rented«). Izberite gumb »Process« → »Cancel Rental« in v dialogu gumb »OK« brez razloga: napaka »Enter a reason for the cancellation.« Vnesite razlog in potrdite: status je »Cancelled«, »BIKE-001« je »Available«.')
R(3075, '3.', '3.\tNa seznamu »Rental List« izberite izposojo B in jo izbrišite (gumb »Delete«): izbriše se skupaj z vrsticami.')
R(3076, '4.', '4.\tNa seznamu »Rental List« poskusite izbrisati vrnjeno izposojo A: napaka »Rental … in status Returned cannot be deleted.«')

# ======================================================== FAZA 3
SUB(3338, [('Datum 1. 9. 2026 se izpiše kot `01.09.2026`', 'Datum 1. 12. 2026 se izpiše kot `01.12.2026`')])
R(3611, '2.', '2.\tPrevedite projekt (Ctrl+Shift+B). Ker datoteki postavitev še ne obstajata, ju prevajalnik ustvari: v Raziskovalcu VS Code se pojavi mapa `src/Layouts` z datotekama `RentalReport.docx` in `RentalReport.rdl`. Mapa je v mapi vašega projekta (v Raziskovalcu datotek Windows `…\\BSBikeRental\\src\\Layouts`).')
R(3625, '1.', '1.\tWordov dokument `RentalReport.docx` je v mapi `src/Layouts` vašega projekta (nastal je ob prevajanju v Koraku 3.3.1). V Raziskovalcu VS Code nanj kliknite z desno tipko miške in izberite **»Reveal in File Explorer«**: odpre se Raziskovalec datotek Windows z označeno datoteko. Datoteko `RentalReport.docx` odprite z dvoklikom. Odpre se v Wordu.')
R(3626, '2.', '2.\tV Wordu vklopite zavihek **»Developer«**: izberite **File** → **»Options«** → **»Customize Ribbon«**, na desni v seznamu »Main Tabs« označite **»Developer«** in potrdite z gumbom »OK«. Zavihek »Developer« se prikaže v traku Worda.')
R(3645, '1.', '1.\tZaženite **Microsoft Report Builder** (na vašem računalniku je že nameščen, najdete ga v meniju Start). Izberite **File** → **»Open«** in odprite datoteko `RentalReport.rdl` iz mape `src/Layouts` svojega projekta. Pot do mape dobite z desnim klikom na datoteko v Raziskovalcu VS Code → »Reveal in File Explorer«.')
R(3646, '2.', '2.\tVklopite podokno lastnosti: na zavihku **View** označite **»Properties«**. Podokno »Properties« se prikaže ob robu okna in v njem nastavljate lastnosti izbranega elementa. Nato z desnim klikom na sivo ozadje zunaj poročila odprite **»Report Properties«** in nastavite velikost strani A4 pokončno (8,27 × 11,69 in).')
R(3652, '8.', '8.\tZneskom (`DailyRate`, `LineAmount`, vsota) nastavite obliko števila z dvema decimalkama: izberite celico in v podoknu »Properties« nastavite lastnost **Format** na `0.00`.')
R(3653, '9.', '9.\tPostavitev shranite (File → »Save«) in zaprite Report Builder.')
R(3663, '1.', '1.\tZaprite Word in Report Builder, če sta še odprta.')
SUB(3672, [('poročilo zaženete z akcijo na »Rental List«', 'poročilo zaženete z gumbom na »Rental List«')])
R(3675, '2.', '2.\tV iskalniku (Alt+Q) odprite »Rental List« in izberite gumb **»Report«** → **»Rental Report«**. Odpre se zahtevna stran z zavihkoma »Customer« in »Rental Header«.')
R(3676, '3.', '3.\tNa zahtevni strani brez filtrov izberite gumb »Preview«. Poročilo se prikaže z Word postavitvijo.')
R(3678, '5.', '5.\tNa strani »Report Layouts« izberite vrstico postavitve RDLC in gumb **»Run Report«**. Na zahtevni strani izberite gumb »Preview«: poročilo se prikaže z RDLC postavitvijo.')
R(3696, '1.', '1.\tV iskalniku (Alt+Q) odprite »Bicycle List« in preverite, da imajo kolesa »BIKE-001« do »BIKE-005« status »Available«. Če je katero izposojeno, v iskalniku odprite »Rental List«, odprite aktivno izposojo, na kateri je, in izberite gumb **»Process«** → **»Process Return«**.')
SUB(3697, [('2.\tNa »Rental List« preverite', '2.\tNa seznamu »Rental List« preverite')])
R(3698, '3.', '3.\tDelovni datum nastavite na 1. 12. 2026 (zobnik → **»My Settings«** → **»Work Date«**). Datume vnašajte v obliki, ki jo uporablja vaš Business Central.')
R(3699, '4.', '4.\tIzposoja 1: na seznamu »Rental List« izberite gumb »New«, na kartici »Rental Card« vnesite »Customer No.« stranke A in »Expected Return Date« 4. 12. 2026, v vrstico pa kolo »BIKE-001« (»Rental Days« 3, »Daily Rate« 15, »Line Amount« 45). Izberite gumb **»Process«** → **»Start Rental«**. »Status« je »Active«. Številko izposoje si zapišite' + SHOT + ', enako pri vseh naslednjih.')
R(3700, '5.', '5.\tIzposoja 2 (enako kot izposoja 1, gumb »New« na seznamu »Rental List«): stranka A, »Expected Return Date« 3. 12. 2026, kolo »BIKE-002« (2 dni, 30). Izberite gumb »Process« → »Start Rental«.')
R(3701, '6.', '6.\tIzposoja 3: stranka B, »Expected Return Date« 3. 12. 2026, kolo »BIKE-003« (2 dni, »Daily Rate« 25, »Line Amount« 50). Izberite gumb »Process« → »Start Rental«.')
R(3702, '7.', '7.\tDelovni datum nastavite na 2. 12. 2026. Izposoja 4: stranka B (»Rental Date« je 2. 12. 2026), »Expected Return Date« 3. 12. 2026, kolo »BIKE-004« (1 dan, 25). Izberite gumb »Process« → »Start Rental«.')
R(3703, '8.', '8.\tDelovni datum nastavite na 4. 12. 2026. Na seznamu »Rental List« odprite izposojo 2 in izberite gumb **»Process«** → **»Process Return«**: »Actual Return Date« je 4. 12. 2026, »Rental Days« 3, »Line Amount« 45, status »Returned«. Enako vrnite izposojo 4: »Rental Days« 2, »Line Amount« 50.')
R(3704, '9.', '9.\tIzposoja 5: stranka C, »Expected Return Date« 6. 12. 2026, kolo »BIKE-005« (2 dni, 60). Izposoje ne začnite, ostane »Open«.')
R(3705, '10.', '10.\tIzposoja 6: stranka C, »Expected Return Date« 5. 12. 2026, kolo »BIKE-002« (1 dan, 15). Izberite gumb **»Process«** → **»Cancel Rental«**, vpišite razlog `Test` in potrdite. »Status« je »Cancelled«.')
SUB(3715, [('datumom 01.09.2026', 'datumom 01.12.2026')])
R(3719, '1.', '1.\tNa seznamu »Rental List« izberite gumb **»Report«** → **»Rental Report«**. Odpre se zahtevna stran poročila.')
SUB(3720, [('Izberite predogled.', 'Izberite gumb »Preview«.')])
SUB(3724, [('04.09.2026', '04.12.2026')])
SUB(3727, [('01.09.2026', '01.12.2026')])
R(3738, '1.', '1.\tV iskalniku (Alt+Q) odprite »Report Layouts«, izberite postavitev RDLC poročila 50100 in gumb **»Run Report«**.')
SUB(3739, [('in izberite predogled.', 'in izberite gumb »Preview«.')])

# ======================================================== FAZA 4
SUB(3769, [('(npr. poletje, zima)', '(npr. jesen, zima)')])
SUB(3976, [('Primer: poletni cenik 1. 6.–31. 8. in nov cenik 1. 8.–30. 9. se prekrivata, ker je 1. 6. ≤ 30. 9. in 31. 8. ≥ 1. 8.',
             'Primer: novembrski cenik 1. 11.–30. 11. in nov cenik 15. 11.–15. 12. se prekrivata, ker je 1. 11. ≤ 15. 12. in 30. 11. ≥ 15. 11.')])
SUB(4185, [('za poletje in zimo', 'za jesen in zimo')])
SUB(4189, [('npr. jeseni.', 'npr. februarja.')])
R(4192, '2.', '2.\tV iskalniku (Alt+Q) poiščite `Rental Price List` in odprite stran. Izberite gumb **»New«**. Odpre se kartica »Rental Price Card«.')
SUB(4193, [('(npr. 01.06.2026)', '(npr. 01.11.2026)')])
R(4194, '4.', '4.\tKartico zaprite. Cenik se shrani, vrnete se na seznam »Rental Price List«.')
R(4195, '5.', '5.\tNa seznamu »Rental Price List« ponovite postopek (gumb »New«) za ostale tri cenike.')
R(4212, 'Kaj naredite', '**Kaj naredite:** v tabeli »Rental Line« obstoječi proceduri `SetDailyRate` dodate parameter `RentalHeader`, nad njo pa vpišete novo proceduro z istim imenom, ki poišče glavo izposoje. Rumene vrstice nove procedure vpišete za proceduro `CalculateLineAmount`, tik nad obstoječo glavo `local procedure SetDailyRate(Bicycle: Record Bicycle)`. Obstoječo glavo (rdeče prečrtana vrstica) nato zamenjate z novo glavo z dodatnim parametrom `RentalHeader`; telo procedure (`var RentalType …`) ostane nespremenjeno. Kodo vpišete v tabelo (datoteka `RentalLine.Table.al`), ne v stran `RentalLineSubpage.Page.al`.')
SUB(4801, [('cenik »CITY-SUMMER«', 'cenik »CITY-AUTUMN«')])
R(4815, '1.', '1.\tNajprej poiščite knjižni skupini: v iskalniku (Alt+Q) odprite `Items`, na seznamu »Items« nastavite filter »Type« = »Service« in odprite katerikoli obstoječi storitveni artikel. Na kartici artikla (»Item Card«) na zavihku **»Costs & Posting«** si zapišite' + SHOT + ' vrednosti **»Gen. Prod. Posting Group«** in **»VAT Prod. Posting Group«**. Kartico zaprite.')
R(4816, '2.', '2.\tNa seznamu »Items« izberite gumb **»New«**. Če Business Central ponudi izbiro predloge, izberite predlogo za storitve (»Service«). Odpre se kartica »Item Card«.')
SUB(4817, [('3.\tVnesite »No.«', '3.\tNa kartici »Item Card« vnesite »No.«')])

# ---- 4.5.3 prodajna cenika
R(4827, 'Kaj naredite', '**Kaj naredite:** najprej preverite, ali je v Business Central vklopljena nova izkušnja prodajnih cen, in jo po potrebi vklopite. Nato ustvarite dva prodajna cenika za artikel »RENT-CITY«: cenik za vse stranke s količinsko ceno in cenik s popustom za stranko 10000. Korak je obvezen, ker ga potrebujete za preizkus Naloge 4.4 v Nalogi 4.6.')
R(4828, 'Pripravite naslednja cenika', 'Prvi cenik velja za vse stranke: »Description« `Bike rental 2026-2027`, »Assign-to Type« `All Customers`, »Starting Date« 1. 12. 2026, »Ending Date« prazen, »Defines« `Price & Discount`. Vrstici prvega cenika:')
R(4831, 'Obe vrstici prvega cenika', 'Pri iskanju cene Business Central upošteva najnižjo veljavno ceno in najvišji veljavni popust: stranka 10000 dobi 10 % popusta, ostale stranke ne, od 7 dni naprej pa je cena 12 namesto 16.')
R(4833, '1.', '1.\tV iskalniku (Alt+Q) vpišite `Sales Price Lists`. Če je med zadetki stran »Sales Price Lists«, je nova izkušnja prodajnih cen že vklopljena: nadaljujte s 6. točko. Če najdete samo »Sales Prices«, funkcija ni vklopljena: nadaljujte z 2. točko.')
A(4833, [
    '2.\tV iskalniku (Alt+Q) odprite stran »Feature Management«.',
    '3.\tNa seznamu funkcij poiščite vrstico »Feature Update: New sales pricing experience«.',
    '4.\tV stolpcu »Enabled for« te vrstice izberite `All Users`. Odpre se čarovnik »Feature Data Update«. V njem izklopite možnost **»Use default prices«**, sledite korakom čarovnika do konca in posodobitev podatkov zaženite. Ko je posodobitev končana, ima vrstica v stolpcu »Enabled for« vrednost »All Users«.',
    '5.\tOsvežite stran brskalnika in v iskalniku (Alt+Q) znova vpišite `Sales Price Lists`: stran »Sales Price Lists« je zdaj med zadetki.',
])
R(4834, '2.', '6.\tV iskalniku (Alt+Q) odprite »Sales Price Lists« in izberite gumb **»New«**. Odpre se kartica »Sales Price List«. »Code« se izpolni iz številske serije. Vnesite »Description« `Bike rental 2026-2027`.')
R(4835, '3.', '7.\tV glavi nastavite **»Assign-to Type«** = `All Customers`, **»Starting Date«** = 1. 12. 2026 (»Ending Date« pustite prazen) in **»Defines«** = `Price & Discount`.')
SUB(4836, [('4.\tV vrstico', '8.\tV vrstico')])
SUB(4837, [('5.\tV drugo', '9.\tV drugo')])
R(4838, '6.', '10.\tV glavi nastavite **»Status«** = `Active`. Če Business Central zahteva potrditev, jo potrdite. Kartico cenika zaprite, vrnete se na seznam »Sales Price Lists«.')
R(4839, '7.', '11.\tNa seznamu »Sales Price Lists« z gumbom »New« ustvarite drugi cenik: »Description« `Rental discount 10000`, »Assign-to Type« `Customer`, »Assign-to No.« `10000`, »Starting Date« 1. 12. 2026, »Defines« `Discount`. V vrstico vnesite »Product Type« `Item`, »Product No.« `RENT-CITY`, »Unit of Measure Code« `DAY` in »Line Discount %« `10`. Nastavite »Status« = `Active` in cenik zaprite.')
A(4839, ['12.\tNa seznamu »Sales Price Lists« preverite, da imata oba cenika »Status« »Active«. Nato v iskalniku (Alt+Q) odprite »Items« in kartico artikla »RENT-CITY«. Na zavihku »Prices & Sales« preverite, da je **»Sales Unit of Measure«** = `DAY` (če ni, ga nastavite na `DAY`).'])
R(4841, '[SLIKA 4.5-b', '**[SLIKA 4.5-b: Prodajni cenik Bike rental 2026-2027 z dvema vrsticama za RENT-CITY in statusom Active]**')
R(4842, 'Preverjanje', '**Preverjanje:** na strani »Sales Price Lists« sta oba cenika s statusom »Active«, artikel »RENT-CITY« ima »Sales Unit of Measure« = »DAY«.')

# tabeli cenikov
def cell_set(tc, text):
    ps = tc.findall(W + 'p')
    p = ps[0]
    rs = p.findall(W + 'r')
    rpr = copy.deepcopy(rs[0].find(W + 'rPr')) if rs and rs[0].find(W + 'rPr') is not None else None
    for r in p.findall(W + 'r'):
        p.remove(r)
    for q in ps[1:]:
        tc.remove(q)
    if text:
        r = parse_xml(f'<w:r {NS}>{_t(text)}</w:r>')
        if rpr is not None:
            r.insert(0, rpr)
        p.append(r)

t6 = TBL[6]
assert 'Assign-to Type' in txt(t6)
def make_price_table(rows):
    t = copy.deepcopy(t6)
    grid = t.find(W + 'tblGrid')
    cols = grid.findall(W + 'gridCol')
    w0 = int(cols[0].get(W + 'w'))
    grid.remove(cols[0])
    cols[1].set(W + 'w', str(int(cols[1].get(W + 'w')) + w0))
    trs = t.findall(W + 'tr')
    for tr in trs:
        tcs = tr.findall(W + 'tc')
        tcw0 = tcs[0].find(W + 'tcPr/' + W + 'tcW')
        tr.remove(tcs[0])
        tcw1 = tcs[1].find(W + 'tcPr/' + W + 'tcW')
        if tcw0 is not None and tcw1 is not None:
            tcw1.set(W + 'w', str(int(tcw1.get(W + 'w')) + int(tcw0.get(W + 'w'))))
    tot = sum(int(c.get(W + 'w')) for c in grid.findall(W + 'gridCol'))
    pct = [15, 18, 19, 17, 14, 17]
    ws = [tot * x // 100 for x in pct]
    for c, wv in zip(grid.findall(W + 'gridCol'), ws):
        c.set(W + 'w', str(wv))
    for tr in t.findall(W + 'tr'):
        for tc, wv in zip(tr.findall(W + 'tc'), ws):
            tw = tc.find(W + 'tcPr/' + W + 'tcW')
            if tw is not None:
                tw.set(W + 'w', str(wv)); tw.set(W + 'type', 'dxa')
    hdr = ['Product Type', 'Product No.', 'Unit of Measure Code', 'Minimum Quantity', 'Unit Price', 'Line Discount %']
    trs = t.findall(W + 'tr')
    for k, v in enumerate(hdr):
        cell_set(trs[0].findall(W + 'tc')[k], v)
    data = trs[1:]
    for tr in data[len(rows):]:
        t.remove(tr)
    for tr, row in zip(data, rows):
        for k, v in enumerate(row):
            cell_set(tr.findall(W + 'tc')[k], v)
    return t

ta = make_price_table([['Item', 'RENT-CITY', 'DAY', '0', '16', '0'], ['Item', 'RENT-CITY', 'DAY', '7', '12', '0']])
tb = make_price_table([['Item', 'RENT-CITY', 'DAY', '0', '', '10']])
t6.addnext(ta)
p2 = copy.deepcopy(E[4828])
fill(p2, 'Drugi cenik velja samo za stranko 10000: »Description« `Rental discount 10000`, »Assign-to Type« `Customer`, »Assign-to No.« `10000`, »Starting Date« 1. 12. 2026, »Defines« `Discount`. Vrstica drugega cenika:')
sp = p2.find(W + 'pPr/' + W + 'spacing')
if sp is None:
    sp = parse_xml(f'<w:spacing {NS}/>'); p2.find(W + 'pPr').append(sp)
sp.set(W + 'before', '160')
ta.addnext(p2)
p2.addnext(tb)
t6.getparent().remove(t6)
log.append('T6 -> dve tabeli (prvi in drugi cenik)')

# tabela cenikov 4.2.5
t5 = TBL[5]
assert 'CITY-SUMMER' in txt(t5)
rows5 = [['CITY-AUTUMN', 'City bike autumn 2026', 'CITY', '1. 11. 2026', '30. 11. 2026', '18'],
         ['MTB-AUTUMN', 'Mountain bike autumn 2026', 'MTB', '1. 11. 2026', '30. 11. 2026', '30'],
         ['MTB-WINTER', 'Mountain bike winter 2026/27', 'MTB', '1. 12. 2026', '31. 1. 2027', '20'],
         ['ROAD-AUTUMN', 'Road bike autumn 2026', 'ROAD', '1. 11. 2026', '30. 11. 2026', '35']]
for tr, row in zip(t5.findall(W + 'tr')[1:], rows5):
    for k, v in enumerate(row):
        cell_set(tr.findall(W + 'tc')[k], v)
log.append('T5 -> AUTUMN/WINTER')

# tabeli 3.4
def tbl_replace(t, pairs):
    for x in t.iter(W + 't'):
        for a, b in pairs:
            if x.text and a in x.text:
                x.text = x.text.replace(a, b)
tbl_replace(TBL[3], [('01.09.2026', '01.12.2026'), ('02.09.2026', '02.12.2026'), ('04.09.2026', '04.12.2026')])
assert '.09.' not in txt(TBL[3])
tbl_replace(TBL[4], [('1. 9. 2026', '1. 12. 2026')])
assert '. 9. ' not in txt(TBL[4])

R(4848, '2.', '2.\tV iskalniku (Alt+Q) odprite »Rental Type List« in kartico vrste »CITY«. Odpre se kartica »Rental Type Card«.')

# ---- 4.6
R(4868, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental Price List« in izberite gumb **»New«**. Na kartici »Rental Price Card« vnesite »Code« `TEST-1` in kartico zaprite brez drugih podatkov: Business Central javi napako, da mora imeti »Rental Type Code« vrednost. Cenik se ne shrani. Če se kartica po napaki zapre, jo ponovno odprite z gumbom »New« in znova vnesite »Code« `TEST-1`.')
SUB(4869, [('jo odprite z »New« in znova', 'jo odprite z gumbom »New« in znova')])
R(4870, '3.', '3.\tVnesite »Ending Date« 20. 12. 2027 in nato »Starting Date« 21. 12. 2027: prikaže se napaka »Starting Date cannot be after Ending Date.« Vnesite »Starting Date« 10. 12. 2027 in nato »Ending Date« 9. 12. 2027: prikaže se napaka »Ending Date cannot be before Starting Date.«')
R(4872, '5.', '5.\tNastavite »Starting Date« 10. 12. 2027, »Ending Date« 20. 12. 2027, »Daily Rate« `32` in kartico zaprite: cenik »TEST-1« se shrani (z »ROAD-AUTUMN« se ne prekriva).')
R(4873, '6.', '6.\tNa seznamu »Rental Price List« z gumbom »New« ustvarite nov cenik: »Code« `TEST-2`, »Rental Type Code« `ROAD`, »Starting Date« 1. 12. 2027, »Ending Date« 12. 12. 2027, »Daily Rate« `33`. Kartico zaprite: prikaže se napaka »A price list with an overlapping period already exists for ROAD.« Cenik se ne shrani.')
R(4874, '7.', '7.\tNa seznamu »Rental Price List« odprite kartico cenika »TEST-1« in spremenite »Starting Date« na 15. 11. 2026: prikaže se ista napaka (obdobje bi se prekrivalo s cenikom »ROAD-AUTUMN«), »Starting Date« ostane 10. 12. 2027.')
R(4875, '8.', '8.\tNa seznamu »Rental Price List« cenik »TEST-1« izbrišite (gumb »Delete«).')
R(4881, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental List« in z gumbom **»New«** ustvarite izposojo. Na kartici »Rental Card« izberite stranko `10000`. »Rental Date« je 15. 12. 2026, »Expected Return Date« pustite prazen.')
R(4884, '4.', '4.\tNa glavi spremenite »Rental Date« na 15. 11. 2026: cene na vrsticah se spremenijo na `30` (»MTB-AUTUMN«) in `35` (»ROAD-AUTUMN«), »Total Amount« na 65.')
R(4885, '5.', '5.\tSpremenite »Rental Date« na 15. 2. 2027: obe vrstici dobita osnovno ceno vrste kolesa, `25` in `30`.')
R(4888, '[SLIKA 4.6-b', '**[SLIKA 4.6-b: Kartica izposoje z vrsticama MTB in ROAD po spremembi Rental Date na novembrski datum]**')
R(4892, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental Type List« in ustvarite vrsto `TEST` (»Description« `Test`, »Daily Rate« 0). Nato v iskalniku odprite »Bicycle List« in ustvarite kolo `BIKE-TEST` vrste »TEST«.')
R(4893, '2.', '2.\tNa seznamu »Rental List« odprite izposojo iz Koraka 4.6.2 (»Rental Date« 15. 2. 2027) in v novo vrstico izberite »BIKE-TEST«: prikaže se napaka »No valid price list exists for rental type TEST on 15.02.2027 and the rental type has no daily rate.« (datum v obliki vaših nastavitev). Vrstica se ne shrani.')
R(4894, '3.', '3.\tNa seznamu »Bicycle List« kolo »BIKE-TEST« izbrišite.')
R(4895, '4.', '4.\tV iskalniku (Alt+Q) odprite »Rental Price List« in ustvarite cenik `TEST-PL` za vrsto »TEST« (1. 11. 2026–28. 2. 2027, »Daily Rate« 10).')
R(4896, '5.', '5.\tV iskalniku odprite »Rental Type List« in poskusite izbrisati vrsto »TEST« (gumb »Delete«): prikaže se napaka »Rental type TEST cannot be deleted because it is used on price list TEST-PL.«')
R(4897, '6.', '6.\tNa seznamu »Rental Price List« izbrišite cenik »TEST-PL« in nato na seznamu »Rental Type List« še vrsto »TEST«: zdaj se izbriše.')
R(4902, '1.', '1.\tNa seznamu »Rental List« z gumbom »New« ustvarite novo izposojo za stranko `10000` z »Rental Date« 15. 12. 2026 in »Expected Return Date« 18. 12. 2026.')
R(4906, '5.', '5.\tNa glavi spremenite »Rental Date« na 15. 11. 2026: prikaže se napaka »No sales price was found for item RENT-CITY (rental type CITY).«, ker prodajna cenika veljata šele od 1. 12. 2026. »Rental Date« ostane 15. 12. 2026.')
R(4907, '6.', '6.\tNa seznamu »Rental List« ustvarite še eno izposojo (gumb »New«), ne da bi izbrali stranko, in v vrstico izberite kolo vrste »CITY«: Business Central javi napako, da mora imeti »Customer No.« na glavi izposoje vrednost. Izposojo brez vrstic izbrišite (gumb »Delete«).')
# okvir »Če javi, da cene ne najde«
g = Guide()
g.namig(['Napaka »No sales price was found …« pri kolesu vrste »CITY« pomeni, da Business Central za artikel »RENT-CITY« ne najde veljavne prodajne cene. Preverite:',
         '•\tnova izkušnja prodajnih cen je vklopljena (Korak 4.5.3, 1. do 5. točka);',
         '•\toba prodajna cenika imata »Status« »Active« (ne »Draft«);',
         '•\t»Rental Date« izposoje ni pred »Starting Date« cenikov (1. 12. 2026);',
         '•\tvrstice cenikov imajo »Unit of Measure Code« `DAY`, artikel »RENT-CITY« pa »Sales Unit of Measure« `DAY`.'],
        label='Če Business Central javi, da cene ne najde')
box = [parse_xml(x) for x in g.items]
el = E[4911]
for n in box:
    el.addnext(n)
    el = n
log.append('BOX za 4910 (Če javi, da cene ne najde)')
R(4913, '1.', '1.\tNa seznamu »Rental List« z gumbom »New« ustvarite izposojo za stranko `10000` tako, da najprej spremenite »Rental Date« na 5. 12. 2026 in nato vnesete »Expected Return Date« 8. 12. 2026. Dodajte kolo vrste »CITY« (npr. »BIKE-002«) in kolo vrste »MTB« (npr. »BIKE-004«). Obe vrstici imata »Rental Days« 3. »CITY«: »Daily Rate« 16, popust 10 %, »Line Amount« 43,20. »MTB«: »Daily Rate« 20 (cenik »MTB-WINTER«), »Line Amount« 60.')
R(4917, '5.', '5.\tNa seznamu »Rental List« lahko izposojo iz Koraka 4.6.2 izbrišete, saj je še odprta.')

# ======================================================== FAZA 5
R(5216, '1.', '1.\tV iskalniku (Alt+Q) odprite seznam `Customers` in kartico stranke 10000 (»Customer Card«). Pomaknite se do skupine »Rental Information«.')
R(5221, '6.', '6.\tNa seznamu »Customers« odprite kartico stranke 20000. »Max Active Rentals« mora biti 0 (če ni, vpišite `0`).')
R(5227, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental List« in izberite gumb »New«. Odpre se kartica »Rental Card«.')
R(5229, '3.', '3.\tKartico zaprite. Če je Business Central izposojo brez stranke že shranil (vidna je na seznamu »Rental List«), jo na seznamu izbrišite (gumb »Delete«).')
R(5235, '1.', '1.\tV iskalniku (Alt+Q) odprite »Rental List« in s filtrom preverite, ali ima stranka 10000 izposoje v statusu »Active« (npr. iz preizkusov prejšnjih faz). Vsako tako izposojo odprite in na kartici izberite gumb **»Process«** → **»Process Return«**, da je stranka brez aktivnih izposoj.')
R(5236, '2.', '2.\tNa seznamu »Rental List« ustvarite novo izposojo (gumb »New«), na kartici »Rental Card« v »Customer No.« vnesite `10000` in v vrstico dodajte eno kolo s statusom »Available«. To je prva izposoja. Zapomnite si njeno številko' + SHOT + '.')
R(5237, '3.', '3.\tNa seznamu »Rental List« ustvarite še eno izposojo za stranko 10000 z drugim kolesom. To je druga izposoja.')
R(5242, '1.', '1.\tNa seznamu »Rental List« odprite prvo izposojo in izberite gumb **»Process«** → **»Start Rental«**. »Status« izposoje je »Active«.')
R(5243, '2.', '2.\tNa seznamu »Rental List« odprite drugo izposojo in izberite gumb **»Process«** → **»Start Rental«**: prikaže se napaka »Customer 10000 has already reached the maximum number of active rentals (1).« Druga izposoja ostane v statusu »Open«, kolo na njej ostane »Available«.')
R(5244, '3.', '3.\tNa seznamu »Rental List« ustvarite novo izposojo (gumb »New«) in v »Customer No.« vnesite `10000`: prikaže se ista napaka. Kartico zaprite in izposojo brez stranke, če je ostala na seznamu, izbrišite.')
R(5250, '1.', '1.\tNa seznamu »Rental List« odprite prvo izposojo in izberite gumb **»Process«** → **»Process Return«**. »Status« izposoje je »Returned«.')
R(5251, '2.', '2.\tNa seznamu »Rental List« odprite drugo izposojo in izberite gumb **»Process«** → **»Start Rental«**: izposoja se začne brez napake, status je »Active«.')
R(5256, '1.', '1.\tNa kartici druge izposoje (status »Active«) izberite gumb **»Process«** → **»Cancel Rental«**, v dialog vpišite razlog (npr. `Test omejitve`) in potrdite z gumbom »OK«. »Status« izposoje je »Cancelled«, kolo je spet »Available«.')
R(5257, '2.', '2.\tNa seznamu »Rental List« ustvarite tretjo izposojo za stranko 10000 (gumb »New«), dodajte vrstico s kolesom in izberite gumb **»Process«** → **»Start Rental«**: izposoja se začne brez napake. Stranka ima zdaj eno vrnjeno, eno preklicano in eno aktivno izposojo.')

# ======================================================== FAZA 6
R(5295, '2.', '2.\tV iskalniku odprite **»Items«** in izberite gumb **»New«**. Če Business Central ponudi izbiro predloge, izberite predlogo za storitve (»Service«), enako kot v Nalogi 4.5. Odpre se kartica »Item Card«.')
SUB(5296, [('3.\tV polje', '3.\tNa kartici »Item Card« v polje')])
APPEND(5306, 'Kaj naredite', ' V tem koraku samo pogledate nastavitve, ničesar ne dopolnjujete.')
R(5309, '1.', '1.\tV iskalniku (Alt+Q) odprite »Customers« in kartico testne stranke (npr. stranka 10000). Na zavihku **»Invoicing«** si zapišite' + SHOT + ' **»Gen. Bus. Posting Group«** in **»VAT Bus. Posting Group«**.')
R(5836, '1.', '1.\tV iskalniku (Alt+Q) odprite »Customers« in kartico testne stranke (npr. 10000). V skupini »Rental Information« preverite **»Max Active Rentals«**. Nastavite ga na vsaj `3`, da preizkusov ne ustavi omejitev aktivnih izposoj iz FAZE 5.')
R(5837, '2.', '2.\tV iskalniku odprite **»Rental List«** in izberite gumb **»New«**. Odpre se kartica »Rental Card«. Številka izposoje se dodeli iz serije, »Rental Date« je delovni datum.')
SUB(5838, [('3.\tV **»Customer No.«**', '3.\tNa kartici »Rental Card« v **»Customer No.«**')])
R(5848, '1.', '1.\tNa kartici izposoje A si zapišite' + SHOT + ' »Total Amount« ter »Daily Rate«, »Rental Days«, »Line Discount %« in »Line Amount« obeh vrstic.')
SUB(5850, [('**»Show« more**', '**»Show more«**')])
R(5853, '6.', '6.\tProdajno naročilo zaprite: vrnete se na kartico izposoje A.')
SUB(5861, [('2.\tPred knjiženjem', '2.\tNa prodajnem naročilu (»Sales Order«) pred knjiženjem')])
R(5862, '3.', '3.\tNa prodajnem naročilu izberite gumb **»Post«** (F9), v dialogu izberite **»Ship and Invoice«** in potrdite z gumbom »OK«.')
SUB(5863, [('sicer v iskalniku odprite', 'sicer v iskalniku (Alt+Q) odprite')])
R(5864, '5.', '5.\tNa knjiženem računu (»Posted Sales Invoice«) izberite gumb **»Find entries«** (»Navigate«). Odpre se stran »Find entries« s seznamom knjižb, ki jih je ustvarilo knjiženje.')
R(6576, '2.', '2.\tV iskalniku (Alt+Q) odprite »Rental List« in izposojo A (status »Returned«). Na kartici je na podstrani vrstic stolpec **»Line Type«** z vrednostjo »Rental« na obeh vrsticah.')
R(6578, '4.', '4.\tV dialogu v polju »Bicycle No.« odprite izbiro: prikažeta se samo kolesi izposoje A. Izbiro zaprite, dialog pa zaprite z gumbom **»Cancel«**.')
R(6597, '1.', '1.\tV iskalniku (Alt+Q) odprite **»Rental Setup«**: izpolnjena sta »Rental Nos.« in »Default Rental Item No.« (»RENTAL«). V iskalniku odprite še »Customers« in kartico testne stranke: »Max Active Rentals« je vsaj 3 (Korak 6.3.1).')
R(6598, '2.', '2.\tV iskalniku odprite »Rental List« in z gumbom »New« ustvarite izposojo B za testno stranko z dvema kolesoma s statusom »Available«, npr. `BIKE-002` (»CITY«) in `BIKE-004` (»MTB«). Izposoja ima status »Open«: v meniju »Process« gumb **»Create Sales Order«** ni omogočen.')
R(6599, '3.', '3.\tIzberite gumb **»Process«** → **»Start Rental«**. »Status« je »Active«: gumb »Create Sales Order« še vedno ni omogočen.')
R(6600, '4.', '4.\tDelovni datum premaknite za tri dni naprej (»My Settings«, Korak 2.5.3), na seznamu »Rental List« odprite izposojo B in izberite gumb **»Process«** → **»Process Return«**. »Status« je »Returned«, »Rental Days« na obeh vrsticah je 3: gumb »Create Sales Order« je omogočen.')
R(6607, '3.', '3.\tProdajno naročilo zaprite: vrnete se na kartico izposoje B. V skupini **»Invoicing«** je izpolnjen »Sales Order No.«')
R(6608, '4.', '4.\tNa kartici izposoje B kliknite številko naročila v polju »Sales Order No.«: odpre se isto naročilo. Zaprite ga.')
R(6609, '5.', '5.\tNa kartici izposoje B v meniju »Process« preverite gumba: **»Create Sales Order«** in **»Cancel Rental«** nista omogočena.')
R(6611, '[SLIKA 6.5-a', '**[SLIKA 6.5-a: Kartica izposoje B s skupino Invoicing in izpolnjenim Sales Order No.; gumba Create Sales Order in Cancel Rental nista omogočena]**')
R(6615, '1.', '1.\tNa kartici izposoje B kliknite »Sales Order No.«: odpre se prodajno naročilo (»Sales Order«). Na njem izberite gumb **»Delete«** in brisanje potrdite.')
R(6621, '1.', '1.\tNa kartici izposoje B izberite gumb **»Process«** → **»Add Adjustment«**. Odpre se dialog »Add Rental Adjustment«. V polju »Bicycle No.« odprite izbiro: prikažeta se samo kolesi izposoje B (»BIKE-002« in »BIKE-004«).')
R(6627, '7.', '7.\tZ gumbom »Process« → »Add Adjustment« dodajte še eno korekcijo za »BIKE-002« s 3 dnevi: prikaže se napaka »Only 2 additional days can be deducted for bicycle BIKE-002.«')
A(6627, ['8.\tDodajte korekcijo za »BIKE-002« z 2 dnevoma in razlogom `Gear repair`: korekcija se doda.'])
R(6630, '[SLIKA 6.5-c', '**[SLIKA 6.5-c: Vrstice izposoje B z dvema vrsticama tipa Adjustment, negativno dnevno ceno in razlogom v opisu]**')
R(6631, 'Pričakovan rezultat', '**Pričakovan rezultat:** na izposoji sta dve novi vrstici z »Line Type« »Adjustment« za kolo »BIKE-002«: »Description« »Flat tire« z »Rental Days« 1 in »Gear repair« z »Rental Days« 2. Obe imata »Daily Rate« z enako vrednostjo kot vrstica »BIKE-002«, a z negativnim predznakom, enak »Line Discount %« in negativen »Line Amount«. »Total Amount« izposoje se je zmanjšal za znesek treh dni izposoje kolesa »BIKE-002« (po popustu).')
R(6635, '2.', '2.\tNa prodajnem naročilu preverite štiri vrstice: dve za kolesi in dve za korekciji, »Flat tire« s količino 1 in »Gear repair« s količino 2, obe z negativno ceno.')
R(6641, '1.', '1.\tNa kartici izposoje B (naročilo je odprto) izberite gumb **»Process«** → **»Add Adjustment«**, izberite `BIKE-004`, »Adjustment Days« `1`, »Reason« `Brake repair` in gumb **»OK«**.')
R(6642, '2.', '2.\tNa kartici izposoje je nova vrstica korekcije. Kliknite »Sales Order No.«: naročilo ima peto vrstico z opisom »Brake repair« in negativno ceno, »Total Excl. VAT« je enak »Total Amount« izposoje.')
R(6643, '3.', '3.\tNa prodajnem naročilu izberite gumb **»Release«**. »Status« naročila je »Released«. Naročilo zaprite.')
R(6644, '4.', '4.\tNa kartici izposoje B ponovno dodajte korekcijo za »BIKE-004« z 1 dnem (gumb »Process« → »Add Adjustment«): Business Central javi standardno napako, da mora imeti »Status« prodajnega naročila vrednost »Open«. Korekcija se ne doda ne na izposojo ne na naročilo.')
R(6645, '5.', '5.\tNa kartici izposoje B kliknite »Sales Order No.« in na prodajnem naročilu izberite gumb **»Release«** → **»Reopen«**, da je naročilo spet odprto.')
R(6651, '1.', '1.\tNa seznamu »Rental List« odprite izposojo A iz Naloge 6.3. »Sales Order No.« je še vedno izpolnjen, čeprav je bilo naročilo knjiženo in izbrisano.')
R(6652, '2.', '2.\tIzberite gumb **»Process«** → **»Add Adjustment«**, izberite kolo izposoje A, »Adjustment Days« `1`, »Reason« `Late damage report` in gumb **»OK«**.')
R(6657, '1.', '1.\tV iskalniku (Alt+Q) odprite **»Rental List«** in izberite gumb **»Report«** → **»Rental Report«**. Na zahtevni strani v filtru izposoj vnesite številko izposoje B in izberite gumb **»Preview«**.')
R(6658, '2.', '2.\tV poročilu so pri izposoji B vse vrstice, tudi tri korekcije z negativnimi zneski. Seštevek je enak »Total Amount« izposoje B.')
R(6659, '3.', '3.\tV iskalniku (Alt+Q) odprite analizo iz Naloge 3.1 (**»Active Rentals Analysis«**).')
R(6661, '[SLIKA 6.5-d', '**[SLIKA 6.5-d: Poročilo Rental Report s tremi vrsticami korekcij pri izposoji B]**')

# ======================================================== FAZA 7
SUB(7115, [('preverite, da je v vrstici z akcijami (skupina »Process«) akcija »Import Bicycles«. Akcije še ne zaženite,',
             'preverite, da je v vrstici z gumbi v meniju »Process« gumb »Import Bicycles«. Uvoza še ne zaženite,')])
R(7116, '[SLIKA 7.2-a', '**[SLIKA 7.2-a: Seznam Bicycle List z gumbom Import Bicycles v meniju Process]**')
SUB(7257, [('si zapišite »No.«, »Status« in »Total Amount«.', 'si zapišite' + SHOT + ' »No.«, »Status« in »Total Amount«.')])
SUB(7260, [('`2026-03-01`', '`2026-12-01`')])
R(7276, '1.', '1.\tV iskalniku (Alt+Q) odprite »Bicycle List« in izberite gumb **»Process«** → **»Import Bicycles«**.')
R(7280, '5.', '5.\tNa seznamu »Bicycle List« uvoz (gumb »Process« → »Import Bicycles«) zaženite še enkrat z isto datoteko.')
R(7282, '[SLIKA 7.4-a', '**[SLIKA 7.4-a: Okno za nalaganje datoteke ob zagonu uvoza Import Bicycles]**')
SUB(7290, [('odprite stran **»Users«** in izberite **»New«**.', 'odprite stran **»Users«** in izberite gumb **»New«**.')])
R(7303, '3.', '3.\tV iskalniku odprite »Customers« in kartico stranke 10000 ter preverite, da je vidna skupina »Rental Information«.')
R(7306, '6.', '6.\tV iskalniku odprite »Bicycle List« in zaženite uvoz (gumb **»Process«** → **»Import Bicycles«**) z datoteko `BicycleImportTest.xml`.')
SUB(7314, [('npr. 1. 6. 2026.', 'npr. 1. 2. 2027.')])
R(7315, '2.', '2.\tV iskalniku odprite »Customers« in na kartici stranke 10000 preverite »Max Active Rentals« (skupina »Rental Information«): biti mora večji od števila njenih aktivnih izposoj, sicer ga povečajte (FAZA 5).')
SUB(7316, [('3.\tVnos: na »Rental List« izberite **»New«**. Vnesite', '3.\tVnos: v iskalniku odprite »Rental List« in izberite gumb **»New«**. Na kartici »Rental Card« vnesite')])
SUB(7318, [('(npr. 4. 6. 2026), odprite izposojo', '(npr. 4. 2. 2027), na seznamu »Rental List« odprite izposojo')])
R(7321, '8.', '8.\tPoročilo: na seznamu »Rental List« izberite gumb **»Report«** → **»Rental Report«**, filtrirajte stranko 10000 in izberite gumb »Preview«. Izposoja je v poročilu pri stranki 10000.')
R(7323, '10.', '10.\tPreklic: na seznamu »Rental List« ustvarite še eno izposojo (gumb »New«) za stranko 10000 s kolesom »TEST-BIKE-04« in izberite gumb **»Process«** → **»Cancel Rental«**. Vnesite razlog preklica in potrdite. »Status« izposoje je »Cancelled«.')
R(7334, '3.', '3.\tV iskalniku (Alt+Q) odprite **»Sales Orders«** in izberite gumb **»New«**. Na prodajnem naročilu (»Sales Order«) vnesite »Customer No.« `10000`, v vrstico pa »Type« »Item«, »No.« `RENTAL` (storitveni artikel iz FAZE 6), »Quantity« 1 in »Unit Price«, npr. 10.')
R(7335, '4.', '4.\tNa prodajnem naročilu izberite gumb **»Post«** (Knjiži) in možnost **»Ship and Invoice«**.')
R(7336, '5.', '5.\tNa seznamu »Sales Orders« ustvarite še eno prodajno naročilo na enak način in ga izbrišite (gumb **»Delete«**, potrdite).')

# ======================================================== splošni prehod: akcija -> gumb
PROC = 'Start Rental|Process Return|Create Sales Order|Add Adjustment|Cancel Rental|Import Bicycles'
STD = 'New|Delete|Lines|Run Report|Preview|Release|Reopen|OK|Cancel|Units of Measure|Post'
B = r'(\*\*)?'
RULES = [
    (rf'([Ii]zberite) (?:akcijo )?{B}»({PROC})«{B}', lambda m: f'{m[1]} gumb {m[2] or ""}»Process«{m[4] or ""} → {m[2] or ""}»{m[3]}«{m[4] or ""}'),
    (rf'([Ii]zberite) (?:akcijo )?{B}»(Rental Report)«{B}', lambda m: f'{m[1]} gumb {m[2] or ""}»Report«{m[4] or ""} → {m[2] or ""}»{m[3]}«{m[4] or ""}'),
    (rf'([Ii]zberite) (?:akcijo )?{B}»({STD})«{B}', lambda m: f'{m[1]} gumb {m[2] or ""}»{m[3]}«{m[4] or ""}'),
    (r'z akcijo (\*\*)?»', lambda m: f'z gumbom {m[1] or ""}»'),
    (rf'akciji {B}»([^«]+)«{B} in {B}»([^«]+)«{B} (sta spet|nista) omogočeni',
     lambda m: f'gumba {m[1] or ""}»{m[2]}«{m[3] or ""} in {m[4] or ""}»{m[5]}«{m[6] or ""} {m[7]} omogočena'),
    (r'([Aa])kcij[ao] (\*\*)?»', lambda m: f'{"G" if m[1] == "A" else "g"}umb {m[2] or ""}»'),
    (rf'([Gg]umb {B}»[^«]+«{B}(?: → {B}»[^«]+«{B})?(?: (?:še vedno|spet))? (?:ni|je)(?: več)?) omogočena', lambda m: f'{m[1]} omogočen'),
]
SKIP_STYLES = ('Koda', 'Heading', 'toc', 'Title', 'Caption')
changed = 0
for p in doc.paragraphs:
    if p.style.name.startswith(SKIP_STYLES):
        continue
    s = md(p)
    if not re.match(r'^(\d+\.\t|\*\*(Pričakovan rezultat|Preverjanje)|\*\*\[SLIKA)', s):
        continue
    if 'HTTP' in s:
        continue
    n = s
    for pat, rep in RULES:
        n = re.sub(pat, rep, n)
    if n != s:
        fill(p._p, n)
        changed += 1
        log.append(f'G\n  - {s}\n  + {n}')
log.append(f'splošnih sprememb: {changed}')

doc.save(OUT)
open(LOG, 'w', encoding='utf-8').write('\n'.join(log))
print('ok', len(log), 'splošnih', changed)
