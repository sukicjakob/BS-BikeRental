# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 3 – Analitika."""
from faze import STANJE, Koda, rm, rm_block, rm_lines, rm_label, rm_actions, permset

S = STANJE[2]   # stanje ob začetku faze
E = STANJE[3]   # stanje ob koncu faze (cilj)

P_Q = 'src/Queries/RentalAnalysis.Query.al'
P_R = 'src/Reports/RentalReport.Report.al'
P_LIST = 'src/Pages/BikeRental/RentalList.Page.al'
P_PS = 'src/PermissionSets/BSBikeRental.PermissionSet.al'

# ---- query: najprej Customer in Rental Header, nato Rental Line in Bicycle
Q_2 = E[P_Q]
Q_1 = rm_block(Q_2, 'dataitem(RentalLine; "Rental Line")')

# ---- report: postopoma, nazaj iz končnega stanja
R_6 = E[P_R]
# brez lastnosti postavitev
R_5 = rm_lines(R_6, "DefaultLayout = Word;", "WordLayout = 'src/Layouts/RentalReport.docx';",
               "RDLCLayout = 'src/Layouts/RentalReport.rdl';")
# brez skupnega zneska stranke
R_4 = rm_block(R_5, 'column(CustomerTotalAmount; CustomerTotal)')
R_4 = rm_block(R_4, 'trigger OnPreDataItem()')
R_4 = rm_block(R_4, 'trigger OnAfterGetRecord()')
R_4 = rm(R_4, '''
    var
        RentalHeaderForTotal: Record "Rental Header";
        CustomerTotal: Decimal;''')
# brez stolpcev za glavo poročila (ime podjetja, datum izpisa)
R_3 = rm_block(R_4, 'column(ReportCompanyName; CompanyName())')
R_3 = rm_block(R_3, 'column(PrintDate;')
# brez filtrov in PrintOnlyIfDetail
R_2 = rm(R_3, '''            PrintOnlyIfDetail = true;
            RequestFilterFields = "No.";

''')
R_2 = rm(R_2, '''                DataItemTableView = sorting("No.") where(Status = filter(Active | Returned));
                RequestFilterFields = "No.", Status, "Rental Date";
                PrintOnlyIfDetail = true;
''')
# brez vrstic izposoje
R_1 = rm_block(R_2, 'dataitem(RentalLine; "Rental Line")')

PS_1 = permset(E[P_PS], 'report "Rental Report" = X')


