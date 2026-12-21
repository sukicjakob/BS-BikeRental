# -*- coding: utf-8 -*-
"""Vsebina vodnika: UVOD in FAZA 1."""
from docbuilder import Guide
from faza1_code import *

TW = 8318  # širina besedila v twipih (A4, robovi 1800/1786)


def build():
    g = Guide()

    # ------------------------------------------------------------------ UVOD
    g.p('Predviden čas: cca 40 ur (brez nalog, označenih z DODATNO)', after=40)
    g.p('Okolje: Microsoft Dynamics 365 Business Central (Cronus baza) – različica 28 (AL runtime 17.0)')
    g.h1('UVOD', page_break=False)
    g.p('Gradili boste informacijski sistem za izposojo koles, ki bo omogočal vodenje koles, izposoj, cenikov, vzdrževanja ter integracijo z zunanjimi sistemi. Sistem bo zasnovan modularno, tako da posamezne funkcionalnosti nadgrajujejo celotno rešitev.')
    g.p('Naloge so strukturirane po fazah, pri čemer vsaka naslednja faza nadgrajuje predhodno in postopoma gradi celovit poslovni proces.')
    g.p('**Opomba:**', keep_next=True, after=0)
    g.p('Sistem je zasnovan splošno z uporabo pojma Rental Type, ki omogoča izposojo različnih vrst izdelkov. V okviru te naloge se boste osredotočili na izposojo koles, vendar je rešitev pripravljena tako, da jo je mogoče enostavno razširiti tudi na druge vrste izposoje (npr. čelade, dodatna oprema).')
    g.p('Vsa besedila sporočil in napak naj bodo zapisana v Label-ih, da bo rešitev v prihodnosti mogoče prevesti v druge jezike (npr. v slovenski jezik s prevajalsko datoteko XLIFF).')
    g.p('Za objekte rešitve pripravite tudi permission set, s katerim se uporabnikom dodelijo pravice za delo z izposojo koles. Permission set naj bo dodeljiv (Assignable) in naj pokriva vse objekte rešitve, ki jih dodajate v posameznih fazah. Kako permission set dodelite uporabniku in preizkusite, je opisano v Nalogi 7.4.')
    g.p('**Namig:** v permission setu za tabele dodelite vse pravice nad podatki (RIMD), za strani, poročilo, codeunite, XMLport in query pa pravico izvajanja (X).')
    g.p('Objekte razširitve številčite v obsegu ID-jev 50100–50149, ki ga določite v datoteki app.json. V app.json vklopite tudi funkcijo TranslationFile, da se ob prevajanju samodejno ustvari prevajalska datoteka (.g.xlf) z vsemi besedili za prevod.')
    g.p('Vsa polja, ki so prikazana na straneh, naj imajo opis (ToolTip). Strani, poročilo in query, ki jih uporabnik odpira neposredno, naj bodo dosegljivi preko iskalnika (UsageCategory in ApplicationArea), pomembne akcije na straneh pa naj bodo promovirane (prikazane v vrstici z akcijami).')
    g.p('**Namig:** ToolTip zapišite kar na polju v tabeli, da se uporabi na vseh straneh, ki polje prikazujejo. Akcije promovirate v razdelku area(Promoted) z actionref.')

    # --- Kako brati vodnik
    g.h2('Kako brati vodnik')
    g.p('Ta vodnik temelji na izvirni nalogi »AL Programiranje – Sistem za izposojo koles«. Vsaka naloga je v njem razdeljena na natančne korake z vso kodo, ki jo vpišete. Faze, naloge in njihove številke so enake kot v nalogi. Vsaka naloga se začne s sivim okvirjem **Zahteve iz naloge**, v katerem je besedilo naloge, nato pa sledijo koraki, ki te zahteve izvedejo. Če sledite vsem korakom vseh faz, boste na koncu imeli enako rešitev, kot je referenčna rešitev BSBikeRental: enake mape, datoteke, objekte, ID-je in imena.')
    g.p('Koraki so označeni s tremi številkami, npr. **Korak 1.1.2**: faza 1, naloga 1, drugi korak naloge. Vsak korak ima enako zgradbo:', keep_next=True)
    g.bullets([
        '**Kaj naredite** – kratek opis dela v tem koraku.',
        '**Zakaj** – kateri zahtevi iz naloge korak ustreza oziroma zakaj je potreben.',
        '**Datoteka** – temna vrstica nad kodo pove pot datoteke od korena projekta (npr. `src/Tables/BikeRental/RentalType.Table.al`) in ali datoteko ustvarite na novo ali spremenite.',
        '**Koda** – nad kodo je temna glava s potjo datoteke in oznako. Pri oznaki »nova datoteka« je prikazana celotna vsebina datoteke. Pri vsaki kasnejši dopolnitvi so prikazane samo nove vrstice in nekaj nespremenjenih vrstic okoli njih (glejte spodaj).',
        '**Razlaga** – novi pojmi AL, ki se v kodi pojavijo prvič. Pojmov, ki so bili že razloženi, vodnik ne ponavlja.',
        '**Preverjanje** – kako preverite, da je korak uspel (prevajanje, objava, preizkus v Business Central).',
    ])
    g.p('**Zapis dopolnitve.** Ko obstoječo datoteko dopolnite, vodnik ne ponovi celotne datoteke, ampak pokaže samo spremembo:', keep_next=True)
    g.bullets([
        '**rumene vrstice** so nove: te vpišete;',
        '**sive vrstice** so že v datoteki: so sidro, ki pove, kam nove vrstice spadajo. Sidro je izbrano tako, da se v datoteki pojavi samo enkrat;',
        '**»…«** označuje izpuščene, nespremenjene dele datoteke;',
        '**rdeče prečrtane vrstice** (pojavijo se v kasnejših fazah) zamenjate z rumenimi vrsticami, ki sledijo.',
    ])
    g.p('Postopek: v datoteki poiščite sive vrstice (Ctrl+F), med njimi oziroma za njimi vpišite rumene vrstice natanko tako, kot so prikazane, in datoteko shranite. Sivih vrstic in »…« ne vpisujete znova. Celotna vsebina vseh datotek ob koncu posamezne faze je v mapi `Vodnik/koda_po_fazah/fazaN` (npr. `faza1`). Če niste prepričani, ali ste dopolnitev vpisali pravilno, svojo datoteko primerjajte z njo.')
    g.p('Blok kode je vedno na eni strani. Če je daljši od strani, je razdeljen na dele: glava bloka pove »1. del od 2«, na dnu dela piše »Blok se nadaljuje na naslednji strani ↓«, naslednji del pa se začne z glavo »nadaljevanje«. Dela vpišete zaporedno v isto datoteko.')
    g.pomembno([
        'Kodo pretipkajte ali jo kopirajte iz različice DOCX. Iz PDF-ja je ne kopirajte: dolge vrstice so v dokumentu prelomljene in PDF ob kopiranju prelom spremeni v novo vrstico. Prelomljeno nadaljevanje vrstice je v bloku zamaknjeno globlje od začetka te vrstice. Tako nadaljevanje vpišite v isto vrstico kot njen začetek: besedilo v enojnih narekovajih (npr. Label), ime v dvojnih narekovajih (npr. "Line Type") in komentar za `//` morajo biti v eni vrstici, sicer se koda ne prevede.',
        'Po vsakem koraku shranite vse datoteke (File → Save All ali Ctrl+K S) in projekt prevedite (Ctrl+Shift+B). V oknu Problems (Ctrl+Shift+M) ne sme biti nobene napake. Če prevajanje javi napako, jo odpravite, preden nadaljujete, saj naslednji korak gradi na tem.',
    ])
    g.p('Oznake v obliki **[SLIKA 1.3-a: …]** označujejo mesta, kjer bo v vodniku zaslonska slika iz Business Central ali Visual Studio Code. Prva številka je številka naloge, črka pa zaporedje slike v nalogi.')
    g.p('Imena objektov, polj, napisov in sporočil so v angleščini, kot v nalogi in v referenčni rešitvi. Razlage so v slovenščini. Prazne vrstice v kodi so zaradi preglednosti prikazane nižje, a so del kode.')

    # --- Struktura projekta
    g.h2('Struktura projekta')
    g.p('Rešitev ima ob koncu vseh faz naslednjo strukturo. Objekti AL so v mapi `src`, razvrščeni po vrsti objekta in nato po področju. V vsaki datoteki je natanko en objekt.', keep_next=True)
    g.tree('''BSBikeRental/                     koren projekta (mapa, ki jo odprete v VS Code)
├─ .alpackages/                   simboli Business Central (AL: Download Symbols)
├─ .vscode/launch.json            povezava na okolje BC (ločena navodila)
├─ Translations/                  BSBikeRental.g.xlf – ustvari jo prevajalnik
├─ src/
│  ├─ APIs/                       API strani (FAZA 7)
│  ├─ Codeunits/                  poslovna logika (FAZE 2, 4, 6)
│  ├─ Enums/BikeRental/           enumi (FAZE 1, 2, 6)
│  ├─ Layouts/                    postavitve poročila Word in RDLC (FAZA 3)
│  ├─ PageExtensions/             razširitev strani Customer Card (FAZA 5)
│  ├─ Pages/
│  │  ├─ Bicycle/                 seznam in kartica koles (FAZA 1)
│  │  └─ BikeRental/              izposoje (FAZA 2)
│  │     ├─ Dialogs/              dialogi za preklic in korekcijo (FAZI 2, 6)
│  │     ├─ RentalAdjustment/     izbira kolesa pri korekciji (FAZA 6)
│  │     ├─ RentalPrice/          ceniki (FAZA 4)
│  │     └─ RentalType/           vrste koles (FAZA 1)
│  ├─ PermissionSets/             permission set (FAZA 1, dopolnjuje se v vsaki fazi)
│  ├─ Queries/                    analiza izposoj (FAZA 3)
│  ├─ Reports/                    poročilo izposoj (FAZA 3)
│  ├─ TableExtensions/            razširitev tabele Customer (FAZA 5)
│  ├─ Tables/BikeRental/          tabele rešitve (FAZE 1, 2, 4)
│  └─ XMLports/                   uvoz koles (FAZA 7)
├─ .gitignore
└─ app.json                       opis aplikacije (manifest)''')
    g.p('Mape ustvarite šele takrat, ko vanje shranite prvo datoteko. V Raziskovalcu Visual Studio Code (Ctrl+Shift+E) lahko pri ukazu **New File** vpišete celotno pot, npr. `src/Tables/BikeRental/RentalType.Table.al`, in VS Code manjkajoče mape ustvari sam.')
    g.p('', after=0)  # prazna vrstica (Jakobova ureditev v Wordu)
    g.p('Pregled vseh objektov rešitve z ID-ji in fazo, v kateri jih ustvarite:', keep_next=True)
    objs = [
        ('Vrsta', 'ID', 'Ime objekta', 'Datoteka (v mapi src)', 'Faza'),
        ('table', '50100', 'Rental Type', 'Tables/BikeRental/RentalType.Table.al', '1'),
        ('table', '50101', 'Bicycle', 'Tables/BikeRental/Bicycle.Table.al', '1'),
        ('table', '50102', 'Rental Header', 'Tables/BikeRental/RentalHeader.Table.al', '2'),
        ('table', '50103', 'Rental Line', 'Tables/BikeRental/RentalLine.Table.al', '2'),
        ('table', '50104', 'Rental Price List', 'Tables/BikeRental/RentalPriceList.Table.al', '4'),
        ('table', '50105', 'Rental Setup', 'Tables/BikeRental/RentalSetup.Table.al', '2'),
        ('tableextension', '50100', 'Customer Rental Ext.', 'TableExtensions/CustomerRentalExt.TableExt.al', '5'),
        ('enum', '50100', 'Bicycle Status', 'Enums/BikeRental/BicycleStatus.Enum.al', '1'),
        ('enum', '50101', 'Rental Status', 'Enums/BikeRental/RentalStatus.Enum.al', '2'),
        ('enum', '50102', 'Rental Line Type', 'Enums/BikeRental/RentalLineType.Enum.al', '6'),
        ('page', '50100', 'Rental Type List', 'Pages/BikeRental/RentalType/RentalTypeList.Page.al', '1'),
        ('page', '50101', 'Rental Type Card', 'Pages/BikeRental/RentalType/RentalTypeCard.Page.al', '1'),
        ('page', '50102', 'Bicycle List', 'Pages/Bicycle/BicycleList.Page.al', '1'),
        ('page', '50103', 'Bicycle Card', 'Pages/Bicycle/BicycleCard.Page.al', '1'),
        ('page', '50104', 'Rental List', 'Pages/BikeRental/RentalList.Page.al', '2'),
        ('page', '50105', 'Rental Card', 'Pages/BikeRental/RentalCard.Page.al', '2'),
        ('page', '50106', 'Rental Line Subpage', 'Pages/BikeRental/RentalLineSubpage.Page.al', '2'),
        ('page', '50107', 'Rental Price List', 'Pages/BikeRental/RentalPrice/RentalPriceList.Page.al', '4'),
        ('page', '50108', 'Rental Price Card', 'Pages/BikeRental/RentalPrice/RentalPriceCard.Page.al', '4'),
        ('page', '50109', 'Bicycle API', 'APIs/BicycleAPI.Page.al', '7'),
        ('page', '50110', 'Rental Adjustment Dialog', 'Pages/BikeRental/Dialogs/RentalAdjustmentDialog.Page.al', '6'),
        ('page', '50111', 'Rental Bicycle Lookup', 'Pages/BikeRental/RentalAdjustment/RentalBicycleLookup.Page.al', '6'),
        ('page', '50112', 'Rental Setup', 'Pages/BikeRental/RentalSetup.Page.al', '2'),
        ('page', '50113', 'Rental Cancel Dialog', 'Pages/BikeRental/Dialogs/RentalCancelDialog.Page.al', '2'),
        ('page', '50117', 'Rental API', 'APIs/RentalAPI.Page.al', '7'),
        ('pageextension', '50145', 'Customer Card Rental Ext.', 'PageExtensions/CustomerCardRentalExt.PageExt.al', '5'),
        ('codeunit', '50100', 'Rental Management', 'Codeunits/RentalManagement.Codeunit.al', '2'),
        ('codeunit', '50101', 'Rental Event Subscribers', 'Codeunits/RentalEventSubscribers.Codeunit.al', '6'),
        ('codeunit', '50102', 'Rental Price Calculation', 'Codeunits/RentalPriceCalculation.Codeunit.al', '4'),
        ('query', '50100', 'Rental Analysis', 'Queries/RentalAnalysis.Query.al', '3'),
        ('report', '50100', 'Rental Report', 'Reports/RentalReport.Report.al', '3'),
        ('xmlport', '50100', 'Bicycle Import', 'XMLports/BicycleImport.XmlPort.al', '7'),
        ('permissionset', '50100', 'BS Bike Rental', 'PermissionSets/BSBikeRental.PermissionSet.al', '1–7'),
    ]
    g.table(objs, [1150, 600, 1950, 4068, 550], font_sz=15)
    g.p('Vsaka vrsta objekta ima svoje zaporedje ID-jev, zato lahko na primer table 50100 in page 50100 obstajata hkrati. ID-je uporabite natanko tako, kot so v vodniku, tudi kjer zaporedje ni neprekinjeno (npr. page 50117 in pageextension 50145).')

    # --- Konvencije poimenovanja
    g.h2('Konvencije poimenovanja')
    g.bullets([
        '**Objekti** imajo angleška imena z velikimi začetnicami, npr. `"Rental Type"`. Ime, ki vsebuje presledek ali piko, zapišete v dvojnih narekovajih. Ime objekta je dolgo največ 30 znakov in mora biti enolično med vsemi objekti iste vrste v okolju.',
        '**Datoteke** imajo obliko `ImeObjektaBrezPresledkov.Vrsta.al`, npr. `RentalType.Table.al`, `BicycleStatus.Enum.al`, `RentalTypeList.Page.al`, `BSBikeRental.PermissionSet.al`. Končnica mora biti `.al`.',
        '**Polja** imajo prav tako angleška imena v dvojnih narekovajih, npr. `"Daily Rate"`. ID-ji polj v tabeli si sledijo po vrsti (1, 2, 3 …). Caption polja je enak imenu, ToolTip pa se začne s »Specifies …«.',
        '**Kontrole na straneh** (prvi parameter v `field(...)`, imena skupin in akcij) uporabite natanko tako, kot so v vodniku.',
        '**Spremenljivke** imajo ime po tipu oziroma tabeli brez presledkov, npr. `RentalType: Record "Rental Type";`.',
        '**Label-i** (besedila sporočil) imajo končnico glede na namen: `Err` za napako, `Msg` za obvestilo, `Qst` za vprašanje in `Lbl` za ostala besedila. Če besedilo vsebuje parametre (%1, %2), lastnost `Comment` pove, kaj vsak parameter pomeni.',
        '**Oblika kode**: zamik so štirje presledki, ključne besede (`begin`, `end`, `if`, `then`) so zapisane z malimi črkami, klici metod imajo oklepaje, npr. `FindFirst()`. Komentarji v kodi so v slovenščini in se začnejo z `//`.',
    ])

    # --- Snippeti
    g.h2('Snippeti in pomoč urejevalnika')
    g.p('Razširitev AL Language ima pripravljene vzorce kode (snippete). V prazni datoteki `.al` vpišete črko `t` in iz seznama izberete vzorec, nato s tipko Tab skačete med mesti, ki jih morate izpolniti. Za to fazo so uporabni:', keep_next=True)
    g.table([
        ('Snippet', 'Kaj ustvari'),
        ('ttable', 'ogrodje tabele (polja, ključi, triggerji)'),
        ('tfield, tfieldcode, tfieldtext', 'polje v tabeli'),
        ('tkey', 'ključ tabele'),
        ('tenum, tenumvalue', 'enum in njegovo vrednost'),
        ('tpage', 'stran (izberete vrsto, npr. Page of type List)'),
        ('tpagefield', 'polje na strani'),
        ('ttrigger', 'trigger'),
        ('tpermissionset', 'permission set'),
    ], [2600, 5718])
    g.p('Snippet ustvari splošno ogrodje, ki vsebuje tudi dele, ki jih v tej rešitvi ne potrebujete (npr. `DataClassification` na vsakem polju, `fieldgroups`, prazne triggerje `OnModify` in `OnRename` ali spremenljivko `myInt`). Odvečne dele pobrišite. Končna vsebina datoteke mora biti enaka kodi v vodniku.')
    g.p('Druge pogoste bližnjice v Visual Studio Code:', keep_next=True)
    g.table([
        ('Bližnjica', 'Ukaz'),
        ('Ctrl+Shift+P', 'ukazna paleta (npr. AL: Go!, AL: Download Symbols)'),
        ('Ctrl+Space', 'IntelliSense: predlogi imen polj, lastnosti in metod'),
        ('Ctrl+Shift+B', 'prevajanje in pakiranje projekta (AL: Package)'),
        ('Ctrl+F5', 'objava v Business Central brez razhroščevanja'),
        ('F5', 'objava z razhroščevanjem'),
        ('Ctrl+Shift+M', 'okno Problems z napakami in opozorili'),
        ('F12', 'skok na definicijo objekta ali polja'),
        ('Shift+Alt+F', 'samodejno oblikovanje (zamiki) trenutne datoteke'),
    ], [2600, 5718])

    # --- Skupno okolje
    g.h2('Delo v skupnem okolju Business Central')
    g.pomembno([
        'Business Central ne dovoli, da bi dve nameščeni aplikaciji imeli objekt iste vrste z enakim ID-jem ali enakim imenom. Če je v istem okolju (isti container ali isti tenant) že nameščena referenčna rešitev BSBikeRental ali aplikacija drugega novinca, objava vaše aplikacije ne uspe, ker vsebuje iste ID-je in imena objektov (npr. table 50100 "Rental Type").',
        'Zato delajte v svojem containerju. Če to ni mogoče, morate obstoječo aplikacijo pred prvo objavo odstraniti (stran Extension Management: Uninstall in nato Unpublish). Pred tem se dogovorite z mentorjem oziroma lastnikom aplikacije, saj s tem odstranite tudi njegovo delo v okolju.',
        'Nov GUID v app.json (Korak 1.0.3) loči vašo aplikacijo od referenčne, ne odpravi pa konflikta ID-jev in imen objektov.',
    ])

    # --- Priprava (iz izvirne naloge)
    g.h2('Priprava:', 'Osnove dela v Business Central')
    g.p('Navodila predpostavljajo, da imate razvojno okolje (Visual Studio Code z razširitvijo AL Language in povezano okolje Business Central s Cronus bazo) že pripravljeno ter da znate aplikacijo prevesti in objaviti; to je opisano v ločenih navodilih. Za delo po teh navodilih morate poznati še naslednje osnove Business Central:', keep_next=True)
    g.bullets([
        'Iskalnik (ikona lupe ali bližnjica Alt+Q): z njim odprete katerokoli stran, poročilo ali query, na primer Customers, Items, No. Series ali Sales Price Lists. Vaši objekti se v iskalniku pojavijo šele, ko jim nastavite UsageCategory in ApplicationArea.',
        'Delovni datum (Work Date): datum, ki ga Business Central predlaga kot datum dokumentov in ki ga v kodi dobite s funkcijo WorkDate(). Nastavite ga v My Settings (ikona zobnika → My Settings → Work Date). Delovni datum v Cronus bazi se lahko razlikuje od današnjega, zato pred testiranjem izposoj, vračil in cenikov vedno preverite, kateri datum uporabljate.',
        'Cronus: demo podjetje z že pripravljenimi strankami, artikli, knjižnimi skupinami in nastavitvami knjiženja. Pri testiranju uporabljajte obstoječe stranke (npr. 10000) in jim po potrebi dopolnite nove podatke.',
        'Nastavitve, ki jih rešitev potrebuje: številsko serijo za izposoje in stran Rental Setup pripravite v Nalogi 2.4, storitveni artikel z mersko enoto in prodajni cenik v Nalogi 4.5, artikel za prodajno naročilo in nastavitve knjiženja pa v Nalogi 6.1.',
        'Napake: vsaka kontrola naj uporabniku prikaže razumljivo napako (Error z Label-om). Napaka prekine celotno transakcijo, zato se ob njej ne sme shraniti nobena delna sprememba podatkov.',
    ])
    g.p('Vsaka faza se zaključi s preizkusom (Preizkus faze). Pri preizkusu namenoma preverite tudi neveljavne primere: ali se prikaže pričakovana napaka in ali podatki ostanejo nespremenjeni. Naslednjo fazo začnite šele, ko vsi koraki preizkusa delujejo, saj vsaka faza gradi na prejšnjih. Ob koncu vsake faze dopolnite tudi permission set z novimi objekti.')
    g.p('Naloge in alineje, označene z DODATNO, niso obvezne in so namenjene tistim, ki osnovne naloge končajo hitreje. Odstavki z oznako Namig nakazujejo, s katerimi lastnostmi ali funkcijami AL lahko zahtevo izvedete.')

    # ------------------------------------------------------------------ FAZA 1
    g.h1('FAZA 1 – Osnove')
    g.p('V tej fazi ustvarite projekt, šifrant vrst koles (Rental Type), evidenco koles (Bicycle) in strani za delo z njima. Ob koncu faze bo projekt vseboval aplikacijo, ki jo objavite v Business Central, vnesete testne podatke in preizkusite vse kontrole iz nalog 1.1 in 1.2.')
    g.p('Pri tej fazi spoznate osnovne gradnike AL: tabelo, polja in ključe, enum, trigger in kontrole z napakami, strani tipa Card in List, povezave med tabelami in permission set.')

    # ---- Naloga 1.0
    g.h2('Naloga 1.0:', 'Ustvarite projekt in nastavite app.json')
    g.p('Te naloge v izvirni nalogi ni. Dodana je zato, da vodnik začnete s praznim projektom, ki se ujema z referenčno rešitvijo.')

    g.h3('1.0.1', 'Ustvarite projekt z AL: Go!')
    g.lead('Kaj naredite:', 'z ukazom AL: Go! ustvarite nov projekt AL.')
    g.lead('Zakaj:', 'ukaz ustvari mapo projekta z osnovnimi datotekami, ki jih potrebuje vsaka razširitev Business Central.')
    g.lead('Postopek:', '')
    g.numbered([
        'Ustvarite prazno mapo za projekt, na primer mapo svojega novega repozitorija (v vodniku se imenuje `BSBikeRental`, ime mape pa lahko izberete sami).',
        'V Visual Studio Code odprite ukazno paleto (Ctrl+Shift+P), vpišite `AL: Go!` in pritisnite Enter.',
        'Kot pot projekta vpišite pot do mape iz 1. točke in pritisnite Enter.',
        'Če VS Code vpraša za predlogo projekta, izberite **Hello World**. Če vpraša za začetek območja ID-jev, vpišite `50100`.',
        'Kot ciljno platformo (Target Platform) izberite najvišjo ponujeno različico. Vrednosti v app.json boste v Koraku 1.0.3 tako ali tako zamenjali.',
        'Kot strežnik izberite **Your own server**. Povezavo na svoj container v datoteki `.vscode/launch.json` nastavite po ločenih navodilih za razvojno okolje.',
    ])
    g.p('VS Code odpre nov projekt. V Raziskovalcu vidite datoteke `app.json`, `HelloWorld.al` in mapo `.vscode` z datoteko `launch.json`.')
    g.slika('1.0-a', 'Raziskovalec v VS Code z novim projektom, ki ga je ustvaril AL: Go!')
    g.lead('Razlaga:', '')
    g.bullets([
        '**Razširitev (extension)**: standardne aplikacije Business Central ne spreminjate. Vaša aplikacija doda nove objekte (tabele, strani …) in razširi obstoječe. Business Central jo namesti poleg standardne aplikacije.',
        '**app.json** je opis aplikacije (manifest): ime, izdajatelj, različica, območje ID-jev, potrebne različice BC.',
        '**launch.json** pove, v katero okolje Business Central se aplikacija objavi.',
    ])

    g.h3('1.0.2', 'Odstranite datoteko HelloWorld.al')
    g.lead('Kaj naredite:', 'v Raziskovalcu z desnim klikom na `HelloWorld.al` izberite **Delete** in potrdite brisanje.')
    g.lead('Zakaj:', 'datoteka je samo primer, ki razširi stran Customer List in ob odprtju prikaže sporočilo. Ni del rešitve.')

    g.h3('1.0.3', 'Nastavite app.json')
    g.lead('Kaj naredite:', 'vsebino datoteke `app.json` zamenjate s spodnjo. Vrednost `"id"` pustite tako, kot jo je ustvaril AL: Go! (vaš GUID), namesto besedila VSTAVITE-SVOJ-GUID.')
    g.lead('Zakaj:', 'nastavitve se morajo ujemati z referenčno rešitvijo (ime, izdajatelj, območje ID-jev 50100–50149, funkcije, jezik), le GUID je vaš.')
    g.code(P_APP, APP_JSON, mode='celotno vsebino zamenjajte, vrstico "id" ohranite')
    g.lead('Razlaga lastnosti:', '')
    g.bullets([
        '`id` – enolični identifikator aplikacije (GUID). Vsaka aplikacija mora imeti svojega.',
        '`name`, `publisher`, `version` – ime aplikacije, izdajatelj in različica. Skupaj določajo ime datoteke `.app`, ki nastane ob prevajanju.',
        '`brief`, `description` – kratek in daljši opis. Opis že opisuje celotno rešitev, ki jo boste zgradili do konca FAZE 7.',
        '`platform`, `application` – najnižja različica platforme in aplikacije Business Central, ki jo aplikacija potrebuje (28.0 = Business Central 2026 release wave 1).',
        '`runtime` – različica jezika AL (17.0). Določa, katere lastnosti in funkcije AL lahko uporabljate.',
        '`idRanges` – območje ID-jev za vaše objekte. Prevajalnik javi napako, če objekt dobi ID zunaj območja.',
        '`resourceExposurePolicy` – dovoljuje razhroščevanje in prenos izvorne kode iz okolja.',
        '`features`: `NoImplicitWith` pomeni, da na straneh do polj zapisa vedno dostopate preko `Rec.` (npr. `Rec."Daily Rate"`). `TranslationFile` ob vsakem prevajanju ustvari datoteko `Translations/BSBikeRental.g.xlf` z vsemi besedili za prevod.',
        '`supportedLocales` – jezik, v katerem so napisana besedila aplikacije (en-US). Prevod v slovenščino ni del naloge.',
    ])
    g.pomembno([
        'Če ste app.json kopirali iz drugega projekta, ustvarite nov GUID, npr. v PowerShellu z ukazom `[guid]::NewGuid()`. Dve aplikaciji z istim GUID-om se v istem okolju izključujeta.',
    ])

    g.h3('1.0.4', 'Dodajte datoteko .gitignore')
    g.lead('Kaj naredite:', 'v korenu projekta ustvarite datoteko `.gitignore`.')
    g.lead('Zakaj:', 'projekt hranite v repozitoriju git. Datoteke, ki jih ustvari prevajalnik ali ki so vezane na vaš računalnik (simboli, paket `.app`, nastavitve `.vscode`), ne sodijo v repozitorij.')
    g.code(P_GIT, GITIGNORE)
    g.p('Vsaka vrstica je vzorec poti, ki jih git ne spremlja. Vrstice z `#` so komentarji. Vzorca `Azure/` in `Docs/` sta v referenčni rešitvi za lokalne mape z gradivom in vam ne škodita.')

    g.h3('1.0.5', 'Prenesite simbole in prvič prevedite projekt')
    g.lead('Kaj naredite:', '')
    g.numbered([
        'V ukazni paleti (Ctrl+Shift+P) zaženite `AL: Download Symbols`. VS Code se poveže na okolje iz `launch.json` in v mapo `.alpackages` prenese simbole (System, System Application, Business Foundation, Base Application, Application).',
        'Projekt prevedite s Ctrl+Shift+B.',
    ])
    g.lead('Razlaga:', '')
    g.bullets([
        '**Simboli** opisujejo objekte standardne aplikacije (npr. tabelo Customer). Prevajalnik jih potrebuje, da preveri vašo kodo.',
        '**Prevajanje** (Ctrl+Shift+B) preveri kodo in ustvari paket `Default Publisher_BSBikeRental_1.0.0.0.app` v korenu projekta. **Objava** (Ctrl+F5) paket prevede in ga namesti v Business Central. Dokler aplikacija nima strani, je ne objavljate, le prevajate.',
    ])
    g.lead('Preverjanje:', 'v oknu Problems ni napak. V korenu projekta sta nastala paket `.app` in mapa `Translations` z datoteko `BSBikeRental.g.xlf`.')
    g.slika('1.0-b', 'Raziskovalec v VS Code po prvem prevajanju: mape .alpackages, .vscode in Translations ter paket .app')

    # ---- Naloga 1.1
    g.h2('Naloga 1.1:', 'Ustvarite tabelo Rental Type')
    g.zahteve([
        'Podjetje potrebuje šifrant vrst koles, ki določa osnovne pogoje izposoje (cena, trajanje, varščina). Vaša naloga je, da ustvarite tabelo Rental Type, ki bo omogočala vnos teh podatkov.',
        'Tabela mora vsebovati naslednja polja:',
        '- Code – enolična oznaka vrste kolesa',
        '- Description – opis vrste kolesa',
        '- Daily Rate – cena izposoje na dan',
        '- Max Rental Days – največje dovoljeno število dni izposoje',
        '- Requires Deposit – ali je potrebna varščina',
        '- Deposit Amount – znesek varščine',
        'Pri implementaciji upoštevajte naslednja pravila:',
        '- koda vrste kolesa ne sme biti prazna',
        '- cena ne sme biti negativna, prav tako znesek varščine (Deposit Amount)',
        '- maksimalno število dni mora biti vsaj 1 (privzeta vrednost naj bo 1)',
        '- če je označeno, da je potrebna varščina, mora biti znesek večji od 0 (uporabite trigger OnValidate na polju Deposit Amount); ob označitvi polja Requires Deposit naj se znesek ponovno preveri, ob odznačitvi pa naj se znesek ponastavi na 0',
        '- vrste kolesa ni mogoče izbrisati, če jo že uporablja katerokoli kolo',
        '**Namig:** ker se ob označitvi Requires Deposit znesek preveri, ga uporabnik vnese pred označitvijo. Na kartici zato postavite polje Deposit Amount pred Requires Deposit.',
    ])
    g.p('Zadnje pravilo (brisanje vrste kolesa) potrebuje tabelo Bicycle, ki jo ustvarite šele v Nalogi 1.2. Zato ga dodate v Koraku 1.2.4.')

    g.h3('1.1.1', 'Ustvarite tabelo z vsemi polji in ključem')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Tables/BikeRental/RentalType.Table.al` s tabelo Rental Type, njenimi šestimi polji in primarnim ključem.')
    g.lead('Postopek:', 'v Raziskovalcu VS Code kliknite ikono **New File** (ali desni klik na prazen del Raziskovalca → New File), vpišite celotno pot `src/Tables/BikeRental/RentalType.Table.al` in pritisnite Enter. VS Code ustvari mape in odpre prazno datoteko. Vanjo vpišite kodo in jo shranite (Ctrl+S). Enako ustvarite vse nove datoteke v nadaljevanju.')
    g.lead('Zakaj:', 'tabela je osnova šifranta vrst koles. Pravila »koda ne sme biti prazna«, »cena in znesek varščine ne smeta biti negativna« in »največje število dni je vsaj 1, privzeto 1« izvedete kar z lastnostmi polj, brez kode.')
    g.code(P_RT, RT_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`table 50100 "Rental Type"` – vrsta objekta, ID iz območja v app.json in ime objekta. Vsebina objekta je med zavitima oklepajema `{ }`.',
        '`Caption` – napis, ki ga uporabnik vidi v Business Central. Napisi se prevajajo (pridejo v datoteko .g.xlf). Lastnost se konča s podpičjem.',
        '`DataClassification = CustomerContent` – razvrstitev podatkov za varstvo osebnih podatkov (GDPR). Nastavljena na tabeli velja za vsa polja tabele.',
        '`fields` – seznam polj. Vsako polje ima obliko `field(ID; "Ime"; Tip)`.',
        'Podatkovni tipi: `Code[20]` je koda do 20 znakov, ki se shrani z velikimi črkami (primerna za šifre); `Text[100]` je poljubno besedilo do 100 znakov; `Decimal` je decimalno število (zneski); `Integer` je celo število; `Boolean` je potrditveno polje (da/ne).',
        '`ToolTip` – opis polja, ki se prikaže ob premiku miške nad polje. Zapišete ga na polju v tabeli, zato ga podedujejo vse strani, ki polje prikazujejo (namig iz uvoda).',
        '`NotBlank = true` – polje ne sme biti prazno. Business Central to preveri ob vnosu.',
        '`MinValue = 0` – najmanjša dovoljena vrednost. Negativne vrednosti Business Central zavrne z napako, zato posebne kode ne potrebujete.',
        '`InitValue = 1` – privzeta vrednost polja v novem zapisu. Skupaj z `MinValue = 1` izpolni pravilo za Max Rental Days.',
        '`keys` – ključi tabele. Prvi ključ je primarni ključ: `key(PK; "Code")` pomeni, da je Code enolična oznaka zapisa. `Clustered = true` pomeni, da so zapisi v bazi fizično urejeni po tem ključu.',
    ])
    g.p('ToolTip polja Daily Rate že omenja cenik izposoje (rental price list), ki ga dodate v FAZI 4. Besedilo je napisano za končno rešitev, da ga kasneje ni treba spreminjati.')
    g.lead('Preverjanje:', 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.')

    g.h3('1.1.2', 'Dodajte kontrolo varščine')
    g.lead('Kaj naredite:', 'poljema Requires Deposit in Deposit Amount dodate trigger `OnValidate`, besedilo napake pa zapišete v Label.')
    g.lead('Zakaj:', 'pravila »če je potrebna varščina, mora biti znesek večji od 0« ni mogoče izraziti z lastnostjo, ker je odvisno od dveh polj. Zato ga izvedete s kodo.')
    g.code(P_RT, RT_2, prev=RT_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Trigger** je koda, ki se izvede ob dogodku. `trigger OnValidate()` na polju se izvede, ko uporabnik na strani spremeni vrednost polja, ali ko koda pokliče `Validate` za to polje.',
        '`begin` … `end;` – blok kode, ki ga trigger izvede.',
        '`if` pogoj `then` … `else` … – pogojni stavek. Pred `else` ni podpičja.',
        'V kodi tabele do polj trenutnega zapisa dostopate kar z imenom, npr. `"Requires Deposit"`.',
        '`Validate("Deposit Amount")` – ponovno izvede trigger OnValidate polja Deposit Amount in s tem preveri znesek. Tako ob označitvi Requires Deposit dobite enako preverjanje kot ob vnosu zneska.',
        '`"Deposit Amount" := 0` – prireditev vrednosti. Neposredna prireditev (`:=`) trigerja OnValidate ne sproži.',
        '`and`, `<=` – logični in primerjalni operator. Oklepaji določajo vrstni red izračuna.',
        '`Error(DepositAmountErr)` – prikaže napako in prekine celotno transakcijo. Vse spremembe, ki so bile narejene od začetka dejanja, se razveljavijo, zato se vrednost ne shrani.',
        '`var` na koncu objekta – globalne spremenljivke objekta, ki jih lahko uporablja vsa koda v tabeli.',
        '`Label` – besedilo, ki se prevaja (pride v datoteko .g.xlf). Vsa besedila sporočil in napak so v Label-ih (zahteva iz uvoda). Končnica `Err` pove, da gre za napako.',
    ])
    g.p('Zaporedje dogodkov na kartici: uporabnik najprej vnese Deposit Amount (kontrola se izvede, a ker varščina še ni označena, napake ni), nato označi Requires Deposit (kontrola se izvede ponovno, zdaj z označeno varščino). Ob odznačitvi se znesek nastavi na 0 brez kontrole. Zato je na kartici polje Deposit Amount pred Requires Deposit (Korak 1.3.1).')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ---- Naloga 1.2
    g.h2('Naloga 1.2:', 'Ustvarite tabelo Bicycle')
    g.zahteve([
        'Vsako posamezno kolo mora biti evidentirano v sistemu in povezano z vrsto kolesa. Ustvarite tabelo Bicycle, ki bo omogočala vodenje posameznih koles.',
        'Pred izdelavo tabele Bicycle ustvarite še enum Bicycle Status, ki vsebuje naslednje vrednosti za statuse:',
        '- Available – Na voljo',
        '- Rented – Izposojeno',
        '- Maintenance – Na servisu',
        '- Retired – Izločeno',
        'Tabela mora vsebovati naslednja polja:',
        '- No. – enolična oznaka kolesa',
        '- Rental Type Code – povezava na Rental Type',
        '- Description – opis kolesa',
        '- Status – stanje kolesa (Available, Rented, Maintenance, Retired)',
        '- Purchase Date – datum nakupa',
        '- Purchase Price – nabavna vrednost',
        '- Current Location – lokacija kolesa',
        '- Last Service Date – datum zadnjega servisa',
        'Pri implementaciji upoštevajte:',
        '- ob izbiri vrste kolesa se mora opis samodejno prenesti',
        '- status mora imeti privzeto vrednost “Available”',
        '- nabavna cena ne sme biti negativna',
        '- Rental Type Code ne sme biti prazen (kolesa brez vrste kolesa ni mogoče shraniti)',
        '- kolesa ni mogoče izbrisati, če je na izposoji s statusom Open ali Active',
        '- statusa Rented uporabnik ne sme ročno nastaviti ali spremeniti – upravlja ga izključno proces izposoje (Naloga 2.3); ročno lahko izbira med statusi Available, Maintenance in Retired',
        '**Namig:** prazno vrsto kolesa preverite tudi ob vstavljanju zapisa (trigger OnInsert), na kartici kolesa pa nastavite DelayedInsert, da se zapis shrani šele, ko je vrsta vnesena. Pri zaščiti statusa Rented razmislite o razliki med Validate in neposredno dodelitvijo vrednosti (:=) – kdaj se trigger OnValidate sproži in kdaj ne?',
    ])
    g.p('Pravilo »kolesa ni mogoče izbrisati, če je na izposoji s statusom Open ali Active« potrebuje tabeli izposoje, ki ju ustvarite v FAZI 2. Zato ga tabeli Bicycle dodate v Nalogi 2.1. Vsa ostala pravila izvedete v tej nalogi.')

    g.h3('1.2.1', 'Ustvarite enum Bicycle Status')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Enums/BikeRental/BicycleStatus.Enum.al` z enumom Bicycle Status in štirimi vrednostmi.')
    g.lead('Zakaj:', 'polje Status v tabeli Bicycle lahko zavzame samo štiri vnaprej določene vrednosti. Enum mora obstajati pred tabelo, ki ga uporablja.')
    g.code(P_ENUM, ENUM_STATUS)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Enum** je seznam vnaprej določenih vrednosti. Na strani se polje tipa enum prikaže kot spustni seznam.',
        '`value(0; "Available")` – vrednost enuma: številka, ki se shrani v bazo, in ime, ki ga uporabljate v kodi. Prva vrednost (0) je tudi privzeta vrednost polja.',
        '`Caption` vrednosti je napis v spustnem seznamu. Napisi so angleški, slovenski izrazi iz naloge (Na voljo, Izposojeno …) so njihov prevod in niso del kode.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.2.2', 'Ustvarite tabelo Bicycle')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Tables/BikeRental/Bicycle.Table.al` s tabelo Bicycle, osmimi polji in primarnim ključem.')
    g.lead('Zakaj:', 'tabela vodi posamezna kolesa. Z lastnostmi polj izvedete pravila o povezavi na vrsto kolesa, privzetem statusu, prazni vrsti kolesa in negativni nabavni ceni, s kratkim triggerjem pa prenos opisa.')
    g.code(P_B, B_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`TableRelation = "Rental Type".Code` – polje je povezano s poljem Code v tabeli Rental Type. Business Central na strani ponudi izbiro (lookup) iz tabele Rental Type in ne dovoli vnosa kode, ki v tabeli ne obstaja.',
        '`NotBlank = true` na Rental Type Code – vrsta kolesa ne sme biti prazna, ko jo uporabnik vnaša ali briše na strani.',
        '`var` znotraj triggerja – lokalne spremenljivke, ki obstajajo samo med izvajanjem triggerja. Zapišete jih med `trigger …()` in `begin`.',
        '`RentalType: Record "Rental Type"` – spremenljivka tipa zapis (Record). Predstavlja en zapis tabele Rental Type, ki ga lahko preberete ali spremenite.',
        '`RentalType.Get("Rental Type Code")` – prebere zapis s podanim primarnim ključem. Vrne `true`, če zapis obstaja, zato ga lahko uporabite v pogoju `if`.',
        '`Description := RentalType.Description` – opis vrste kolesa prepišete v opis kolesa. Uporabnik ga lahko nato še spremeni.',
        '`Date` – podatkovni tip za datum.',
        '`Enum "Bicycle Status"` – polje tipa enum. `InitValue = Available` nastavi privzeti status novega kolesa.',
        '`MinValue = 0` na Purchase Price prepreči negativno nabavno ceno.',
    ])
    g.p('V tabeli Bicycle med lastnostmi tabele in razdelkom `fields` ni prazne vrstice. Prazne vrstice in zamiki na prevajanje ne vplivajo, vodnik pa jih zapisuje enako kot referenčna rešitev.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.2.3', 'Zaščitite status Rented in preverite vrsto kolesa ob vstavljanju')
    g.lead('Kaj naredite:', 'polju Status dodate trigger `OnValidate`, ki prepreči ročno nastavitev ali spremembo statusa Rented, tabeli pa trigger `OnInsert`, ki prepreči shranjevanje kolesa brez vrste.')
    g.lead('Zakaj:', 'status Rented upravlja samo proces izposoje. Lastnost NotBlank se preveri le ob vnosu v polje, zato kolo, pri katerem uporabnik vrste sploh ne vnese, prestrežete šele ob vstavljanju zapisa (namig iz naloge).')
    g.code(P_B, B_2, prev=B_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`//` – komentar. Prevajalnik besedilo do konca vrstice preskoči.',
        '`xRec` – vrednosti zapisa pred spremembo. V triggerju OnValidate je `Status` nova vrednost, `xRec.Status` pa vrednost pred spremembo.',
        '`exit` – takoj konča trigger. Če se status ni spremenil, ni kaj preverjati.',
        '`Status::Rented` – vrednost enuma v kodi: ime polja (ali tipa), dvojno dvopičje in ime vrednosti.',
        '`or` – logični »ali«. Napaka se javi, če je nova vrednost Rented ali če je bila prejšnja vrednost Rented. Tako uporabnik statusa Rented ne more niti nastaviti niti spremeniti.',
        '`Error(StatusManagedByRentalErr, "No.")` – parameter `"No."` se v besedilu napake vstavi na mesto `%1`. Lastnost `Comment` v Label-u prevajalcu pove, kaj %1 pomeni.',
        '`trigger OnInsert()` na nivoju tabele – izvede se tik preden se nov zapis shrani v bazo. Poleg njega obstajajo še OnModify, OnDelete in OnRename.',
        '`TestField("Rental Type Code")` – preveri, da polje ni prazno. Če je prazno, javi standardno napako Business Central in prekine shranjevanje.',
        'Triggerji in razdelek `var` so lahko v poljubnem vrstnem redu. Vodnik jih zapisuje v enakem vrstnem redu kot referenčna rešitev.',
    ])
    g.namig([
        'Odgovor na vprašanje iz namiga naloge: trigger OnValidate se sproži, ko uporabnik spremeni polje na strani ali ko koda pokliče `Validate`. Pri neposredni dodelitvi (`Status := Status::Rented`) se ne sproži. Proces izposoje v FAZI 2 bo status nastavil z neposredno dodelitvijo, zato ga ta kontrola ne bo ustavila, uporabnika na kartici kolesa pa bo.',
    ], label='Validate ali :=')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.2.4', 'Preprečite brisanje vrste kolesa, ki jo uporablja kolo')
    g.lead('Kaj naredite:', 'tabeli Rental Type dodate trigger `OnDelete`, ki preveri, ali katerokoli kolo uporablja vrsto, ki jo uporabnik briše.')
    g.lead('Zakaj:', 'pravilo iz Naloge 1.1 »vrste kolesa ni mogoče izbrisati, če jo že uporablja katerokoli kolo«. Zdaj, ko tabela Bicycle obstaja, ga lahko izvedete.')
    g.code(P_RT, RT_3, prev=RT_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnDelete()` – izvede se tik preden se zapis izbriše. Napaka v triggerju brisanje prekine.',
        '`Bicycle.SetRange("Rental Type Code", Code)` – nastavi filter: spremenljivka Bicycle bo videla samo kolesa, katerih Rental Type Code je enak kodi vrste, ki jo brišete. `Code` je polje trenutnega zapisa Rental Type.',
        '`Bicycle.FindFirst()` – poišče prvi zapis, ki ustreza filtru. Vrne `true`, če tak zapis obstaja, in ga naloži v spremenljivko, zato lahko v napaki izpišete številko kolesa `Bicycle."No."`.',
        'Label `RentalTypeDeleteNotAllowedErr` ima dva parametra: %1 je koda vrste, %2 številka kolesa.',
    ])
    g.p('V FAZI 4 boste temu triggerju dodali še kontrolo cenika: vrste kolesa ne bo mogoče izbrisati, če zanjo obstaja cenik.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ---- Naloga 1.3
    g.h2('Naloga 1.3:', 'Za tabeli Rental Type in Bicycle pripravite še uporabniške strani (Pages)')
    g.zahteve([
        'Da bo uporabnik lahko delal s podatki, je potrebno za ustvarjeni tabeli pripraviti tudi ustrezen uporabniški vmesnik.',
        'Ustvarite naslednje strani:',
        '- Rental Type List (seznam vrst koles)',
        '- Rental Type Card (kartica vrste kolesa)',
        '- Bicycle List (seznam koles)',
        '- Bicycle Card (kartica kolesa)',
        'Na kartici kolesa (Bicycle Card) mora biti omogočeno:',
        '- vnos vseh podatkov o kolesu',
        '- izbira vrste kolesa iz šifranta',
        '- pregled statusa kolesa',
        'Pri implementaciji upoštevajte:',
        '- List stran naj prikazuje ključne podatke (npr. Code, Description, Daily Rate pri Rental Type).',
        '- Card stran naj vsebuje vsa polja iz tabele.',
        '- Omogočite, da lahko uporabnik iz List strani odpre izbrani zapis v Card strani',
        '- Na list strani naj bo omogočeno ustvarjanje novih zapisov. List strani naj bodo samo za branje, nov zapis pa uporabnik ustvari z akcijo New, ki odpre Card stran.',
        '- Poskrbite, da so polja smiselno razporejena v skupine (General ipd.).',
        '**Namig:** na List strani uporabite lastnosti Editable = false in CardPageId.',
        'Razmislite:',
        '- katera polja so pomembna za prikaz v seznamu',
        '- kako bo uporabnik najhitreje našel želene podatke',
        '- kako povezati Bicycle z Rental Type preko lookup-a',
        'Povežite tabele s pripadajočimi stranmi. S tem omogočite lažjo izbiro podatkov, hitrejši dostop do seznama zapisov in boljšo uporabniško izkušnjo.',
    ])
    g.p('Kartico vsake tabele ustvarite pred seznamom, ker seznam s lastnostjo CardPageId kaže na kartico. Če bi najprej ustvarili seznam, se projekt ne bi prevedel. Na koncu naloge tabeli povežete s seznamoma (lookup), ustvarite permission set in aplikacijo prvič objavite.')

    g.h3('1.3.1', 'Ustvarite stran Rental Type Card')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalType/RentalTypeCard.Page.al` s kartico vrste kolesa.')
    g.lead('Zakaj:', 'na kartici uporabnik vnese in ureja posamezno vrsto kolesa. Polja so razporejena v tri skupine, Deposit Amount pa je pred Requires Deposit (namig iz Naloge 1.1).')
    g.code(P_RT_CARD, RT_CARD)
    g.lead('Razlaga:', '')
    g.bullets([
        '`page 50101 "Rental Type Card"` – objekt strani. Strani imajo svoje zaporedje ID-jev, zato ID 50101 ne trči s tabelo 50101.',
        '`PageType = Card` – kartica prikazuje en zapis z vsemi podatki.',
        '`SourceTable = "Rental Type"` – tabela, katere podatke stran prikazuje.',
        '`ApplicationArea = All` – na strani in na vsakem polju določa, v katerem obsegu funkcionalnosti je element viden. Brez nje se polje uporabniku ne prikaže.',
        '`layout` → `area(Content)` – vsebina strani. `group(GeneralInfo)` je skupina polj, ki se na kartici prikaže kot zavihek (FastTab) z napisom iz `Caption`.',
        '`field(Code; Rec."Code")` – polje na strani: ime kontrole in izvor podatka. `Rec` je trenutni zapis izvorne tabele (zaradi funkcije NoImplicitWith ga morate vedno navesti).',
        'Napis in ToolTip polja stran prevzame iz tabele, zato ju na strani ne ponavljate.',
    ])
    g.p('V FAZI 4 (DODATNO, Naloga 4.4) boste v skupino Rental Info dodali še polje Rental Item No.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.2', 'Ustvarite stran Rental Type List')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalType/RentalTypeList.Page.al` s seznamom vrst koles.')
    g.lead('Zakaj:', 'seznam prikaže ključne podatke vseh vrst koles, je samo za branje, odpre kartico izbranega zapisa in z akcijo New kartico za nov zapis. Dosegljiv je preko iskalnika.')
    g.code(P_RT_LIST, RT_LIST)
    g.lead('Razlaga:', '')
    g.bullets([
        '`PageType = List` – seznam prikazuje več zapisov v vrsticah.',
        '`CardPageId = "Rental Type Card"` – kartica, ki se odpre ob odprtju zapisa iz seznama in ob akciji New. Akcijo New Business Central doda sam.',
        '`UsageCategory = Lists` – stran se pojavi v iskalniku (Alt+Q) v skupini seznamov. Za prikaz v iskalniku sta potrebni UsageCategory in ApplicationArea.',
        '`Editable = false` – seznam je samo za branje. Podatke uporabnik ureja na kartici.',
        '`repeater(RentalTypes)` – ponavljajoči se del seznama: vsaka vrstica je en zapis, vsako polje en stolpec.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.3', 'Povežite tabelo Rental Type s seznamom')
    g.lead('Kaj naredite:', 'tabeli Rental Type dodate lastnosti `LookupPageId` in `DrillDownPageId`.')
    g.lead('Zakaj:', 'ko uporabnik v polju, ki je povezano na Rental Type (npr. Rental Type Code na kolesu), odpre izbiro, Business Central prikaže stran, nastavljeno v LookupPageId. Tako izbira vrste kolesa uporablja vaš seznam (vprašanje »kako povezati Bicycle z Rental Type preko lookup-a«).')
    g.code(P_RT, RT_4, prev=RT_3)
    g.lead('Razlaga:', '')
    g.bullets([
        '`LookupPageId` – stran, ki se odpre pri izbiri vrednosti (lookup) v polju z relacijo na to tabelo.',
        '`DrillDownPageId` – stran, ki se odpre pri pregledu podrobnosti (drilldown), npr. ob kliku na vrednost seštevka.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.4', 'Ustvarite stran Bicycle Card')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/Bicycle/BicycleCard.Page.al` s kartico kolesa. Strani koles so v mapi `Pages/Bicycle`, ne v `Pages/BikeRental`.')
    g.lead('Zakaj:', 'na kartici uporabnik vnese vse podatke o kolesu, izbere vrsto kolesa iz šifranta in vidi status. Zapis se shrani šele, ko je vnesena vrsta kolesa (namig iz Naloge 1.2).')
    g.code(P_B_CARD, B_CARD)
    g.lead('Razlaga:', '')
    g.bullets([
        '`DelayedInsert = true` – nov zapis se ne shrani takoj po vnosu primarnega ključa (No.), ampak šele, ko uporabnik zapusti zapis. Do takrat lahko vnese vrsto kolesa, zato kontrola v OnInsert ne prekine vnosa prezgodaj.',
        '`ShowMandatory = true` – ob polju se prikaže rdeča zvezdica, ki uporabniku pove, da je polje obvezno.',
        'Polje Description je zapisano kot `Rec.Description` brez narekovajev. Narekovaji so obvezni le za imena s presledki ali posebnimi znaki, pri enobesednih imenih pa so neobvezni.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.5', 'Ustvarite stran Bicycle List')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/Bicycle/BicycleList.Page.al` s seznamom koles.')
    g.lead('Zakaj:', 'seznam prikaže ključne podatke koles (številka, opis, vrsta, status, lokacija), je samo za branje in odpira kartico kolesa.')
    g.code(P_B_LIST, B_LIST)
    g.p('Stran ne uvaja novih pojmov. V FAZI 7 boste seznamu dodali akcijo Import Bicycles.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.6', 'Povežite tabelo Bicycle s seznamom')
    g.lead('Kaj naredite:', 'tabeli Bicycle dodate lastnosti `LookupPageId` in `DrillDownPageId`.')
    g.lead('Zakaj:', 'izbira kolesa v kasnejših fazah (npr. na vrstici izposoje v FAZI 2) bo uporabljala vaš seznam koles.')
    g.code(P_B, B_3, prev=B_2)
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.7', 'Ustvarite permission set')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/PermissionSets/BSBikeRental.PermissionSet.al` s permission setom, ki pokriva vse objekte FAZE 1.')
    g.lead('Zakaj:', 'zahteva iz uvoda: permission set naj bo dodeljiv in naj pokriva vse objekte rešitve. Ob koncu vsake naslednje faze ga dopolnite z novimi objekti.')
    g.code(P_PERM, PERMSET)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Permission set** je skupina pravic, ki jo skrbnik dodeli uporabniku. Uporabnik brez pravic nad vašimi objekti z njimi ne more delati.',
        '`Assignable = true` – permission set lahko dodelite uporabniku neposredno.',
        '`Permissions` – seznam pravic, ločenih z vejicami. Zadnji vnos se konča s podpičjem.',
        '`tabledata Bicycle = RIMD` – pravice nad podatki tabele: R (Read, branje), I (Insert, vstavljanje), M (Modify, spreminjanje), D (Delete, brisanje).',
        '`table Bicycle = X`, `page "Bicycle Card" = X` – pravica izvajanja (eXecute) objekta.',
        'Vnosi so razvrščeni po vrsti objekta (tabledata, table, page) in nato po abecedi. Tak vrstni red uporablja tudi ukaz `AL: Generate permission set containing current extension objects`, s katerim lahko seznam preverite.',
    ])
    g.p('Enum ne potrebuje pravic, saj ne vsebuje podatkov in ga ni mogoče zagnati. Kako permission set dodelite uporabniku in ga preizkusite, je opisano v Nalogi 7.4.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('1.3.8', 'Objavite aplikacijo in odprite strani')
    g.lead('Kaj naredite:', 'aplikacijo prvič objavite v Business Central in preverite, ali sta seznama dosegljiva preko iskalnika.')
    g.lead('Postopek:', '')
    g.numbered([
        'Pritisnite Ctrl+F5. VS Code aplikacijo prevede, jo objavi v okolje iz `launch.json` in odpre Business Central v brskalniku.',
        'V Business Central odprite iskalnik (Alt+Q) in vpišite `Rental Type List`. Odprite stran iz zadetkov.',
        'Na enak način odprite stran `Bicycle List`.',
    ])
    g.slika('1.3-a', 'Iskalnik Business Central z zadetkom Rental Type List')
    g.slika('1.3-b', 'Prazen seznam Rental Type List z akcijo New')
    g.lead('Preverjanje:', 'objava uspe brez napak, obe strani sta v iskalniku in se odpreta (seznama sta še prazna). Če objava javi napako zaradi enakih ID-jev ali imen objektov, preberite razdelek »Delo v skupnem okolju Business Central« v uvodu.')

    # ---- Naloga 1.4
    g.h2('Naloga 1.4:', 'Inicializacija podatkov')
    g.zahteve([
        'Za nadaljnje delo potrebujete testne podatke. Testne podatke vnesite preko prej izdelanih strani.',
        '- Vnesite vsaj 3 vrste koles (npr. CITY, MTB, ROAD)',
        '- vnesite vsaj 5 koles',
    ])

    g.h3('1.4.1', 'Vnesite vrste koles')
    g.lead('Kaj naredite:', 'preko strani Rental Type List vnesete tri vrste koles.')
    g.p('Vnesite naslednje podatke (vrednosti lahko spremenite, kode CITY, MTB in ROAD pa ohranite, ker jih uporabljajo tudi testni podatki kasnejših faz):', keep_next=True)
    g.table([
        ('Code', 'Description', 'Daily Rate', 'Max Rental Days', 'Deposit Amount', 'Requires Deposit'),
        ('CITY', 'City bike', '15', '14', '0', 'ne'),
        ('MTB', 'Mountain bike', '25', '7', '100', 'da'),
        ('ROAD', 'Road bike', '30', '7', '150', 'da'),
    ], [900, 1700, 1100, 1500, 1500, 1618])
    g.lead('Postopek:', '')
    g.numbered([
        'Odprite stran Rental Type List in izberite akcijo **New**. Odpre se kartica Rental Type Card.',
        'Vnesite Code in Description, v skupini Rental Info pa Daily Rate in Max Rental Days.',
        'V skupini Deposit Info najprej vnesite Deposit Amount in šele nato označite Requires Deposit.',
        'Kartico zaprite (puščica nazaj ali Esc). Zapis se shrani samodejno.',
        'Ponovite za ostali vrsti koles.',
    ])
    g.slika('1.4-a', 'Kartica Rental Type Card za vrsto MTB z vnesenim zneskom varščine')
    g.slika('1.4-b', 'Seznam Rental Type List s tremi vnesenimi vrstami koles')
    g.lead('Preverjanje:', 'na seznamu so tri vrste koles. Na novi kartici je Max Rental Days privzeto 1.')

    g.h3('1.4.2', 'Vnesite kolesa')
    g.lead('Kaj naredite:', 'preko strani Bicycle List vnesete pet koles. Datume vnesite v obliki, ki jo uporablja vaš Business Central (nastavitev Region v My Settings), npr. 01.03.2026 ali 3/1/2026.')
    g.table([
        ('No.', 'Rental Type Code', 'Purchase Date', 'Purchase Price', 'Current Location'),
        ('BIKE-001', 'CITY', '1. 3. 2026', '450', 'Main store'),
        ('BIKE-002', 'CITY', '1. 3. 2026', '450', 'Main store'),
        ('BIKE-003', 'MTB', '15. 3. 2026', '1200', 'Main store'),
        ('BIKE-004', 'MTB', '15. 3. 2026', '1200', 'Branch office'),
        ('BIKE-005', 'ROAD', '1. 4. 2026', '1800', 'Branch office'),
    ], [1300, 1700, 1700, 1700, 1918])
    g.lead('Postopek:', '')
    g.numbered([
        'Odprite stran Bicycle List in izberite akcijo **New**. Odpre se kartica Bicycle Card.',
        'Vnesite No.',
        'V polju Rental Type Code odprite izbiro (puščica ob polju) in izberite vrsto kolesa s seznama. Description se izpolni z opisom vrste kolesa, Status je Available.',
        'Vnesite Purchase Date, Purchase Price in Current Location. Description lahko po želji dopolnite (npr. City bike 1).',
        'Kartico zaprite in ponovite za ostala kolesa.',
    ])
    g.slika('1.4-c', 'Kartica Bicycle Card z odprtim seznamom za izbiro vrste kolesa')
    g.slika('1.4-d', 'Seznam Bicycle List s petimi kolesi')
    g.lead('Preverjanje:', 'na seznamu koles je pet koles s statusom Available in opisom vrste kolesa.')

    # ---- Naloga 1.5
    g.h2('Naloga 1.5:', 'Preizkus faze 1')
    g.zahteve([
        'Objavite aplikacijo in v Business Central preverite, ali faza 1 deluje, kot je zahtevano. Za vsak korak preverite, ali je rezultat pričakovan:',
        '- Preko iskalnika odprite Rental Type List in Bicycle List. Seznama sta samo za branje, akcija New pa odpre kartico za vnos novega zapisa. Iz seznama odprete kartico izbranega zapisa.',
        '- Na novi vrsti kolesa je Max Rental Days privzeto 1. Vnos negativne cene ali vrednosti Max Rental Days 0 mora javiti napako.',
        '- Označite Requires Deposit, ne da bi vnesli znesek varščine – sistem mora javiti napako. Vnesite znesek, nato ponovno označite polje. Ko polje odznačite, se mora znesek ponastaviti na 0.',
        '- Na kartici kolesa izberite vrsto kolesa preko lookup-a: opis se prenese, status je Available. Kolesa brez vrste kolesa ni mogoče shraniti, negativne nabavne cene ni mogoče vnesti.',
        '- Ročna nastavitev statusa Rented na kartici kolesa mora javiti napako, statusa Maintenance in Retired pa lahko nastavite.',
        '- Brisanje vrste kolesa, ki jo uporablja vsaj eno kolo, mora javiti napako.',
    ])
    g.p('Aplikacija je objavljena (Korak 1.3.8). Če ste po objavi spremenili kodo, jo ponovno objavite s Ctrl+F5. Vsak korak preizkusa ima postopek in pričakovan rezultat. Pri vsaki pričakovani napaki preverite tudi, da se podatki niso spremenili.')

    g.h3('1.5.1', 'Seznama in kartici')
    g.numbered([
        'Preko iskalnika odprite Rental Type List. Poskusite urediti vrednost v seznamu: polja niso urejljiva.',
        'Izberite akcijo New: odpre se prazna kartica Rental Type Card. Kartico zaprite brez vnosa.',
        'Kliknite kodo vrste kolesa (npr. CITY): odpre se njena kartica.',
        'Ponovite enako za Bicycle List in Bicycle Card.',
    ])
    g.lead('Pričakovan rezultat:', 'seznama sta samo za branje, akcija New odpre kartico za nov zapis, iz seznama se odpre kartica izbranega zapisa.')

    g.h3('1.5.2', 'Privzeto število dni in negativne vrednosti')
    g.numbered([
        'Na Rental Type List izberite New in vnesite Code `TEST`.',
        'Preverite vrednost Max Rental Days: je 1.',
        'V Daily Rate vnesite `-5`: Business Central javi napako, da vrednost ne sme biti manjša od 0. Vrednost se ne shrani.',
        'V Max Rental Days vnesite `0`: Business Central javi napako, da vrednost ne sme biti manjša od 1.',
        'Kartico zaprite. Zapis TEST obdržite za naslednji korak.',
    ])
    g.lead('Pričakovan rezultat:', 'privzeta vrednost Max Rental Days je 1, negativna cena in 0 dni se ne shranita.')

    g.h3('1.5.3', 'Varščina')
    g.numbered([
        'Odprite kartico vrste TEST. Deposit Amount je 0.',
        'Označite Requires Deposit: prikaže se napaka »Deposit Amount must be greater than 0 when a deposit is required. Enter the Deposit Amount before you select Requires Deposit.« Polje ostane neoznačeno.',
        'V Deposit Amount vnesite `50` in nato označite Requires Deposit: napake ni.',
        'Pri označenem Requires Deposit v Deposit Amount vnesite `0`: prikaže se ista napaka.',
        'Odznačite Requires Deposit: Deposit Amount se nastavi na 0.',
        'Vrsto TEST izbrišite (akcija Delete na kartici ali na seznamu). Ker je ne uporablja nobeno kolo, se izbriše.',
    ])
    g.slika('1.5-a', 'Napaka ob označitvi Requires Deposit brez zneska varščine')
    g.lead('Pričakovan rezultat:', 'varščina brez zneska ni mogoča, ob odznačitvi se znesek ponastavi na 0.')

    g.h3('1.5.4', 'Kartica kolesa')
    g.numbered([
        'Na Bicycle List izberite New in vnesite No. `BIKE-TEST`.',
        'Kartico zaprite, ne da bi vnesli Rental Type Code: Business Central javi napako, da mora imeti Rental Type Code vrednost. Kolo se ne shrani. Če se kartica po napaki zapre, jo ponovno odprite z akcijo New in znova vnesite No. `BIKE-TEST`.',
        'V Rental Type Code izberite vrsto CITY preko izbire (lookup): Description se nastavi na »City bike«, Status je Available.',
        'V Purchase Price vnesite `-100`: Business Central javi napako, da vrednost ne sme biti manjša od 0.',
        'Kartico zaprite. Kolo BIKE-TEST obdržite za naslednji korak.',
    ])
    g.lead('Pričakovan rezultat:', 'opis se prenese, status je privzeto Available, kolesa brez vrste in z negativno nabavno ceno ni mogoče shraniti.')

    g.h3('1.5.5', 'Status Rented')
    g.numbered([
        'Odprite kartico kolesa BIKE-TEST.',
        'V polju Status izberite Rented: prikaže se napaka »The status Rented of bicycle BIKE-TEST is managed by the rental process and cannot be changed manually.« Status ostane Available.',
        'Izberite Maintenance, nato Retired in nato Available: vse spremembe se shranijo brez napake.',
    ])
    g.slika('1.5-b', 'Napaka ob ročni nastavitvi statusa Rented na kartici kolesa')
    g.lead('Pričakovan rezultat:', 'statusa Rented ni mogoče nastaviti ročno, ostale statuse lahko uporabnik nastavi.')

    g.h3('1.5.6', 'Brisanje vrste kolesa v uporabi')
    g.numbered([
        'Na Rental Type List izberite vrstico CITY in izberite akcijo Delete (če je ne vidite, jo poiščite v meniju z več akcijami) ter potrdite brisanje.',
        'Prikaže se napaka »Rental type CITY cannot be deleted because it is currently used by bicycle BIKE-001.« Vrsta kolesa ostane na seznamu.',
        'Kolo BIKE-TEST izbrišite, saj ga v nadaljevanju ne potrebujete.',
    ])
    g.slika('1.5-c', 'Napaka ob brisanju vrste kolesa, ki jo uporablja kolo')
    g.lead('Pričakovan rezultat:', 'vrste kolesa, ki jo uporablja kolo, ni mogoče izbrisati.')

    g.h3plain('Povzetek faze 1')
    g.p('Ob koncu FAZE 1 ima projekt naslednje datoteke. Vsebina se mora ujemati z mapo `koda_po_fazah/faza1`:', keep_next=True)
    g.tree('''BSBikeRental/
├─ src/
│  ├─ Enums/BikeRental/BicycleStatus.Enum.al
│  ├─ Pages/
│  │  ├─ Bicycle/BicycleCard.Page.al
│  │  ├─ Bicycle/BicycleList.Page.al
│  │  └─ BikeRental/RentalType/
│  │     ├─ RentalTypeCard.Page.al
│  │     └─ RentalTypeList.Page.al
│  ├─ PermissionSets/BSBikeRental.PermissionSet.al
│  └─ Tables/BikeRental/
│     ├─ Bicycle.Table.al
│     └─ RentalType.Table.al
├─ .gitignore
└─ app.json''')
    g.p('V naslednjih fazah boste te objekte dopolnili:', keep_next=True)
    g.bullets([
        'FAZA 2 (Naloga 2.1): tabela Bicycle dobi trigger OnDelete, ki prepreči brisanje kolesa na odprti ali aktivni izposoji.',
        'FAZA 4 (Naloga 4.1): trigger OnDelete tabele Rental Type dobi še kontrolo cenika.',
        'FAZA 4 (Naloga 4.4, DODATNO): tabela Rental Type in kartica Rental Type Card dobita polje Rental Item No.',
        'FAZA 7 (Naloga 7.2): seznam Bicycle List dobi akcijo Import Bicycles.',
        'Vsaka faza: permission set dobi nove objekte.',
    ])

    # ------------------------------------------------------------------ FAZE 2–8 (vsaka v svojem modulu)
    import importlib
    for n in range(2, 9):
        importlib.import_module(f'faza{n}').faza(g)
    return g
