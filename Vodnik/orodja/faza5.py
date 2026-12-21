# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 5 – Razširitve."""
from faze import STANJE, Koda, rm, rm_block, rm_lines, rm_label, rm_actions, permset

N = 5
S = STANJE[N - 1]   # stanje ob začetku faze
E = STANJE[N]       # stanje ob koncu faze (cilj)

P_TE = 'src/TableExtensions/CustomerRentalExt.TableExt.al'
P_PE = 'src/PageExtensions/CustomerCardRentalExt.PageExt.al'
P_RH = 'src/Tables/BikeRental/RentalHeader.Table.al'
P_MG = 'src/Codeunits/RentalManagement.Codeunit.al'

# Rental Header po korakih (nazaj iz končnega stanja)
RH_3 = E[P_RH]                                                     # 5.3.3 klic v OnValidate
RH_2 = rm(RH_3, '''                CheckActiveRentalLimit();

                if "Customer No."''', '''                if "Customer No."''')   # 5.3.2 Label-i in procedura
RH_1 = RH_2                                                        # 5.3.1 ključ
for _lb in ('CustomerNotFoundErr', 'MaxActiveRentalsErr', 'RentalsNotAllowedErr'):
    RH_1 = rm_label(RH_1, _lb)
RH_1 = rm_block(RH_1, 'procedure CheckActiveRentalLimit()')
assert rm_block(RH_1, 'key(CustomerStatus;') == S[P_RH]