def faza(g):
    k = Koda(3)
    g.h1('FAZA 3 – Analitika')
    g.p('V tej fazi pripravite pregled nad podatki o izposojah in omogočite osnovno analitiko ter izpis podatkov.')
    g.p('Spoznali boste dva nova tipa objektov: **query** (poizvedba, ki združi podatke več tabel) in **report** (poročilo za tisk). Poročilo dobi dve postavitvi, Word in RDLC, ki ju ne pišete v AL, ampak oblikujete v Wordu oziroma v urejevalniku poročil.')

    # ------------------------------------------------------------------ Naloga 3.1
    g.h2('Naloga 3.1:', 'Query za analizo izposoj')
    g.zahteve([
        'Podjetje želi imeti pregled nad aktivnimi izposojami ter osnovnimi podatki o prihodkih.',
        'Ustvariti je potrebno Query objekt, ki bo združeval podatke iz tabel Rental Header, Rental Line, Bicycle in Customer.',
        'Query naj omogoča prikaz naslednjih podatkov:',
        '- številka izposoje (Rental No.)',
        '- stranka (Customer No. in Customer Name)',
        '- status izposoje (Rental Status)',
        '- datum izposoje (Rental Date)',
        '- kolo (Bicycle No. in Bicycle Description)',
        '- število dni izposoje (Rental Days)',
        '- znesek (Line Amount)',
        'Pri implementaciji upoštevajte:',
        '- Pravilno povezovanje tabel med seboj (customer → header → line → bicycle). Prikažite samo zapise, ki imajo povezane podatke na vseh nivojih (InnerJoin).',
        '- Prikažite samo aktivne izposoje (Status = Active).',
        '- Omogočite prikaz zneska vrstice (Line Amount).',
        '- Poskrbite, da so podatki smiselno poimenovani.',
        '- Upoštevajte samo vrstice tipa Rental (vrstice korekcij iz Naloge 6.4 se v analizo ne vštevajo).',
        '- Podatke razvrstite po stranki in številki izposoje.',
        '- Query naj bo dosegljiv preko iskalnika (UsageCategory = ReportsAndAnalysis).',
    ])
    g.p('Query zgradite v dveh korakih: najprej povezavo stranka → glava izposoje, nato še vrstico izposoje in kolo. Zahteve »upoštevajte samo vrstice tipa Rental« v tej fazi še ne morete izvesti, ker polje Line Type na vrstici izposoje nastane šele v Nalogi 6.4. Filter na tipu vrstice zato queryju dodate v Nalogi 6.4, ko polje obstaja. Do takrat so vse vrstice izposoje vrstice tipa Rental, zato je rezultat enak.')

    g.h3('3.1.1', 'Ustvarite query s stranko in glavo izposoje')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Queries/RentalAnalysis.Query.al` s queryjem Rental Analysis, ki poveže stranke z njihovimi aktivnimi izposojami.')
    g.lead('Zakaj:', 'query je objekt, ki z enim branjem iz baze združi podatke več tabel (podobno kot SQL stavek SELECT z JOIN). Za pregled aktivnih izposoj potrebujete podatke stranke, glave izposoje, vrstice izposoje in kolesa. Začnete z zgornjima nivojema.')
    k.code(g, P_Q, Q_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`query 50100 "Rental Analysis"` – objekt queryja. Queryji imajo svoje zaporedje ID-jev, zato ID 50100 ne trči s tabelo ali stranjo 50100.',
        '`Caption = \'Active Rentals Analysis\'` – napis, pod katerim uporabnik query najde v iskalniku in ki se prikaže kot naslov strani z rezultati.',
        '`QueryType = Normal` – običajen query za branje in prikaz podatkov. Drug tip je `API` (query kot spletna storitev), ki ga v tem vodniku ne uporabljate.',
        '`UsageCategory = ReportsAndAnalysis` – query se pojavi v iskalniku (Alt+Q) v skupini poročil in analiz. Query lastnosti ApplicationArea nima, zato je v iskalniku viden že z UsageCategory (izjema od pravila iz Koraka 1.3.2).',
        '`OrderBy = ascending(CustomerNo), ascending(RentalNo)` – razvrstitev rezultata: najprej po stolpcu CustomerNo, znotraj stranke po RentalNo. Navedete imena stolpcev queryja (ne polj tabele), zato morata stolpca obstajati.',
        '`elements` – vsebina queryja: gnezdeni dataitemi in njihovi stolpci.',
        '`dataitem(CustomerData; Customer)` – **dataitem** je tabela, iz katere query bere: ime dataitema in tabela. Tabela Customer je standardna tabela Business Central. Ime `CustomerData` se razlikuje od imena tabele, da je v kodi jasno, kdaj mislite na dataitem.',
        '`column(CustomerNo; "No.")` – **stolpec** rezultata: ime stolpca in polje tabele. `Caption` stolpca je napis v rezultatu. Imena in napisi stolpcev (Customer No., Rental No., Rental Status …) izpolnijo zahtevo »podatki naj bodo smiselno poimenovani«.',
        'Gnezden dataitem (`RentalHeader` znotraj `CustomerData`) pomeni povezavo dveh tabel. `DataItemLink = "Customer No." = CustomerData."No."` pove, katero polje glave izposoje se ujema s katerim poljem stranke: levo je polje tabele trenutnega dataitema, desno polje nadrejenega dataitema (z imenom dataitema).',
        '`SqlJoinType = InnerJoin` – v rezultatu so samo stranke, ki imajo vsaj eno izposojo, in samo izposoje, ki imajo stranko. Privzeta vrednost `LeftOuterJoin` bi prikazala tudi stranke brez izposoj (s praznimi stolpci izposoje).',
        '`DataItemTableFilter = Status = const(Active)` – stalni filter dataitema: query bere samo aktivne izposoje. Uporabnik ga v rezultatu ne more odstraniti.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.')

    g.h3('3.1.2', 'Dodajte vrstico izposoje in kolo')
    g.lead('Kaj naredite:', 'znotraj dataitema RentalHeader dodate dataitem RentalLine (vrstica izposoje), znotraj njega pa dataitem BicycleData (kolo).')
    g.lead('Zakaj:', 'število dni in znesek sta na vrstici izposoje, opis kolesa pa v tabeli Bicycle. Povezava gre po vrsti customer → header → line → bicycle, kot zahteva naloga.')
    k.code(g, P_Q, Q_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`DataItemLink = "Rental No." = RentalHeader."No."` – vrstica izposoje pripada glavi, katere številka je v polju Rental No. vrstice.',
        '`DataItemLink = "No." = RentalLine."Bicycle No."` – kolo je povezano z vrstico prek številke kolesa.',
        'Na obeh nivojih je `SqlJoinType = InnerJoin`, zato query prikaže samo izposoje z vrsticami in samo vrstice z obstoječim kolesom (»samo zapisi, ki imajo povezane podatke na vseh nivojih«).',
        'Vsaka vrstica rezultata je ena vrstica izposoje, skupaj s podatki stranke, glave izposoje in kolesa. Izposoja z dvema kolesoma je v rezultatu dvakrat.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.1.3', 'Dodajte query v permission set')
    g.lead('Kaj naredite:', 'v permission set dodate pravico za izvajanje queryja.')
    g.lead('Zakaj:', 'permission set mora pokrivati vse objekte rešitve. Query je zadnji nov objekt te naloge.')
    k.code(g, P_PS, permset(E[P_PS], 'report "Rental Report" = X'))
    g.lead('Razlaga:', '')
    g.bullets([
        '`query "Rental Analysis" = X` – pravica izvajanja queryja. Vnosi tipa query so na koncu seznama, za vnosi tipa page. Ker je to zdaj zadnji vnos, se konča s podpičjem, prejšnji vnos pa dobi vejico.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.1.4', 'Objavite aplikacijo in odprite query')
    g.lead('Kaj naredite:', 'aplikacijo objavite in query odprete iz iskalnika.')
    g.lead('Postopek:', '')
    g.numbered([
        'Objavite aplikacijo (Ctrl+F5).',
        'V Business Central odprite iskalnik (Alt+Q) in vpišite `Active Rentals Analysis`. Zadetek je v skupini poročil in analiz (Reports and Analysis). Odprite ga.',
        'Odpre se stran z rezultati queryja v obliki seznama, samo za branje. Stolpci so Customer No., Customer Name, Rental No., Rental Status, Rental Date, Rental Days, Line Amount, Bicycle No. in Bicycle Description.',
    ])
    g.slika('3.1-a', 'Iskalnik Business Central z zadetkom Active Rentals Analysis')
    g.slika('3.1-b', 'Rezultat queryja Active Rentals Analysis')
    g.lead('Preverjanje:', 'query je v iskalniku in se odpre. Če imate iz preizkusa FAZE 2 aktivne izposoje, so v rezultatu njihove vrstice, sicer je rezultat prazen. Vsebino natančno preverite v Nalogi 3.4.')

    # ------------------------------------------------------------------ Naloga 3.2
    g.h2('Naloga 3.2:', 'Izpis (Report) izposoj')
    g.zahteve([
        'Podjetje želi imeti enostaven izpis izposoj po strankah. Ustvariti je potrebno osnovni izpis, ki bo omogočal izpis podatkov o izposojah v obliki poročila, primerni za tisk. Poročilo naj temelji na podatkih iz izposoj in naj bo oblikovano kot pregleden poslovni izpis na formatu A4.',
        'Poročilo naj omogoča pregled:',
        '- katere izposoje je imela posamezna stranka,',
        '- katera kolesa so bila izposojena,',
        '- koliko dni je trajala posamezna izposoja,',
        '- kolikšen je znesek posamezne vrstice,',
        '- kolikšen je skupni znesek izposoj za posamezno stranko.',
        'Poročilo mora vsebovati:',
        'Na nivoju stranke:',
        '- Customer No.',
        '- Customer Name',
        'Na nivoju izposoje:',
        '- Rental No.',
        '- Rental Date',
        '- Expected Return Date',
        '- Actual Return Date',
        '- Status',
        'Na nivoju vrstice:',
        '- Bicycle No.',
        '- Description',
        '- Rental Days',
        '- Daily Rate',
        '- Line Amount',
        'Podatki naj bodo organizirani po naslednjem vrstnem redu: Customer → Rental Header → Rental Line.',
        'Pri implementaciji upoštevajte:',
        '- izpišejo naj se samo izposoje s statusom Active ali Returned (odprte in preklicane izposoje se ne izpišejo),',
        '- stranke brez izposoj in izposoje brez vrstic naj se ne izpišejo,',
        '- na zahtevni strani (request page) omogočite filtriranje po stranki ter po številki, statusu in datumu izposoje,',
        '- na nivoju vrstice se izpišejo vse vrstice izposoje, tudi korekcije iz Naloge 6.4,',
        '- skupni znesek stranke izračunajte kot vsoto polja Total Amount izpisanih izposoj stranke (upoštevati mora enake filtre kot izpis),',
        '- datume v poročilu prikažite v obliki dd.mm.llll.',
        "**Namig:** prazne stranke in izposoje izločite z lastnostjo PrintOnlyIfDetail na dataitemu, datum pa oblikujete s funkcijo Format (npr. Format(Datum, 0, '<Day,2>.<Month,2>.<Year4>')).",
        'DODATNO: Po želji lahko prikažete tudi:',
        '- skupni znesek vseh izpisanih izposoj.',
        'Izgled poročila (osnovne smernice):',
        'Poročilo naj bo zasnovano kot poslovni izpis na A4 pokončnem formatu. Za oblikovanje poročila uporabite Word layout. Poskrbite za pregledno strukturo (tabele, naslovi). Poročilo mora biti čitljivo in primerno za tisk.',
        'Na vrhu naj bodo:',
        '- naslov poročila (Pregled izposoj po strankah, velikost pisave: 18 pt, krepko, poravnano levo)',
        '- datum izpisa (današnji datum, leva poravnava)',
        '- ime podjetja',
        'Za vsako stranko izpišite številko in ime stranke, za vsako njeno izposojo pa glavo izposoje (številka izposoje, datum izposoje, predvideni in dejanski datum vrnitve, status). Pod glavo izposoje prikažite vrstice v obliki tabele s sledečimi stolpci:',
        '- Kolo',
        '- Opis',
        '- Dni',
        '- Cena/dan',
        '- Znesek',
        '- Na koncu vsake stranke prikažite skupni znesek izposoj',
        'Da bo uporabnik lahko enostavno dostopal do poročila, je potrebno omogočiti dostop do izpisa iz uporabniškega vmesnika. Na strani Rental List dodajte akcijo, ki bo imela povezavo do narejenega poročila.',
        'RDLC layout poročila',
        'Da spoznate razliko med Word in RDLC layoutom poročila, naj ima podjetje tudi možnost izpisa poročila v RDLC obliki. Vaša naloga je, da za obstoječi izpis (Naloga 3.2) pripravite še RDLC layout. Privzeta postavitev poročila naj ostane Word. RDLC postavitev je obvezen del naloge in se preveri v Preizkusu faze 3.',
    ])
    g.p('V tej nalogi napišete objekt poročila v AL: v petih korakih zgradite dataset (podatke, ki jih poročilo pripravi), filtre, stolpce za glavo poročila in izračun skupnega zneska stranke, nato dodate akcijo na seznam izposoj in dopolnite permission set. Videz poročila (naslov, tabele, A4) ni del kode AL, ampak postavitve. Obe postavitvi, Word in RDLC, izdelate v Nalogi 3.3.')
    g.p('Alineje DODATNO (skupni znesek vseh izpisanih izposoj) referenčna rešitev ne vsebuje, zato je vodnik ne izvede. Če jo želite izvesti sami, jo lahko dodate v postavitev RDLC (vsota zneskov v nogi tabele), vendar se vaša postavitev nato razlikuje od referenčne.')

    g.h3('3.2.1', 'Ustvarite poročilo s stranko in glavo izposoje')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Reports/RentalReport.Report.al' + '` s poročilom Rental Report. Dataset ima za zdaj dva nivoja: stranko in njene izposoje.')
    g.lead('Zakaj:', 'poročilo bere podatke po vrstnem redu Customer → Rental Header → Rental Line. Začnete z zgornjima nivojema in stolpci, ki jih zahteva naloga.')
    k.code(g, P_R, R_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Report** (poročilo) je objekt, ki prebere podatke in jih pripravi za izpis, predogled ali izvoz. Poročilo ima dva dela: **dataset** (katere podatke prebere, napišete ga v AL) in **postavitev** (layout, kako so podatki prikazani; Naloga 3.3).',
        '`ApplicationArea = All` in `UsageCategory = ReportsAndAnalysis` – poročilo se pojavi v iskalniku, tako kot query.',
        '`dataset` – seznam dataitemov. Vsak `dataitem(ime; tabela)` prebere zapise tabele, za vsak zapis pa prebere še zapise gnezdenih dataitemov. Za vsako stranko tako poročilo prebere njene izposoje.',
        '`DataItemLink = "Customer No." = field("No.")` – povezava z nadrejenim dataitemom. Pri poročilu je desna stran zapisana s `field(...)` in pomeni polje nadrejenega dataitema (stranke); pri queryju ste navedli ime dataitema.',
        '`column(CustomerNo; "No.")` – stolpec dataseta. Postavitev lahko prikaže samo vrednosti, ki so v stolpcih. Stolpec ima ime (uporabite ga v postavitvi) in izraz. `Caption` stolpca ni obvezen; v referenčni rešitvi ga ima samo stolpec RentalNo, na izpis pa ne vpliva, ker so glave v postavitvah vpisane kot fiksno besedilo.',
        "`Format(\"Rental Date\", 0, '<Day,2>.<Month,2>.<Year4>')` – v stolpcu je lahko tudi izraz. Funkcija `Format` pretvori vrednost v besedilo: drugi parameter (0) pomeni brez omejitve dolžine, tretji je maska oblike. `<Day,2>` je dan z dvema števkama, `<Month,2>` mesec z dvema števkama, `<Year4>` leto s štirimi. Datum 1. 9. 2026 se izpiše kot `01.09.2026` ne glede na jezikovne nastavitve uporabnika (zahteva dd.mm.llll). Prazen datum (npr. Actual Return Date aktivne izposoje) se izpiše kot prazno besedilo.",
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak. Poročilo še nima postavitve, zato ga še ne zaganjate.')

    g.h3('3.2.2', 'Dodajte vrstice izposoje')
    g.lead('Kaj naredite:', 'znotraj dataitema RentalHeader dodate dataitem RentalLine s stolpci vrstice izposoje.')
    g.lead('Zakaj:', 'na nivoju vrstice naloga zahteva številko in opis kolesa, število dni, ceno na dan in znesek. Izpišejo se vse vrstice izposoje, zato dataitem nima filtra.')
    k.code(g, P_R, R_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`DataItemLink = "Rental No." = field("No.")` – vrstice izposoje, katerih Rental No. je enak številki trenutne glave izposoje.',
        'Polje Description je zapisano z narekovaji (`"Description"`), čeprav niso obvezni. Oba zapisa sta enakovredna (Korak 1.3.4).',
        'Dataitem nima filtra na tipu vrstice. Ko v Nalogi 6.4 dodate korekcije, se bodo izpisale tudi te (zahteva »na nivoju vrstice se izpišejo vse vrstice izposoje«).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.2.3', 'Dodajte filtre in izločite prazne stranke in izposoje')
    g.lead('Kaj naredite:', 'dataitemoma CustomerData in RentalHeader dodate filtre za zahtevno stran, stalni filter na statusu izposoje in lastnost PrintOnlyIfDetail.')
    g.lead('Zakaj:', 'izpišejo se samo aktivne in vrnjene izposoje, stranke brez izposoj in izposoje brez vrstic se ne izpišejo (namig iz naloge), uporabnik pa lahko filtrira po stranki ter po številki, statusu in datumu izposoje.')
    k.code(g, P_R, R_3)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Zahtevna stran** (request page) je okno, ki se odpre ob zagonu poročila. Na njej uporabnik nastavi filtre in izbere, ali poročilo natisne, predogleda ali pošlje.',
        '`RequestFilterFields = "No."` – na zahtevni strani se za dataitem prikaže zavihek (pri strankah Customer) s poljem No. za filter. Uporabnik lahko doda filtre še na druga polja. Za to ne potrebujete posebne strani v kodi: Business Central zavihke ustvari sam iz dataitemov.',
        '`RequestFilterFields = "No.", Status, "Rental Date"` – na zavihku Rental Header so polja za filter po številki, statusu in datumu izposoje.',
        '`DataItemTableView = sorting("No.") where(Status = filter(Active | Returned))` – stalni pogled dataitema: `sorting("No.")` razvrsti izposoje po številki, `where(...)` pa je filter, ki ga uporabnik na zahtevni strani ne vidi in ga ne more odstraniti. `filter(Active | Returned)` pomeni Active ali Returned (znak `|` je »ali« v filtru). Če uporabnik filtrira po statusu, velja njegov filter skupaj s tem: filter Open zato ne vrne ničesar.',
        '`PrintOnlyIfDetail = true` – zapis dataitema se izpiše samo, če ima gnezdeni dataitem vsaj en zapis. Na strankah izloči stranke brez (izpisanih) izposoj, na izposojah pa izposoje brez vrstic.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.2.4', 'Dodajte ime podjetja in datum izpisa')
    g.lead('Kaj naredite:', 'dataitemu CustomerData dodate stolpca ReportCompanyName in PrintDate.')
    g.lead('Zakaj:', 'na vrhu poročila morata biti ime podjetja in datum izpisa. Postavitev lahko prikaže samo vrednosti iz stolpcev dataseta, zato ju dodate kot stolpca.')
    k.code(g, P_R, R_4)
    g.lead('Razlaga:', '')
    g.bullets([
        '`CompanyName()` – vrne ime podjetja, v katerem uporabnik dela (npr. CRONUS International Ltd.).',
        '`Today()` – vrne današnji sistemski datum računalnika. Ni enak delovnemu datumu (`WorkDate`), ki ga uporabnik lahko spremeni. Datum izpisa je dejanski datum, zato `Today()`. Oblikovan je z enako masko kot ostali datumi.',
        'Stolpca imata za vsako stranko enako vrednost. Na dataitemu CustomerData sta zato, ker mora biti vsak stolpec na nekem dataitemu. Postavitev ju prikaže samo enkrat, na vrhu poročila (Naloga 3.3).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.2.5', 'Izračunajte skupni znesek stranke')
    g.lead('Kaj naredite:', 'dodate stolpec CustomerTotalAmount, dva triggerja na dataitemu CustomerData in dve globalni spremenljivki poročila.')
    g.lead('Zakaj:', 'skupni znesek stranke je vsota polja Total Amount izpisanih izposoj stranke. Upoštevati mora enake filtre kot izpis: statusa Active in Returned ter filtre, ki jih uporabnik nastavi na zavihku Rental Header zahtevne strani. Ker se stranka izpiše pred svojimi izposojami, znesek izračunate vnaprej, z ločeno spremenljivko za glave izposoj.')
    k.code(g, P_R, R_5)
    g.lead('Razlaga:', '')
    g.bullets([
        '`var` na koncu poročila – **globalne spremenljivke poročila**. Vidi jih vsa koda poročila, vrednost spremenljivke pa lahko prikažete v stolpcu: `column(CustomerTotalAmount; CustomerTotal)`.',
        '`trigger OnPreDataItem()` – izvede se enkrat, preden dataitem prebere prvi zapis. Na dataitemu CustomerData se torej izvede enkrat na začetku poročila.',
        '`trigger OnAfterGetRecord()` – izvede se za vsak prebrani zapis dataitema, preden se izpišejo njegovi stolpci in gnezdeni dataitemi. Tu za vsako stranko izračunate njen znesek.',
        '`RentalHeaderForTotal.CopyFilters(RentalHeader)` – prepiše vse filtre z dataitema RentalHeader na spremenljivko. V OnPreDataItem dataitema CustomerData so na RentalHeader nastavljeni filtri, ki jih je uporabnik vnesel na zavihku Rental Header zahtevne strani. Povezava s stranko (DataItemLink) se doda šele pozneje, zato jo nastavite sami v OnAfterGetRecord.',
        '`FilterGroup(10)` … `FilterGroup(0)` – **skupine filtrov**. Zapis ima več skupin filtrov; filtri iz različnih skupin veljajo hkrati (in), filter v isti skupini in na istem polju pa prejšnjega zamenja. Uporabnikovi filtri so v skupini 0. Statusni filter (Active ali Returned, enak kot v DataItemTableView) zato nastavite v ločeni skupini 10, da ne prepiše uporabnikovega filtra na statusu. Nato se vrnete v privzeto skupino 0.',
        "`SetFilter(Status, '%1|%2', …Status::Active, …Status::Returned)` – filter z dvema vrednostma: `%1` in `%2` se zamenjata z vrednostma, `|` pomeni »ali«.",
        '`SetAutoCalcFields("Total Amount")` – FlowField Total Amount se samodejno izračuna ob vsakem branju zapisa (FindSet, Next). Brez tega bi bil v zanki 0 oz. bi morali za vsak zapis poklicati CalcFields.',
        '`Clear(CustomerTotal)` – nastavi spremenljivko na privzeto vrednost (pri Decimal 0), da se znesek prejšnje stranke ne prenese na naslednjo.',
        '`RentalHeaderForTotal.SetRange("Customer No.", "No.")` – izposoje trenutne stranke. `"No."` je polje stranke, ki jo dataitem CustomerData pravkar obdeluje.',
        '`CustomerTotal += …` – operator `+=` prišteje vrednost k spremenljivki (enako kot `CustomerTotal := CustomerTotal + …`).',
    ])
    g.p('Prvi del bloka doda stolpec CustomerTotalAmount za stolpcem CustomerName: rumene vrstice vpišite takoj za vrstico `column(CustomerName; Name)`. Rezultat je stolpec CustomerName z zavitima oklepajema, prazna vrstica in nov stolpec CustomerTotalAmount z zavitima oklepajema. Drugi del doda triggerja za zaključkom dataitema RentalHeader, tretji pa razdelek `var` za zaključkom razdelka `dataset`.')
    g.p('Zanka sešteje Total Amount vseh izposoj stranke, ki ustrezajo istim filtrom kot izpisane izposoje. Izposoje brez vrstic imajo Total Amount 0, zato ne vplivajo na vsoto, čeprav se ne izpišejo.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.2.6', 'Dodajte akcijo Rental Report na Rental List')
    g.lead('Kaj naredite:', 'seznamu izposoj (Rental List) dodate akcijo, ki zažene poročilo, in jo prikažete v kategoriji Report vrstice z akcijami.')
    g.lead('Zakaj:', 'zahteva naloge: uporabnik naj do izpisa dostopa iz uporabniškega vmesnika, z akcijo na strani Rental List.')
    k.code(g, P_LIST, E[P_LIST])
    g.lead('Razlaga:', '')
    g.bullets([
        '`RunObject = report "Rental Report"` – akcija zažene objekt brez kode: ob kliku se odpre zahtevna stran poročila. Trigger OnAction zato ni potreben. Na enak način lahko akcija odpre stran (`RunObject = page …`).',
        '`Image = Report` – ikona akcije.',
        '`group(Category_Report)` v `area(Promoted)` – standardna kategorija **Report** v vrstici z akcijami (podobno kot `Category_Process` na kartici izposoje v FAZI 2). Business Central prepozna imena `Category_New`, `Category_Process`, `Category_Report` in podobna, `Caption` pa določa napis kategorije.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak. Akcijo preizkusite, ko ima poročilo postavitvi (Korak 3.3.5).')

    g.h3('3.2.7', 'Dodajte poročilo v permission set')
    g.lead('Kaj naredite:', 'v permission set dodate pravico za izvajanje poročila.')
    g.lead('Zakaj:', 'poročilo je zadnji nov objekt FAZE 3.')
    k.code(g, P_PS, E[P_PS])
    g.lead('Razlaga:', '')
    g.bullets([
        '`report "Rental Report" = X` – pravica izvajanja poročila. Vnosi tipa report so za vnosi tipa table in pred vnosi tipa codeunit (enak vrstni red uporablja ukaz `AL: Generate permission set containing current extension objects`).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ------------------------------------------------------------------ Naloga 3.3
    g.h2('Naloga 3.3:', 'Postavitvi poročila (Word in RDLC)')
    g.zahteve([
        'Postavitev (layout) določa, kako so podatki iz dataseta poročila prikazani na izpisu. Poročilo ima lahko več postavitev, ena od njih je privzeta. Pri izdelavi postavitev iz Naloge 3.2 sledite tem korakom:',
        '- V objektu poročila določite datoteki postavitev (npr. v mapi src/Layouts) in privzeto postavitev Word. Uporabite lahko lastnosti poročila (WordLayout, RDLCLayout, DefaultLayout) ali sekcijo rendering.',
        '- Prevedite projekt (npr. ukaz AL: Package). Če datoteka postavitve še ne obstaja, jo prevajalnik ustvari sam. Vsebuje dataset poročila (vse stolpce iz dataitemov), oblikovanja pa še ne.',
        '- Word postavitev odprite v programu Word in vklopite zavihek Developer (File → Options → Customize Ribbon). Odprite XML Mapping Pane in v njem izberite XML del poročila (urn:microsoft-dynamics-nav/reports/…). Stolpce dataseta vstavljajte v dokument kot Content Control (desni klik na stolpec → Insert Content Control → Plain Text).',
        '- Za podatke, ki se ponavljajo (stranke, izposoje, vrstice), uporabite ponavljajoče sekcije: označite del dokumenta (npr. vrstico tabele) in na ustreznem dataitemu v XML Mapping Pane izberite Insert Content Control → Repeating. Ponavljajoče sekcije morajo biti gnezdene v enakem vrstnem redu kot dataitemi (Customer → Rental Header → Rental Line).',
        '- Naslov, glave stolpcev in druga fiksna besedila vpišite neposredno v dokument. Ko na poročilo dodate nov stolpec, projekt ponovno prevedite, da se dataset v datotekah postavitev posodobi.',
        '- RDLC postavitev uredite z orodjem Microsoft Report Builder ali z razširitvijo za urejanje RDLC v Visual Studio Code. Vstavite tabelo (Tablix) nad datasetom DataSet_Result in dodajte skupine vrstic po stranki in po izposoji. Skupni znesek stranke prikažite v nogi skupine stranke (npr. z izrazom Sum).',
        '- Po objavi poročilo zaženite z akcijo na Rental List. Na strani Report Layouts lahko poročilo zaženete tudi z drugo postavitvijo (akcija Run Report). Preverite, da delujeta obe postavitvi in da ostane privzeta Word.',
    ])
    g.p('Postavitvi nista koda, ki jo vpišete: datoteki `src/Layouts/RentalReport.docx` (Word) in `src/Layouts/RentalReport.rdl` (RDLC) ob prevajanju ustvari prevajalnik, oblikujete pa ju v Wordu oziroma v urejevalniku RDLC. V Koraku 3.3.1 v poročilo vpišete tri lastnosti, v Korakih 3.3.2 in 3.3.3 postavitvi oblikujete sami, v Koraku 3.3.4 pa ju zamenjate z dokončanima postavitvama referenčne rešitve, da bo vaš projekt enak referenčnemu. Uporabili boste lastnosti poročila (ne sekcije rendering).')

    g.h3('3.3.1', 'Določite datoteki postavitev in privzeto postavitev')
    g.lead('Kaj naredite:', 'poročilu dodate lastnosti DefaultLayout, WordLayout in RDLCLayout ter projekt prevedete. Prevajalnik ob tem ustvari obe datoteki postavitev.')
    g.lead('Zakaj:', 'poročilo brez postavitve ne more ničesar izpisati. Lastnosti povedo, kje sta datoteki postavitev in katera je privzeta.')
    k.code(g, P_R, R_6)
    g.lead('Razlaga:', '')
    g.bullets([
        '`DefaultLayout = Word` – privzeta postavitev je Word (zahteva naloge). Uporabnik lahko na strani Report Layouts zažene poročilo tudi z drugo postavitvijo.',
        "`WordLayout = 'src/Layouts/RentalReport.docx'` – pot do datoteke Word postavitve, relativno na koren projekta. Datoteka je dokument Word (.docx) z vgrajenim opisom dataseta.",
        "`RDLCLayout = 'src/Layouts/RentalReport.rdl'` – pot do datoteke RDLC postavitve (.rdl). RDLC (Report Definition Language Client-side) je zapis XML, enak kot pri poročilih SQL Server Reporting Services. Postavitev je natančneje nadzorovana (položaj in velikost vsakega polja, izrazi, seštevki), ureja pa se v posebnem urejevalniku.",
    ])
    g.lead('Postopek:', '')
    g.numbered([
        'Vpišite lastnosti in datoteko shranite.',
        'Prevedite projekt (Ctrl+Shift+B). Ker datoteki postavitev še ne obstajata, ju prevajalnik ustvari: v Raziskovalcu se pojavi mapa `src/Layouts` z datotekama `RentalReport.docx` in `RentalReport.rdl`.',
    ])
    g.p('Ustvarjeni datoteki vsebujeta samo dataset poročila (vse stolpce vseh dataitemov), oblikovanja pa še ne: Word dokument je prazen, RDLC postavitev ima opis dataseta `DataSet_Result` in prazno telo poročila. Prevajalnik obstoječe datoteke postavitve ne prepiše. Če pozneje spremenite dataset (dodate stolpec), ob naslednjem prevajanju v njej posodobi samo opis dataseta, vaše oblikovanje pa ostane. Ime datoteke mora ostati natanko tako, kot je zapisano v lastnosti, sicer prevajalnik ustvari novo, prazno datoteko.', keep_next=False)
    g.slika('3.3-a', 'Raziskovalec v VS Code z mapo src/Layouts in datotekama RentalReport.docx in RentalReport.rdl')
    g.lead('Preverjanje:', 'v oknu Problems ni napak, v mapi `src/Layouts` sta datoteki `RentalReport.docx` in `RentalReport.rdl`.')

    g.h3('3.3.2', 'Oblikujte postavitev Word')
    g.lead('Kaj naredite:', 'v Wordu oblikujete postavitev `src/Layouts/RentalReport.docx` po zahtevah za videz iz Naloge 3.2.')
    g.lead('Zakaj:', 'Word postavitev je privzeta. Uporabnik jo lahko pozneje sam prilagodi v Wordu, brez spreminjanja kode.')
    g.pomembno([
        'Med prevajanjem in objavo datoteka `RentalReport.docx` ne sme biti odprta v Wordu, sicer je prevajalnik ne more prebrati in prevajanje javi napako. Preden prevedete ali objavite, dokument shranite in zaprite.',
    ])
    g.lead('Postopek:', '')
    g.numbered([
        'V Raziskovalcu VS Code z desnim klikom na `RentalReport.docx` izberite **Reveal in File Explorer** in datoteko odprite v Wordu.',
        'Vklopite zavihek **Developer**: File → Options → Customize Ribbon, na desni označite **Developer** in potrdite z OK.',
        'Na zavihku **Layout** nastavite Size **A4** in Orientation **Portrait**.',
        'Vpišite fiksna besedila: naslov `Pregled izposoj po strankah` (18 pt, krepko, poravnano levo), pod njim vrstici `Podjetje: ` in `Datum izpisa: ` (leva poravnava).',
        'Pod njima pripravite del za stranko: odstavek `Stranka: `, odstavek za glavo izposoje (`Izposoja: `, `Datum: `, `Predvidena vrnitev: `, `Dejanska vrnitev: `, `Status: `), tabelo s petimi stolpci z glavo `Kolo`, `Opis`, `Dni`, `Cena/dan`, `Znesek` in eno prazno vrstico pod glavo ter za tabelo odstavek `Skupaj za stranko: `.',
        'Na zavihku Developer izberite **XML Mapping Pane**. V spustnem seznamu Custom XML Part izberite del `urn:microsoft-dynamics-nav/reports/Rental_Report/50100/`. Prikaže se drevo dataseta: CustomerData s stolpci in gnezdenim RentalHeader, ta pa z gnezdenim RentalLine.',
        'Ponavljajoče sekcije vstavite od zunaj navznoter. Označite vse od odstavka `Stranka:` do vključno odstavka `Skupaj za stranko:`, v XML Mapping Pane z desnim klikom na **CustomerData** izberite **Insert Content Control → Repeating**.',
        'Znotraj te sekcije označite odstavek z glavo izposoje in tabelo ter z desnim klikom na **RentalHeader** izberite **Insert Content Control → Repeating**.',
        'V tabeli označite prazno vrstico pod glavo in z desnim klikom na **RentalLine** izberite **Insert Content Control → Repeating**. Glava tabele ostane zunaj sekcije, zato se izpiše enkrat za vsako izposojo.',
        'Vstavite polja: postavite kazalec na mesto vrednosti in v XML Mapping Pane z desnim klikom na stolpec izberite **Insert Content Control → Plain Text**. Za `Podjetje:` stolpec ReportCompanyName, za `Datum izpisa:` PrintDate (oba nad sekcijo stranke), za `Stranka:` CustomerNo in CustomerName, v glavo izposoje RentalNo, RentalDate, ExpectedReturnDate, ActualReturnDate in RentalStatus, v celice vrstice tabele BicycleNo, BicycleDescription, RentalDays, DailyRate in LineAmount, za `Skupaj za stranko:` CustomerTotalAmount. Vsak stolpec vstavite iz pravega nivoja drevesa (stolpec izposoje iz RentalHeader, ne iz CustomerData).',
        'Dokument shranite in zaprite Word.',
    ])
    g.p('Ime podjetja in datum izpisa sta nad ponavljajočo sekcijo stranke, zato Word prikaže vrednost prve stranke. Ker imata stolpca za vse stranke enako vrednost (Korak 3.2.4), je to pravilno.')
    g.slika('3.3-b', 'Word postavitev z odprtim XML Mapping Pane in ponavljajočimi sekcijami CustomerData, RentalHeader in RentalLine')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak. Poročilo zaženete v Koraku 3.3.5.')

    g.h3('3.3.3', 'Oblikujte postavitev RDLC')
    g.lead('Kaj naredite:', 'v urejevalniku RDLC oblikujete postavitev `src/Layouts/RentalReport.rdl` z enakimi podatki kot Word postavitev.')
    g.lead('Zakaj:', 'naloga zahteva tudi RDLC postavitev, da spoznate razliko: v RDLC tabeli podatke združujete v skupine, vsote pa računate z izrazi.')
    g.lead('Postopek:', '')
    g.numbered([
        'Odprite `RentalReport.rdl` v orodju **Microsoft Report Builder** (brezplačen prenos z Microsoftove spletne strani; v Raziskovalcu VS Code desni klik → Reveal in File Explorer → Open with) ali v VS Code z razširitvijo za urejanje RDLC, če jo uporabljate v ekipi.',
        'V lastnostih poročila (Report Properties) nastavite velikost strani A4 pokončno (8,27 × 11,69 in).',
        'Dodajte glavo strani (Insert → Header) in vanjo tri polja z besedilom: `Pregled izposoj po strankah` (18 pt, krepko), izraz `="Podjetje: " & First(Fields!ReportCompanyName.Value, "DataSet_Result")` in izraz `="Datum izpisa: " & First(Fields!PrintDate.Value, "DataSet_Result")`.',
        'V telo poročila vstavite tabelo (Insert → Table) nad datasetom **DataSet_Result** s petimi stolpci: Kolo (`BicycleNo`), Opis (`BicycleDescription`), Dni (`RentalDays`), Cena/dan (`DailyRate`) in Znesek (`LineAmount`). Dataset je en sam, »ploščat« seznam: vsaka vrstica je ena vrstica izposoje s podatki stranke in glave izposoje.',
        'V podoknu Row Groups dodajte nadrejeno skupino po `CustomerNo` (Add Group → Parent Group, z glavo in nogo skupine) in znotraj nje skupino po `RentalNo` (z glavo skupine).',
        'V glavo skupine stranke vpišite izraz `="Stranka: " & Fields!CustomerNo.Value & " - " & Fields!CustomerName.Value`, v glavo skupine izposoje pa izraz z RentalNo, RentalDate, ExpectedReturnDate, ActualReturnDate in RentalStatus (npr. `="Izposoja: " & Fields!RentalNo.Value & "   Datum: " & Fields!RentalDate.Value & …`).',
        'V nogo skupine stranke vpišite `Skupaj za stranko`, v stolpec Znesek pa izraz `=Sum(Fields!LineAmount.Value)`. Funkcija `Sum` v nogi skupine sešteje zneske vrstic te skupine, torej vseh izpisanih izposoj stranke.',
        'Zneskom (DailyRate, LineAmount, vsota) nastavite obliko števila z dvema decimalkama (lastnost Format `0.00`).',
        'Postavitev shranite in zaprite urejevalnik.',
    ])
    g.p('Datumov v RDLC ne oblikujete: stolpci datumov so že besedilo v obliki dd.mm.llll (Korak 3.2.1). Vsota v nogi skupine stranke je enaka stolpcu CustomerTotalAmount, ki ga uporablja Word postavitev, ker je Total Amount vsota zneskov vrstic izposoje.')
    g.slika('3.3-c', 'RDLC postavitev v Report Builderju: tabela s skupinama CustomerNo in RentalNo ter vsoto v nogi skupine stranke')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('3.3.4', 'Prevzemite postavitvi referenčne rešitve')
    g.lead('Kaj naredite:', 'kopirajte dokončani postavitvi referenčne rešitve iz mape `Vodnik/koda_po_fazah/faza3/src/Layouts/` čez svoji datoteki `src/Layouts/RentalReport.docx` in `src/Layouts/RentalReport.rdl` (v Raziskovalcu datotek Windows (File Explorer) ju kopirajte in potrdite zamenjavo obstoječih datotek).')
    g.lead('Zakaj:', 'postavitev je oblikovanje, ki ga vsak naredi nekoliko drugače. Z referenčnima postavitvama bo vaš projekt enak referenčni rešitvi (in mapi `koda_po_fazah/faza3`), izpisi pa bodo enaki opisom v preizkusu. Svoji postavitvi pred tem po želji shranite pod drugim imenom zunaj mape projekta in ju primerjajte z referenčnima.')
    g.lead('Postopek:', '')
    g.numbered([
        'Zaprite Word in urejevalnik RDLC, če sta še odprta.',
        'V Raziskovalcu datotek Windows odprite mapo `Vodnik/koda_po_fazah/faza3/src/Layouts/` (v mapi, kjer imate vodnik) in kopirajte obe datoteki.',
        'Prilepite ju v mapo `src/Layouts` svojega projekta in potrdite zamenjavo obeh datotek. Imeni datotek se ne smeta spremeniti.',
        'Prevedite projekt.',
    ])
    g.p('Prevajanje se pri tem ne pokvari: datoteki obstajata in imata enaki imeni kot v lastnostih WordLayout in RDLCLayout, zato ju prevajalnik ne prepiše. Referenčni postavitvi imata enak dataset kot vaše poročilo, zato prevajalnik v njiju ničesar ne spremeni.')
    g.lead('Preverjanje:', 'v oknu Problems ni napak.')

    g.h3('3.3.5', 'Objavite in zaženite poročilo z obema postavitvama')
    g.lead('Kaj naredite:', 'aplikacijo objavite, poročilo zaženete z akcijo na Rental List in nato še z RDLC postavitvijo s strani Report Layouts.')
    g.lead('Postopek:', '')
    g.numbered([
        'Objavite aplikacijo (Ctrl+F5).',
        'Odprite Rental List. V vrstici z akcijami odprite kategorijo **Report** in izberite **Rental Report**. Odpre se zahtevna stran z zavihkoma Customer in Rental Header.',
        'Brez filtrov izberite predogled (Preview). Poročilo se prikaže z Word postavitvijo.',
        'V iskalniku (Alt+Q) odprite stran **Report Layouts** in filtrirajte stolpec Report ID na `50100`. Poročilo Rental Report ima dve postavitvi: tipa Word, ki je označena kot privzeta (Default), in tipa RDLC.',
        'Izberite vrstico postavitve RDLC in akcijo **Run Report**. Na zahtevni strani izberite predogled: poročilo se prikaže z RDLC postavitvijo.',
    ])
    g.slika('3.3-d', 'Zahtevna stran poročila Rental Report z zavihkoma Customer in Rental Header')
    g.slika('3.3-e', 'Stran Report Layouts s postavitvama Word (privzeta) in RDLC za poročilo 50100')
    g.lead('Preverjanje:', 'obe postavitvi se izpišeta brez napake, privzeta je Word. Če ste iz prejšnjih faz imeli aktivne ali vrnjene izposoje, so na izpisu, sicer je poročilo prazno. Podatke natančno preverite v Nalogi 3.4.')

    # ------------------------------------------------------------------ Naloga 3.4
    g.h2('Naloga 3.4:', 'Preizkus faze 3')
    g.zahteve([
        'Za preizkus pripravite aktivno in vrnjeno izposojo dveh različnih strank ter še eno odprto in eno preklicano izposojo. Nato preverite:',
        '- Query je dosegljiv preko iskalnika (poiščite ga po napisu). Prikaže samo vrstice aktivnih izposoj s stranko, številko in datumom izposoje, kolesom, številom dni in zneskom, razvrščene po stranki in številki izposoje.',
        '- Poročilo, zagnano z akcijo na Rental List, izpiše samo stranke z aktivnimi ali vrnjenimi izposojami. Odprte in preklicane izposoje se ne izpišejo.',
        '- Skupni znesek stranke je enak vsoti zneskov izpisanih izposoj tudi takrat, ko na zahtevni strani filtrirate po stranki ali po številki, statusu ali datumu izposoje.',
        '- Datumi so izpisani v obliki dd.mm.llll, na vrhu poročila pa so naslov, datum izpisa in ime podjetja.',
        '- Z RDLC postavitvijo se izpišejo enaki podatki kot z Word postavitvijo.',
    ])
    g.p('Aplikacija je objavljena (Korak 3.3.5). V Koraku 3.4.1 pripravite podatke: vsaka od dveh strank (A in B) dobi eno aktivno in eno vrnjeno izposojo, tretja stranka (C) pa eno odprto in eno preklicano. Tako lahko preverite tudi seštevek več izposoj ene stranke in izločitev stranke, ki ima samo odprto in preklicano izposojo.')

    g.h3('3.4.1', 'Pripravite izposoje za preizkus')
    g.lead('Postopek:', '')
    g.numbered([
        'Odprite Bicycle List in preverite, da imajo kolesa BIKE-001 do BIKE-005 status Available. Če je katero izposojeno, na Rental List odprite aktivno izposojo, na kateri je, in izberite **Process Return**.',
        'Na Rental List preverite, katere stranke že imajo izposoje, in izberite tri stranke, ki še nimajo nobene (npr. 30000, 40000 in 50000). V nadaljevanju jih imenujemo stranka A, B in C. Stranke z izposojami iz prejšnjih preizkusov bi spremenile skupne zneske.',
        'Delovni datum nastavite na 1. 9. 2026 (zobnik → **My Settings** → **Work Date**). Datume vnašajte v obliki, ki jo uporablja vaš Business Central.',
        'Izposoja 1: na Rental List izberite New, vnesite Customer No. stranke A in Expected Return Date 4. 9. 2026, v vrstico pa kolo BIKE-001 (Rental Days 3, Daily Rate 15, Line Amount 45). Izberite **Start Rental**. Status je Active. Številko izposoje si zapišite, enako pri vseh naslednjih.',
        'Izposoja 2: stranka A, Expected Return Date 3. 9. 2026, kolo BIKE-002 (2 dni, 30). Izberite Start Rental.',
        'Izposoja 3: stranka B, Expected Return Date 3. 9. 2026, kolo BIKE-003 (2 dni, Daily Rate 25, Line Amount 50). Izberite Start Rental.',
        'Delovni datum nastavite na 2. 9. 2026. Izposoja 4: stranka B (Rental Date je 2. 9. 2026), Expected Return Date 3. 9. 2026, kolo BIKE-004 (1 dan, 25). Izberite Start Rental.',
        'Delovni datum nastavite na 4. 9. 2026. Odprite izposojo 2 in izberite **Process Return**: Actual Return Date je 4. 9. 2026, Rental Days 3, Line Amount 45, status Returned. Enako vrnite izposojo 4: Rental Days 2, Line Amount 50.',
        'Izposoja 5: stranka C, Expected Return Date 6. 9. 2026, kolo BIKE-005 (2 dni, 60). Izposoje ne začnite, ostane Open.',
        'Izposoja 6: stranka C, Expected Return Date 5. 9. 2026, kolo BIKE-002 (1 dan, 15). Izberite **Cancel Rental**, vpišite razlog `Test` in potrdite. Status je Cancelled.',
    ])
    g.table([
        ('Izposoja', 'Stranka', 'Rental Date', 'Kolo', 'Dni', 'Line Amount', 'Status'),
        ('1', 'A', '01.09.2026', 'BIKE-001', '3', '45', 'Active'),
        ('2', 'A', '01.09.2026', 'BIKE-002', '3', '45', 'Returned'),
        ('3', 'B', '01.09.2026', 'BIKE-003', '2', '50', 'Active'),
        ('4', 'B', '02.09.2026', 'BIKE-004', '2', '50', 'Returned'),
        ('5', 'C', '04.09.2026', 'BIKE-005', '2', '60', 'Open'),
        ('6', 'C', '04.09.2026', 'BIKE-002', '1', '15', 'Cancelled'),
    ], [1000, 900, 1400, 1300, 800, 1400, 1518])
    g.lead('Pričakovan rezultat:', 'na Rental List je šest novih izposoj s statusi in zneski iz tabele.')

    g.h3('3.4.2', 'Query')
    g.numbered([
        'V iskalniku (Alt+Q) vpišite `Active Rentals Analysis` in odprite query.',
        'Poiščite vrstice strank A in B.',
    ])
    g.lead('Pričakovan rezultat:', 'od novih izposoj sta v rezultatu samo aktivni: izposoja 1 (stranka A, BIKE-001, 3 dni, 45) in izposoja 3 (stranka B, BIKE-003, 2 dni, 50), obe s statusom Active in datumom 01.09.2026. Vrnjenih, odprtih in preklicanih izposoj ni. Vrstice so razvrščene po številki stranke in znotraj nje po številki izposoje. Morebitne druge vrstice so aktivne izposoje iz prejšnjih preizkusov.')
    g.slika('3.4-a', 'Rezultat queryja z aktivnima izposojama strank A in B')

    g.h3('3.4.3', 'Poročilo z Word postavitvijo')
    g.numbered([
        'Na Rental List izberite akcijo **Rental Report** (kategorija Report).',
        'Na zavihku Customer v polje No. vnesite filter na stranke A, B in C, npr. `30000|40000|50000`. Izberite predogled.',
    ])
    g.lead('Pričakovan rezultat:', '')
    g.bullets([
        'Na vrhu so naslov »Pregled izposoj po strankah«, ime podjetja in današnji datum v obliki dd.mm.llll.',
        'Stranka A ima izposoji 1 (Active) in 2 (Returned, dejanska vrnitev 04.09.2026), vsako s svojo vrstico; skupaj za stranko 90.',
        'Stranka B ima izposoji 3 (Active) in 4 (Returned); skupaj za stranko 100.',
        'Stranke C ni, ker ima samo odprto in preklicano izposojo.',
        'Vsi datumi so v obliki dd.mm.llll, npr. 01.09.2026. Aktivni izposoji nimata dejanskega datuma vrnitve.',
    ])
    g.slika('3.4-b', 'Predogled poročila Rental Report z Word postavitvijo za stranki A in B')

    g.h3('3.4.4', 'Skupni znesek s filtri')
    g.p('Poročilo zaženite štirikrat, vsakič z enim filtrom iz tabele. Na zavihku Customer pri prvem zagonu filter zamenjate s številko stranke A, pri ostalih pa ohranite filter na stranke A, B in C iz Koraka 3.4.3. Filtre prejšnjega zagona na zavihku Rental Header pred naslednjim zagonom pobrišite.', keep_next=True)
    g.table([
        ('Filter na zahtevni strani', 'Pričakovan izpis'),
        ('Customer: No. = stranka A', 'samo stranka A, izposoji 1 in 2, skupaj 90'),
        ('Rental Header: No. = številka izposoje 3', 'samo stranka B z izposojo 3, skupaj 50'),
        ('Rental Header: Status = Returned', 'stranka A z izposojo 2 (skupaj 45), stranka B z izposojo 4 (skupaj 50)'),
        ('Rental Header: Rental Date = 1. 9. 2026', 'stranka A z izposojama 1 in 2 (skupaj 90), stranka B z izposojo 3 (skupaj 50)'),
    ], [3600, 4718])
    g.lead('Pričakovan rezultat:', 'skupni znesek stranke je pri vsakem filtru enak vsoti zneskov izposoj, ki so na izpisu za to stranko. Stranka, ki po filtru nima nobene izposoje, se ne izpiše. Filter Status = Open ne izpiše ničesar, ker poročilo odprtih izposoj nikoli ne izpiše.')

    g.h3('3.4.5', 'Poročilo z RDLC postavitvijo')
    g.numbered([
        'Odprite Report Layouts, izberite postavitev RDLC poročila 50100 in akcijo **Run Report**.',
        'Na zavihku Customer nastavite enak filter kot v Koraku 3.4.3 in izberite predogled.',
        'Preverite, da je na strani Report Layouts privzeta še vedno postavitev Word.',
    ])
    g.lead('Pričakovan rezultat:', 'izpis vsebuje enake stranke, izposoje, vrstice, datume in skupne zneske (90 in 100) kot izpis z Word postavitvijo, le oblika je drugačna. Privzeta postavitev je Word.')
    g.slika('3.4-c', 'Predogled poročila Rental Report z RDLC postavitvijo')
    g.p('Izposoji 1 in 3 lahko po preizkusu pustite aktivni ali ju vrnete. Kasnejše faze testne podatke pripravijo same.')

    g.h3plain('Povzetek faze 3')
    g.p('V FAZI 3 so nastale naslednje datoteke. Vsebina projekta se mora ujemati z mapo `koda_po_fazah/faza3`:', keep_next=True)
    g.tree('''BSBikeRental/src/
├─ Layouts/
│  ├─ RentalReport.docx          (nova, postavitev Word)
│  └─ RentalReport.rdl           (nova, postavitev RDLC)
├─ Queries/RentalAnalysis.Query.al    (nov)
└─ Reports/RentalReport.Report.al     (nov)''')
    g.p('V FAZI 3 ste razširili še seznam Rental List (akcija Rental Report) in permission set (query in report).', keep_next=True)
    g.p('V naslednjih fazah boste te objekte dopolnili:', keep_next=True)
    g.bullets([
        'FAZA 6 (Naloga 6.4): query Rental Analysis dobi filter `"Line Type" = const(Rental)` na vrstici izposoje, da se korekcije ne vštevajo v analizo.',
        'Poročilo Rental Report, njegovi postavitvi in seznam Rental List se v kasnejših fazah ne spremenijo.',
        'Vsaka faza: permission set dobi nove objekte.',
    ])

    k.konec()