def faza(g):
    k = Koda(N)
    g.h1('FAZA 5 – Razširitve')
    g.p('V tej fazi razširite obstoječe objekte v Business Central in dodate podatke, ki jih podjetje potrebuje za proces izposoje koles.')
    g.p('Do zdaj ste ustvarjali samo nove objekte. V tej fazi prvič dopolnite standardna objekta Business Central, tabelo Customer in stran Customer Card, ne da bi spremenili njuno kodo. Nove podatke stranke nato uporabite v logiki izposoje: sistem omeji število aktivnih izposoj posamezne stranke.')

    # ---- Naloga 5.1
    g.h2('Naloga 5.1:', 'Razširitev Customer')
    g.zahteve([
        'Podjetje želi spremljati dodatne podatke o strankah, ki si izposojajo kolesa. Za to je potrebno ustvariti razširitev standardne tabele Customer, v kateri boste dodali polja:',
        '- Preferred Rental Type – najljubša vrsta kolesa',
        '- VIP Customer – označuje, ali je stranka VIP',
        '- Max Active Rentals – največje dovoljeno število aktivnih izposoj',
        'Pri implementaciji upoštevajte:',
        '- polja morajo biti ustreznega tipa (Code, Integer, Boolean)',
        '- Preferred Rental Type mora imeti povezavo na Rental Type',
        '- Max Active Rentals mora biti večji ali enak 0 (vrednost 0 pomeni, da si stranka ne more izposoditi koles, pred prvo izposojo je stranki potrebno vrednost povečati.)',
        '- polja v razširitvi tabele označite z ID-ji iz obsega razširitve (npr. 50100–50102)',
    ])

    g.h3('5.1.1', 'Ustvarite razširitev tabele Customer')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/TableExtensions/CustomerRentalExt.TableExt.al` z razširitvijo tabele Customer in tremi novimi polji. Datoteko ustvarite enako kot v Koraku 1.1.1: vpišite celotno pot, VS Code ustvari mapo `TableExtensions`.')
    g.lead('Zakaj:', 'podatkov o izposoji ne morete dodati neposredno v tabelo Customer, ker je del standardne aplikacije. Razširitev tabele doda polja k obstoječi tabeli, tako da so na voljo pri vsaki stranki, kot da bi bila del tabele Customer. Vsa tri pravila iz naloge (tip polj, povezava na Rental Type, vrednost vsaj 0) izvedete z lastnostmi polj.')
    k.code(g, P_TE, E[P_TE])
    g.lead('Razlaga:', '')
    g.bullets([
        '**Razširitev tabele** (`tableextension`) je objekt, ki obstoječi tabeli doda nova polja (in po potrebi ključe ter kodo v triggerjih). Kode standardne tabele ne spreminjate in je tudi ne morete: standardno aplikacijo vzdržuje Microsoft in jo ob vsaki posodobitvi Business Central zamenja z novo različico. Vaša razširitev se ob tem ohrani in se ponovno priključi na novo različico tabele.',
        '`tableextension 50100 "Customer Rental Ext." extends Customer` – vrsta objekta, ID, ime razširitve in za ključno besedo `extends` ime tabele, ki jo razširjate. Razširitve tabel imajo svoje zaporedje ID-jev, zato ID 50100 ne trči s tabelo Rental Type (50100). Ime razširitve je poljubno, ime razširjene tabele pa mora biti natanko ime standardne tabele, ki ga prevajalnik najde v simbolih (`.alpackages`).',
        'V razširitvi tabele je samo razdelek `fields` z novimi polji. Lastnosti tabele (Caption, LookupPageId …) in polja standardne tabele ostanejo, kot so.',
        '**ID-ji polj v razširitvi**: `field(50100; …)`, `field(50101; …)`, `field(50102; …)` – polja v razširitvi morajo imeti ID iz območja vaše aplikacije (50100–50149 v app.json), ne 1, 2, 3 kot v vaših tabelah. Številke od 1 naprej uporablja standardna tabela, in tudi druge aplikacije, ki razširjajo tabelo Customer, dodajajo svoja polja. Z ID-ji iz svojega območja preprečite, da bi se polja različnih aplikacij v isti tabeli prekrivala.',
        '**DataClassification na polju**: v razširitvi nastavite lastnost na vsakem polju, ker razširitev nima lastnosti tabele, ki bi jo polja podedovala (v FAZI 1 ste jo nastavili na tabeli). Podatki o strankah so podatki stranke, zato `CustomerContent`. Brez lastnosti bi polje dobilo privzeto vrednost ToBeClassified (»še ni razvrščeno«), ki v aplikaciji ni primerna.',
        '`Code[20]` s `TableRelation = "Rental Type".Code` – najljubša vrsta kolesa je povezana s šifrantom vrst koles. Ker ima tabela Rental Type nastavljen LookupPageId (Korak 1.3.3), izbira v polju odpre seznam Rental Type List.',
        '`Boolean` za VIP Customer in `Integer` z `MinValue = 0` za Max Active Rentals. Privzeta vrednost polja Integer je 0, kar po nalogi pomeni, da si stranka ne more izposoditi koles. Pravilo, ki to preveri, dodate v Nalogi 5.3.',
    ])
    g.p('Polje VIP Customer v tej fazi samo shranjuje podatek. Naloga ga ne uporablja v logiki izposoje in tudi kasnejše faze ne.')
    g.lead('Preverjanje:', 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.')

    # ---- Naloga 5.2
    g.h2('Naloga 5.2:', 'Razširitev strani Customer Card')
    g.zahteve([
        'Uporabnik mora videti in urejati nova polja na strani Customer. Za to je potrebno razširiti stran Customer Card in dodati novo ustvarjena polja.',
        'Pri implementaciji upoštevajte:',
        '- polja naj bodo v novi skupini (npr. Rental Information) na koncu kartice stranke',
        '- uporabnik mora podatke videti in jih urejati.',
    ])

    g.h3('5.2.1', 'Ustvarite razširitev strani Customer Card')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/PageExtensions/CustomerCardRentalExt.PageExt.al` z razširitvijo kartice stranke, ki na konec kartice doda skupino Rental Information s tremi novimi polji.')
    g.lead('Zakaj:', 'polja iz razširitve tabele se na nobeni strani ne prikažejo sama. Na kartico stranke jih dodate z razširitvijo strani, prav tako brez spreminjanja standardne strani Customer Card.')
    k.code(g, P_PE, E[P_PE])
    g.lead('Razlaga:', '')
    g.bullets([
        '**Razširitev strani** (`pageextension`) obstoječi strani doda nova polja, skupine ali akcije. `extends "Customer Card"` pove, katero stran razširjate.',
        'ID 50145: strani rešitve že uporabljajo ID-je med 50100 in 50113. Razširitve strani imajo svoje zaporedje ID-jev, zato bi bil dovoljen tudi ID 50100. Referenčna rešitev za razširitev izbere številko s konca območja (50145), da se razširitve že po številki ločijo od novih strani in se ne prepletajo z ID-ji strani, ki jih dodajate v naslednjih fazah.',
        '`layout` v razširitvi strani ne opisuje cele strani, ampak samo spremembe. Vsaka sprememba ima obliko `addfirst`, `addlast`, `addafter` ali `addbefore` in v oklepaju **sidro**: ime obstoječega dela strani, glede na katerega dodate vsebino.',
        '`addlast(Content)` – doda vsebino na konec območja `Content`, torej za vse obstoječe skupine kartice stranke (zahteva »na koncu kartice stranke«). Z `addafter(General)` bi skupino postavili takoj za skupino General, z `addlast(General)` pa bi polja dodali na konec obstoječe skupine General.',
        'Ime sidra je ime kontrole na standardni strani (prvi parameter `group(...)` ali `field(...)`), ne napis, ki ga vidite v Business Central. Imena poiščete tako, da v VS Code postavite kazalec na `"Customer Card"` in pritisnete F12 (Go to Definition): odpre se koda strani iz simbolov.',
        '`group("Rental Information")` – nova skupina, ki se na kartici prikaže kot nov zavihek (FastTab) z napisom iz `Caption`.',
        '**Rec v razširitvi strani** je zapis izvorne tabele standardne strani, tu Customer. Ker razširitev tabele polja doda v tabelo Customer, so na voljo preko `Rec` enako kot standardna polja, npr. `Rec."Max Active Rentals"`.',
        'Polja so urejljiva, ker kartica stranke dovoljuje urejanje in polja nimajo lastnosti `Editable = false`. Napis in ToolTip stran prevzame iz razširitve tabele.',
    ])
    g.pomembno([
        'Permission set v tej fazi ostane nespremenjen. Razširitve tabel in strani se v permission setu ne navajajo: nova polja so del tabele Customer in zanje veljajo pravice nad tabelo Customer, razširitev strani pa se prikaže kot del kartice Customer Card. Pravice nad standardnimi objekti (Customer, Customer Card) uporabnik dobi s standardnimi permission seti Business Central, permission set rešitve pa pokriva samo njene nove objekte.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('5.2.2', 'Objavite aplikacijo in odprite kartico stranke')
    g.lead('Kaj naredite:', 'aplikacijo objavite in preverite, ali je nova skupina na kartici stranke.')
    g.lead('Postopek:', '')
    g.numbered([
        'Objavite (Ctrl+F5).',
        'V Business Central odprite iskalnik (Alt+Q), vpišite `Customers` in odprite seznam strank.',
        'Odprite kartico stranke 10000 in se pomaknite na konec kartice.',
    ])
    g.slika('5.2-a', 'Kartica stranke s skupino Rental Information na koncu kartice')
    g.lead('Preverjanje:', 'na koncu kartice je skupina Rental Information s poljema Preferred Rental Type in VIP Customer ter poljem Max Active Rentals z vrednostjo 0. Vrednosti nastavite v Nalogi 5.4.')

    # ---- Naloga 5.3
    g.h2('Naloga 5.3:', 'Uporaba novih podatkov')
    g.zahteve([
        'Sistem naj pri izposoji začne uporabljati podatke, ki ste jih dodali na stranko. Dopolnite logiko izposoje tako, da:',
        '- sistem preveri število aktivnih izposoj za stranko',
        '- če stranka preseže dovoljeno število aktivnih izposoj, sistem javi napako. (Primer napake: Stranka je že dosegla maksimalno dovoljeno število aktivnih izposoj.) Napaka naj se javi, ko je število aktivnih izposoj stranke že enako vrednosti Max Active Rentals.',
        '- če ima stranka Max Active Rentals = 0, naj sistem javi ločeno napako, da stranka ne sme izposojati koles in da je treba vrednost na kartici stranke najprej povečati',
        '- če stranka ne obstaja, naj sistem javi napako',
        'Pri implementaciji upoštevajte:',
        '- štejejo se samo izposoje s statusom Active,',
        '- preverjanje naj se izvede ob vnosu stranke na izposojo (Customer No.) in ponovno ob akciji Start Rental.',
        '**Namig:** za hitro štetje aktivnih izposoj dodajte na tabelo Rental Header ključ Customer No., Status in uporabite Count.',
    ])
    g.p('Vsa preverjanja zapišete v eno proceduro na tabeli Rental Header, ki jo nato pokličete na obeh mestih iz naloge: ob vnosu stranke in ob akciji Start Rental. Najprej dodate ključ iz namiga, nato proceduro, na koncu oba klica.')

    g.h3('5.3.1', 'Dodajte ključ Customer No., Status')
    g.lead('Kaj naredite:', 'tabeli Rental Header dodate drugi ključ s poljema Customer No. in Status.')
    g.lead('Zakaj:', 'procedura bo štela izposoje ene stranke v statusu Active, torej filtrirala po teh dveh poljih (namig iz naloge).')
    k.code(g, P_RH, RH_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Sekundarni ključ**: vsak ključ za primarnim je sekundarni. Primarni ključ (No.) določa enoličnost zapisa, sekundarni ključ pa ne. Več izposoj ima lahko isto stranko in isti status.',
        'Za vsak sekundarni ključ Business Central v bazi SQL ustvari indeks. Ko koda filtrira po poljih Customer No. in Status, baza poišče ustrezne izposoje v indeksu, namesto da bi pregledala vse izposoje. Pri štetju in filtriranju na velikih tabelah je to bistveno hitreje.',
        '`key(CustomerStatus; "Customer No.", Status)` – ime ključa in polja v vrstnem redu. Najprej je polje, po katerem filtrirate na eno vrednost (stranka), nato status.',
        'Prazen par zavitih oklepajev `{ }` pomeni, da ključ nima dodatnih lastnosti.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('5.3.2', 'Dodajte proceduro CheckActiveRentalLimit')
    g.lead('Kaj naredite:', 'tabeli Rental Header dodate tri Label-e z besedili napak in proceduro `CheckActiveRentalLimit`, ki preveri stranko na izposoji.')
    g.lead('Zakaj:', 'procedura izvede vsa tri pravila iz naloge: stranka mora obstajati, Max Active Rentals ne sme biti 0 in stranka še ne sme imeti toliko aktivnih izposoj, kot je dovoljeno. Ker jo boste klicali z dveh mest, je zapisana enkrat, na tabeli izposoje. Label-e in proceduro vpišete na mesta, ki jih kaže sidro v bloku kode.')
    k.code(g, P_RH, RH_2)
    g.lead('Razlaga:', '')
    g.bullets([
        'Procedura ni lokalna (`local`), ker jo bo v Koraku 5.3.4 klical codeunit Rental Management, enako kot stran Rental Card kliče proceduro AssistEdit tabele.',
        'Brez stranke ni kaj preverjati, zato procedura v tem primeru konča z `exit`. Da stranka na izposoji pred začetkom ni prazna, preveri že StartRental s `TestField("Customer No.")`.',
        '**SetLoadFields** – `Customer.SetLoadFields("Max Active Rentals")` pred `Get` pove, naj se iz baze prebere samo navedeno polje (in primarni ključ). Tabela Customer ima zelo veliko polj, procedura pa potrebuje samo eno, zato je branje hitrejše. SetLoadFields pokličete pred branjem (Get, FindFirst, FindSet).',
        '`if not Customer.Get("Customer No.") then Error(CustomerNotFoundErr, …)` – pravilo »če stranka ne obstaja«. Ob vnosu na kartici izposoje napake ne boste videli, ker TableRelation polja Customer No. nevnesene stranke sploh ne dovoli. Napaka je potrebna ob akciji Start Rental, če je bila stranka po vnosu na izposojo izbrisana.',
        'Napaka `RentalsNotAllowedErr` je ločena od napake o doseženi omejitvi in uporabniku pove, kaj mora narediti: povečati Max Active Rentals na kartici stranke.',
        '`ActiveRentalHeader: Record "Rental Header"` – v kodi tabele Rental Header potrebujete še eno spremenljivko iste tabele. Trenutni zapis (izposoja, na kateri ste) ostane nespremenjen, z ActiveRentalHeader pa filtrirate in štejete druge izposoje iste stranke.',
        'Filtra po Customer No. in Status (`Status::Active`) se ujemata s ključem iz Koraka 5.3.1. Štejejo se samo izposoje s statusom Active, izposoje s statusi Open, Returned in Cancelled ne.',
        '**Count()** vrne število zapisov, ki ustrezajo filtrom. Baza jih prešteje sama (s pomočjo indeksa), zapisov pa ne prenaša v Business Central, zato je štetje hitro. Če bi potrebovali samo podatek, ali kak zapis obstaja, bi uporabili IsEmpty.',
        '`>=` – primerjalni operator »večje ali enako«. Napaka se javi, ko je število aktivnih izposoj že enako Max Active Rentals (zahteva iz naloge), saj bi nova izposoja omejitev presegla. Operator `>=` (in ne `=`) ustavi tudi stranko, ki ima aktivnih izposoj več, kot je dovoljeno, ker je uporabnik vrednost na kartici stranke medtem zmanjšal.',
        '`Error(MaxActiveRentalsErr, "Customer No.", Customer."Max Active Rentals")` – številka stranke se vstavi na mesto %1, dovoljeno število na mesto %2.',
    ])
    g.p('Procedure še nič ne kliče, zato se izposoja še ne spremeni. Kličete jo v naslednjih dveh korakih.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('5.3.3', 'Preverite omejitev ob vnosu stranke')
    g.lead('Kaj naredite:', 'v trigger OnValidate polja Customer No. na začetek dodate klic procedure `CheckActiveRentalLimit`.')
    g.lead('Zakaj:', 'zahteva »preverjanje naj se izvede ob vnosu stranke na izposojo«. Trigger OnValidate polja Customer No. že obstaja iz FAZE 4 (ponoven izračun cen ob spremembi stranke).')
    k.code(g, P_RH, RH_3)
    g.lead('Razlaga:', '')
    g.bullets([
        'Klic je pred ponovnim izračunom cen: če stranka ne sme imeti nove izposoje, napaka prekine vnos, preden bi se cene na vrsticah na novo izračunale. Napaka razveljavi vse spremembe, zato na izposoji ostane prejšnja stranka.',
        'Ker izposoja, na katero vnašate stranko, še ni v statusu Active, se v omejitev ne šteje. Stranka z Max Active Rentals = 1 brez aktivnih izposoj jo lahko vnese.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('5.3.4', 'Preverite omejitev ob akciji Start Rental')
    g.lead('Kaj naredite:', 'v proceduri StartRental codeunita Rental Management za preverjanjem datuma izposoje dodate klic `RentalHeader.CheckActiveRentalLimit()`.')
    g.lead('Zakaj:', 'zahteva »in ponovno ob akciji Start Rental«. Med vnosom stranke in začetkom izposoje se stanje lahko spremeni: stranka medtem začne drugo izposojo, uporabnik ji zmanjša Max Active Rentals ali pa je bila izposoja vnesena že pred to fazo, ko omejitve še ni bilo.')
    k.code(g, P_MG, E[P_MG])
    g.lead('Razlaga:', '')
    g.bullets([
        'Proceduro pokličete na spremenljivki `RentalHeader`, zato se izvede za izposojo, ki jo začenjate (njen Customer No.). Izposoja je še v statusu Open, zato se v omejitev ne šteje.',
        'Klic je za preverjanjem statusa in datuma ter pred preverjanjem vrstic. Vsa preverjanja so izvedena, preden se spremeni katerikoli status, zato napaka ne pusti delno začete izposoje.',
        'StartRental na začetku zaklene tabelo Rental Header (`LockTable`, FAZA 2). Štetje aktivnih izposoj se zato izvede v zaklenjeni transakciji: dva uporabnika ne moreta hkrati začeti izposoje iste stranke in s tem obiti omejitve.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ---- Naloga 5.4
    g.h2('Naloga 5.4:', 'Preizkus faze 5')
    g.zahteve([
        'Ker ima novo polje Max Active Rentals privzeto vrednost 0, si po namestitvi razširitve nobena stranka ne more izposoditi koles. Zato na kartici testne stranke (skupina Rental Information) najprej nastavite Max Active Rentals, npr. 1. Nato preverite:',
        '- Nova polja so na kartici stranke vidna in urejljiva, Preferred Rental Type ponudi seznam vrst koles, negativne vrednosti Max Active Rentals pa ni mogoče vnesti.',
        '- Pri stranki z Max Active Rentals = 0 mora vnos na izposojo javiti napako, da stranka ne sme izposojati koles.',
        '- Stranka z Max Active Rentals = 1 ima eno aktivno izposojo: vnos te stranke na novo izposojo in Start Rental druge izposoje morata javiti napako. Ko je prva izposoja vrnjena, je drugo izposojo mogoče začeti.',
        '- Izposoje s statusi Open, Returned in Cancelled se v omejitev ne štejejo.',
    ])
    g.p('Pred preizkusom objavite aplikacijo (Ctrl+F5). V preizkusu uporabljate stranko 10000 (Max Active Rentals = 1) in stranko 20000 (Max Active Rentals = 0). Če katere od teh strank v vašem okolju ni, uporabite drugi stranki in v besedilih napak pričakujte njuni številki. Na vrstice izposoj dodajte kolesa s statusom Available. Cena vrstice se določi po pravilih iz FAZE 4: če izbira kolesa javi napako, da cene ni mogoče določiti, izberite kolo druge vrste.')

    g.pomembno([
        'Po namestitvi razširitve imajo vse obstoječe stranke Max Active Rentals = 0. Business Central novim poljem v obstoječih zapisih nastavi privzeto vrednost, za polje Integer je to 0. Takšni stranki procedura CheckActiveRentalLimit ne dovoli nove izposoje. Pravilo velja tudi za izposoje, ki so bile ustvarjene pred to fazo in so še v statusu Open: tudi akcija Start Rental na njih javi napako, dokler stranki ne povečate Max Active Rentals.',
    ])

    g.h3('5.4.1', 'Nova polja na kartici stranke')
    g.numbered([
        'Preko iskalnika (Alt+Q) odprite seznam `Customers` in kartico stranke 10000. Pomaknite se do skupine Rental Information.',
        'V polju Preferred Rental Type odprite izbiro (puščica ob polju): odpre se seznam vrst koles (CITY, MTB, ROAD). Izberite CITY.',
        'Označite VIP Customer.',
        'V Max Active Rentals vnesite `-1`: Business Central javi napako, da vrednost ne sme biti manjša od 0. Vrednost se ne shrani.',
        'V Max Active Rentals vnesite `1`.',
        'Odprite kartico stranke 20000. Max Active Rentals mora biti 0 (če ni, vpišite `0`).',
    ])
    g.slika('5.4-a', 'Skupina Rental Information na kartici stranke 10000 z odprto izbiro Preferred Rental Type')
    g.lead('Pričakovan rezultat:', 'nova polja so vidna in urejljiva, Preferred Rental Type ponudi seznam vrst koles, negativne vrednosti Max Active Rentals ni mogoče vnesti.')

    g.h3('5.4.2', 'Stranka brez dovoljenja za izposojo')
    g.numbered([
        'Preko iskalnika odprite Rental List in izberite akcijo New. Odpre se kartica Rental Card.',
        'V Customer No. vnesite `20000`: prikaže se napaka »Customer 20000 is not allowed to rent bicycles. Increase Max Active Rentals on the customer card before the first rental.« Customer No. ostane prazen.',
        'Kartico zaprite. Če je Business Central izposojo brez stranke že shranil (vidna je na seznamu Rental List), jo izbrišite (akcija Delete).',
    ])
    g.slika('5.4-b', 'Napaka ob vnosu stranke z Max Active Rentals = 0 na izposojo')
    g.lead('Pričakovan rezultat:', 'stranke z Max Active Rentals = 0 ni mogoče vnesti na izposojo.')

    g.h3('5.4.3', 'Pripravite dve izposoji za stranko 10000')
    g.numbered([
        'Na Rental List s filtrom preverite, ali ima stranka 10000 izposoje v statusu Active (npr. iz preizkusov prejšnjih faz). Vsako tako izposojo odprite in izberite akcijo **Process Return**, da je stranka brez aktivnih izposoj.',
        'Ustvarite novo izposojo (Rental List → New), v Customer No. vnesite `10000` in v vrstico dodajte eno kolo s statusom Available. To je prva izposoja. Zapomnite si njeno številko.',
        'Ustvarite še eno izposojo za stranko 10000 z drugim kolesom. To je druga izposoja.',
    ])
    g.lead('Pričakovan rezultat:', 'obe izposoji sta v statusu Open, vnos stranke 10000 na drugo izposojo ne javi napake. Izposoje s statusom Open se v omejitev ne štejejo.')

    g.h3('5.4.4', 'Omejitev aktivnih izposoj')
    g.numbered([
        'Odprite prvo izposojo in izberite akcijo **Start Rental**. Status izposoje je Active.',
        'Odprite drugo izposojo in izberite **Start Rental**: prikaže se napaka »Customer 10000 has already reached the maximum number of active rentals (1).« Druga izposoja ostane v statusu Open, kolo na njej ostane Available.',
        'Ustvarite novo izposojo in v Customer No. vnesite `10000`: prikaže se ista napaka. Kartico zaprite in izposojo brez stranke, če je ostala na seznamu, izbrišite.',
    ])
    g.slika('5.4-c', 'Napaka ob akciji Start Rental, ko je stranka dosegla največje število aktivnih izposoj')
    g.lead('Pričakovan rezultat:', 'stranka z Max Active Rentals = 1 in eno aktivno izposojo ne more začeti druge izposoje niti vnesti na novo izposojo.')

    g.h3('5.4.5', 'Vrnjene izposoje se ne štejejo')
    g.numbered([
        'Odprite prvo izposojo in izberite **Process Return**. Status izposoje je Returned.',
        'Odprite drugo izposojo in izberite **Start Rental**: izposoja se začne brez napake, status je Active.',
    ])
    g.lead('Pričakovan rezultat:', 'ko je prva izposoja vrnjena, je drugo izposojo mogoče začeti. Izposoje s statusom Returned se v omejitev ne štejejo.')

    g.h3('5.4.6', 'Preklicane izposoje se ne štejejo')
    g.numbered([
        'Na drugi izposoji (status Active) izberite akcijo **Cancel Rental**, v dialog vpišite razlog (npr. `Test omejitve`) in potrdite z OK. Status izposoje je Cancelled, kolo je spet Available.',
        'Ustvarite tretjo izposojo za stranko 10000, dodajte vrstico s kolesom in izberite **Start Rental**: izposoja se začne brez napake. Stranka ima zdaj eno vrnjeno, eno preklicano in eno aktivno izposojo.',
        'Na tretji izposoji izberite **Process Return**, da stranka za naslednje faze ostane brez aktivnih izposoj.',
    ])
    g.slika('5.4-d', 'Rental List s filtrom na stranko 10000: izposoje s statusi Returned, Cancelled in Active')
    g.lead('Pričakovan rezultat:', 'izposoje s statusoma Returned in Cancelled ne preprečijo nove izposoje. Šteje se samo izposoja s statusom Active.')

    g.h3plain('Povzetek faze 5')
    g.p('V FAZI 5 sta nova objekta:', keep_next=True)
    g.tree('''BSBikeRental/
└─ src/
   ├─ PageExtensions/CustomerCardRentalExt.PageExt.al
   └─ TableExtensions/CustomerRentalExt.TableExt.al''')
    g.p('Spremenili ste tudi tabelo Rental Header (ključ CustomerStatus, trije Label-i, procedura CheckActiveRentalLimit in klic v OnValidate polja Customer No.) in codeunit Rental Management (klic v proceduri StartRental). Permission set je nespremenjen. Vsebina projekta se mora ujemati z mapo `koda_po_fazah/faza5`.')
    g.p('V naslednjih fazah boste te objekte dopolnili:', keep_next=True)
    g.bullets([
        'FAZA 6 (Naloga 6.2): tabela Rental Header dobi polje Sales Order No. in ključ zanj, codeunit Rental Management pa ustvarjanje prodajnega naročila.',
        'FAZA 6 (Naloga 6.4): pri ponovnem izračunu cen in v procedurah codeunita Rental Management se upoštevajo samo vrstice izposoje, ne vrstice korekcij.',
        'Razširitev tabele Customer in razširitev strani Customer Card se v kasnejših fazah ne spreminjata.',
    ])
    k.konec()
