# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 4 – Cenik."""
from faze import STANJE, Koda, rm, rm_block, rm_lines, rm_label, rm_actions, permset

N = 4
S = STANJE[N - 1]   # stanje ob začetku faze
E = STANJE[N]       # stanje ob koncu faze (cilj)

P_PL = 'src/Tables/BikeRental/RentalPriceList.Table.al'
P_PC = 'src/Pages/BikeRental/RentalPrice/RentalPriceCard.Page.al'
P_PLP = 'src/Pages/BikeRental/RentalPrice/RentalPriceList.Page.al'
P_CU = 'src/Codeunits/RentalPriceCalculation.Codeunit.al'
P_RT = 'src/Tables/BikeRental/RentalType.Table.al'
P_RTC = 'src/Pages/BikeRental/RentalType/RentalTypeCard.Page.al'
P_RL = 'src/Tables/BikeRental/RentalLine.Table.al'
P_RH = 'src/Tables/BikeRental/RentalHeader.Table.al'
P_CARD = 'src/Pages/BikeRental/RentalCard.Page.al'
P_SUB = 'src/Pages/BikeRental/RentalLineSubpage.Page.al'
P_PS = 'src/PermissionSets/BSBikeRental.PermissionSet.al'


def rm_all(t, s, new, n):
    assert t.count(s) == n, f'{t.count(s)}x: {s[:80]!r}'
    return t.replace(s, new)


# ------------------------------------------------------------------ vmesna stanja (nazaj iz E)
# Rental Price List (tabela)
PL_4 = E[P_PL]                                                    # po 4.2.3 (LookupPageId)
PL_3 = rm_lines(PL_4, 'LookupPageId = "Rental Price List";', 'DrillDownPageId = "Rental Price List";')   # po 4.1.4
PL_2 = rm_label(PL_3, 'OverlappingPeriodErr')                     # po 4.1.3
PL_2 = rm_block(PL_2, 'local procedure CheckForOverlappingPeriod()')
PL_2 = rm_all(PL_2, '        CheckMandatoryFields();\n        CheckForOverlappingPeriod();\n',
              '        CheckMandatoryFields();\n', 2)
PL_1b = rm_block(PL_2, 'trigger OnInsert()')                      # po 4.1.2
PL_1b = rm_block(PL_1b, 'trigger OnModify()')
PL_1b = rm_block(PL_1b, 'local procedure CheckMandatoryFields()')
PL_1 = rm(PL_1b, '''

            trigger OnValidate()
            begin
                if ("Ending Date" <> 0D) and ("Starting Date" > "Ending Date") then
                    Error(StartingAfterEndingErr);
            end;''')                                              # po 4.1.1
PL_1 = rm(PL_1, '''

            trigger OnValidate()
            begin
                if ("Starting Date" <> 0D) and ("Ending Date" < "Starting Date") then
                    Error(EndingBeforeStartingErr);
            end;''')
PL_1 = rm(PL_1, '''

    var
        StartingAfterEndingErr: Label 'Starting Date cannot be after Ending Date.';
        EndingBeforeStartingErr: Label 'Ending Date cannot be before Starting Date.';''')

# Rental Type
RT_41 = rm_block(E[P_RT], 'field(7; "Rental Item No."')          # po 4.1.5

# Rental Line
RL_445 = rm_lines(E[P_RL], 'UpdateDailyRateForRentalDays();')     # po 4.4.5
RL_445 = rm_block(RL_445, 'local procedure UpdateDailyRateForRentalDays()')
RL_442 = rm_block(RL_445, 'local procedure ApplySalesPrice(')     # po 4.4.2
RL_442 = rm_label(RL_442, 'NoSalesPriceErr')
RL_442 = rm(RL_442, '''        if RentalType."Rental Item No." <> '' then
            ApplySalesPrice(RentalHeader, RentalType)
        else begin
            Validate("Line Discount %", 0);
            Validate("Daily Rate", GetDailyRateFromRentalPriceList(RentalHeader, RentalType));
        end;''', '''        Validate("Daily Rate", GetDailyRateFromRentalPriceList(RentalHeader, RentalType));''')
RL_433 = rm_block(RL_442, 'field(9; "Line Discount %"')           # po 4.3.3 (konec Naloge 4.3)
RL_433 = rm(RL_433, '''    local procedure CalculateLineAmount()
    var
        GrossAmount: Decimal;
    begin
        // Bruto znesek pred popustom
        GrossAmount := Round("Daily Rate" * "Rental Days");
        "Line Amount" := GrossAmount - Round(GrossAmount * "Line Discount %" / 100);
    end;''', '''    local procedure CalculateLineAmount()
    begin
        "Line Amount" := Round("Daily Rate" * "Rental Days");
    end;''')
RL_432 = rm_block(RL_433, 'procedure RecalculateDailyRate(')      # po 4.3.2
RL_431 = rm_label(RL_432, 'NoDailyRateErr')                       # po 4.3.1
RL_431 = rm_block(RL_431, 'local procedure GetDailyRateFromRentalPriceList(')
RL_431 = rm(RL_431, 'Validate("Daily Rate", GetDailyRateFromRentalPriceList(RentalHeader, RentalType));',
            'Validate("Daily Rate", RentalType."Daily Rate");')

# Rental Header in kartica izposoje
RH_43 = rm(E[P_RH], '''

            trigger OnValidate()
            begin
                if "Customer No." <> xRec."Customer No." then
                    RecalculateRentalLinePrices();
            end;''')
CARD_43 = rm(E[P_CARD], '''                field("Customer No."; Rec."Customer No.")
                {
                    ApplicationArea = All;

                    trigger OnValidate()
                    begin
                        CurrPage.Update();
                    end;
                }''', '''                field("Customer No."; Rec."Customer No.")
                {
                    ApplicationArea = All;
                }''')

# Permission set
PS_42 = permset(E[P_PS], 'codeunit "Rental Price Calculation" = X')

DOPOLNITEV = 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.'
PREVEDI = 'prevedite projekt. V oknu Problems ni napak.'
DODATNO_STAVEK = 'Korak je po nalogi neobvezen (DODATNO), vodnik pa ga izvede, ker ga referenčna rešitev vsebuje in ga kasnejše faze predpostavljajo.'


def faza(g):
    k = Koda(N)
    g.h1('FAZA 4 – Cenik')
    g.p('V tej fazi implementirate logiko cen, ki omogoča fleksibilno določanje cen izposoje.')
    g.p('Cena vrstice izposoje se do zdaj prepiše iz vrste kolesa (Daily Rate na Rental Type). Ob koncu te faze jo sistem poišče v sezonskem ceniku (nova tabela Rental Price List), za vrste koles s storitvenim artiklom pa v standardnih prodajnih cenikih Business Central, skupaj s popustom.')

    # ---------------------------------------------------------------- Naloga 4.1
    g.h2('Naloga 4.1:', 'Tabela Rental Price List')
    g.zahteve([
        'Podjetje želi omogočiti različne cene izposoje glede na sezono (npr. poletje, zima). Ustvariti je potrebno tabelo cenika, ki bo določala ceno izposoje glede na vrsto kolesa in časovno obdobje.',
        'Tabela mora vsebovati naslednja polja:',
        '- Code – oznaka cenika',
        '- Description – opis cenika',
        '- Rental Type Code – na katero vrsto kolesa se nanaša',
        '- Starting Date – začetek veljavnosti',
        '- Ending Date – konec veljavnosti',
        '- Daily Rate – cena na dan',
        'Pri implementaciji upoštevajte:',
        '- Code ne sme biti prazen,',
        '- Rental Type Code ne sme biti prazen,',
        '- Starting Date in Ending Date morata biti izpolnjena,',
        '- Starting Date mora biti manjši ali enak Ending Date,',
        '- Daily Rate ne sme biti negativen.',
        '- vrste kolesa ni mogoče izbrisati, če zanjo obstaja cenik (dopolnite kontrolo brisanja iz Naloge 1.1).',
        'DODATNO:',
        'Za isti Rental Type se obdobja ne smejo prekrivati (ne sme obstajati več cenikov za isto vrsto kolesa v istem časovnem obdobju).',
        '**Namig:** Preverite, ali že obstaja zapis z istim Rental Type Code, kjer velja:',
        '- obstoječi Starting Date je manjši ali enak novemu Ending Date',
        '- obstoječi Ending Date je večji ali enak novemu Starting Date',
        'Če tak zapis že obstaja, naj sistem prikaže napako, da za izbrano vrsto kolesa že obstaja veljaven cenik v tem časovnem obdobju. Kontrolo izvedite ob vstavljanju in ob spreminjanju zapisa, pri čemer trenutnega zapisa ne primerjajte samega s sabo.',
        '**Namig:** za hitro iskanje veljavnega cenika (Naloga 4.3) in preverjanje prekrivanja dodajte na tabelo ključ Rental Type Code, Starting Date, Ending Date.',
    ])
    g.p('Tabelo zgradite v štirih korakih: najprej polja in ključa, nato kontrolo datumov, obvezna polja in na koncu (DODATNO) prekrivanje obdobij. Kontrolo brisanja vrste kolesa dodate v Koraku 4.1.5. Lastnosti LookupPageId in DrillDownPageId tabela dobi šele v Koraku 4.2.3, ko seznam cenikov obstaja (enako kot v FAZI 1).')

    g.h3('4.1.1', 'Ustvarite tabelo Rental Price List s polji in ključema')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Tables/BikeRental/RentalPriceList.Table.al` s tabelo Rental Price List, šestimi polji, primarnim ključem in ključem za iskanje po vrsti kolesa in datumih.')
    g.lead('Zakaj:', 'pravila »Code in Rental Type Code ne smeta biti prazna« in »Daily Rate ne sme biti negativen« izvedete z lastnostmi polj (NotBlank, MinValue), kot v Nalogi 1.1. Drugi ključ je namig iz naloge.')
    k.code(g, P_PL, PL_1)
    g.lead('Razlaga:', '')
    g.bullets([
        'Ime tabele »Rental Price List« je enako imenu seznama, ki ga ustvarite v Nalogi 4.2. Tabela in stran imata ločena imenska prostora, zato se imeni ne bijeta.',
        '`TableRelation = "Rental Type".Code` na Rental Type Code – izbira vrste kolesa iz šifranta, kot na kolesu (Korak 1.2.2).',
        '`key(RentalTypeDate; "Rental Type Code", "Starting Date", "Ending Date")` – **sekundarni ključ**. Ni enoličen, ampak pomaga bazi, da hitro najde zapise, filtrirane po vrsti kolesa in datumih. Uporabljata ga iskanje veljavnega cenika (Naloga 4.3) in kontrola prekrivanja (Korak 4.1.4). Primarni ključ ostaja Code.',
        'NotBlank se preveri samo, ko uporabnik vnaša ali briše vrednost polja, zato ne prepreči shranjevanja cenika, v katerem polja sploh ne izpolni. Zato imata datuma brez NotBlank, obveznost vrste kolesa in obeh datumov pa preverite ob shranjevanju (Korak 4.1.3).',
    ])
    g.lead('Preverjanje:', DOPOLNITEV)

    g.h3('4.1.2', 'Dodajte kontrolo datumov')
    g.lead('Kaj naredite:', 'poljema Starting Date in Ending Date dodate trigger `OnValidate`, ki preveri vrstni red datumov, besedili napak pa zapišete v Label-a.')
    g.lead('Zakaj:', 'pravilo »Starting Date mora biti manjši ali enak Ending Date« je odvisno od dveh polj. Preverite ga ob spremembi katerega koli od njiju, kot pri datumih na glavi izposoje v FAZI 2.')
    k.code(g, P_PL, PL_1b)
    g.lead('Razlaga:', '')
    g.bullets([
        '`0D` je prazen datum. Kontrola se izvede samo, če je drugi datum že vnesen, zato lahko uporabnik datuma vnese v poljubnem vrstnem redu.',
        'Vsako polje ima svoje besedilo napake, ki pove, katera vrednost je napačna.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.1.3', 'Preverite obvezna polja ob vstavljanju in spreminjanju')
    g.lead('Kaj naredite:', 'tabeli dodate triggerja `OnInsert` in `OnModify`, ki pokličeta lokalno proceduro `CheckMandatoryFields`.')
    g.lead('Zakaj:', 'pravili »Rental Type Code ne sme biti prazen« in »Starting Date in Ending Date morata biti izpolnjena«. NotBlank se preveri le, ko uporabnik vrednost vnaša ali briše, zato cenik, v katerem polja sploh ne izpolni, prestrežete šele ob shranjevanju (kot pri kolesu v Koraku 1.2.3).')
    k.code(g, P_PL, PL_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnModify()` – izvede se tik preden se spremenjen zapis shrani v bazo. Na kartici Business Central zapis shrani ob vsaki spremembi polja, zato se kontrola izvede takoj po spremembi.',
        'Ker morata OnInsert in OnModify preveriti isto, je kontrola v eni proceduri, ki jo pokličeta oba triggerja. Tako je pravilo zapisano samo enkrat.',
        '`TestField("Starting Date")` – pri datumu preveri, da ni prazen (0D).',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.1.4', 'Preprečite prekrivanje obdobij (DODATNO)')
    g.lead('Kaj naredite:', 'dodate proceduro `CheckForOverlappingPeriod`, Label z besedilom napake in klic procedure v triggerjih OnInsert in OnModify.')
    g.lead('Zakaj:', 'za isto vrsto kolesa na isti dan sme veljati samo en cenik, sicer sistem v Nalogi 4.3 ne bi vedel, katero ceno uporabiti. ' + DODATNO_STAVEK)
    k.code(g, P_PL, PL_3)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Kontrola prekrivanja obdobij:** dve obdobji se prekrivata natanko takrat, ko se prvo začne najkasneje na zadnji dan drugega in se konča najzgodneje na prvi dan drugega (namig iz naloge). Primer: poletni cenik 1. 6.–31. 8. in nov cenik 1. 8.–30. 9. se prekrivata, ker je 1. 6. ≤ 30. 9. in 31. 8. ≥ 1. 8.',
        '`SetFilter("Starting Date", \'<=%1\', "Ending Date")` – filter z operatorjem: obdrži zapise, katerih Starting Date je manjši ali enak vrednosti, ki se vstavi na mesto `%1`. Podobno `\'>=%1\'` za večje ali enako. Vrednost se vstavi kot parameter, zato deluje z vsakim datumom ne glede na obliko zapisa.',
        '`SetFilter(Code, \'<>%1\', Code)` – izloči trenutni zapis, da ga ob spreminjanju ne primerjate samega s sabo (zahteva iz naloge).',
        'Če katerikoli od podatkov še manjka, procedura konča z `exit`. Manjkajoče podatke javi že `CheckMandatoryFields`, ki se izvede prej.',
        '`ExistingPriceList` je ločena spremenljivka tabele, v kateri iščete druge cenike. Polja brez predpone (`"Rental Type Code"`, `"Ending Date"` …) so polja trenutnega zapisa, ki ga uporabnik shranjuje.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.1.5', 'Preprečite brisanje vrste kolesa, ki ima cenik')
    g.lead('Kaj naredite:', 'triggerju `OnDelete` tabele Rental Type (Korak 1.2.4) dodate kontrolo cenika in nov Label.')
    g.lead('Zakaj:', 'zahteva »vrste kolesa ni mogoče izbrisati, če zanjo obstaja cenik«. Cenik brez vrste kolesa bi bil neuporaben.')
    k.code(g, P_RT, RT_41)
    g.lead('Razlaga:', '')
    g.bullets([
        'Kontrola je enaka kot za kolesa: filter na vrsto kolesa, `FindFirst` in napaka s kodo prvega najdenega cenika (%2).',
        'Najprej se preverijo kolesa, nato ceniki. Če vrsto uporabljata oboje, uporabnik dobi napako o kolesu.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    # ---------------------------------------------------------------- Naloga 4.2
    g.h2('Naloga 4.2:', 'Izdelava strani in Inicializacija podatkov')
    g.zahteve([
        'Ustvarite naslednje strani:',
        '- Rental Price List',
        '- Rental Price Card',
        'Na straneh mora biti omogočeno:',
        '- pregled obstoječih cenikov',
        '- vnos novih cenikov',
        '- urejanje obstoječih cenikov',
        '- odpiranje kartice iz seznama',
        'Pri implementaciji upoštevajte:',
        '- list stran naj prikazuje ključne podatke: Code, Description, Rental Type Code, Starting Date, Ending Date, Daily Rate',
        '- card stran naj vsebuje vsa polja iz tabele (obvezna polja naj bodo označena, zapis pa naj se shrani šele, ko so obvezna polja vnesena)',
        '- uporabnik mora iz list strani odpreti card stran',
        '**Namig:** lastnosti ShowMandatory in DelayedInsert.',
        'Po izdelavi strani vnesite testne podatke:',
        '- vsaj 3 različne cenike',
        '- z različnimi obdobji veljavnosti',
        '- za različne vrste koles',
    ])
    g.p('Kot v FAZI 1 najprej ustvarite kartico, nato seznam (CardPageId kaže na kartico) in na koncu tabelo povežete s seznamom. Obe strani sta v novi mapi `src/Pages/BikeRental/RentalPrice/`.')

    g.h3('4.2.1', 'Ustvarite stran Rental Price Card')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalPrice/RentalPriceCard.Page.al` s kartico cenika.')
    g.lead('Zakaj:', 'na kartici uporabnik vnaša in ureja cenik. Obvezna polja so označena z zvezdico, zapis pa se shrani šele, ko uporabnik zapusti kartico, torej ko so obvezna polja že vnesena (namig iz naloge).')
    k.code(g, P_PC, E[P_PC])
    g.lead('Razlaga:', '')
    g.bullets([
        '`DelayedInsert = true` in `ShowMandatory = true` poznate s kartice kolesa (Korak 1.3.4). Zvezdico imajo vsa štiri polja, ki jih preverjata NotBlank in `CheckMandatoryFields`.',
        'Daily Rate ni označen kot obvezen: cena 0 je dovoljena (npr. brezplačna izposoja v akciji).',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.2.2', 'Ustvarite stran Rental Price List')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalPrice/RentalPriceList.Page.al` s seznamom cenikov.')
    g.lead('Zakaj:', 'seznam prikazuje ključne podatke vseh cenikov, je samo za branje, odpira kartico izbranega cenika in z akcijo New kartico za nov cenik. Dosegljiv je preko iskalnika.')
    k.code(g, P_PLP, E[P_PLP])
    g.p('Stran ne uvaja novih pojmov: zgrajena je enako kot Rental Type List (Korak 1.3.2).')
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.2.3', 'Povežite tabelo Rental Price List s seznamom')
    g.lead('Kaj naredite:', 'tabeli Rental Price List dodate lastnosti `LookupPageId` in `DrillDownPageId`.')
    g.lead('Zakaj:', 'izbira in pregled cenikov iz drugih strani uporabljata vaš seznam (kot v Koraku 1.3.3).')
    k.code(g, P_PL, PL_4)
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.2.4', 'Dopolnite permission set')
    g.lead('Kaj naredite:', 'v permission set dodate pravice za novo tabelo in obe novi strani.')
    g.lead('Zakaj:', 'permission set mora pokrivati vse objekte rešitve. Codeunit iz Naloge 4.4 dodate, ko ga ustvarite (Korak 4.4.4).')
    k.code(g, P_PS, PS_42)
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.2.5', 'Objavite aplikacijo in vnesite cenike')
    g.lead('Kaj naredite:', 'aplikacijo objavite in preko strani Rental Price List vnesete štiri cenike za poletje in zimo.')
    g.p('Vnesite naslednje cenike. Kode in datume ohranite, ker jih uporablja preizkus v Nalogi 4.6:', keep_next=True)
    g.table([
        ('Code', 'Description', 'Rental Type Code', 'Starting Date', 'Ending Date', 'Daily Rate'),
        ('CITY-SUMMER', 'City bike summer 2026', 'CITY', '1. 6. 2026', '31. 8. 2026', '18'),
        ('MTB-SUMMER', 'Mountain bike summer 2026', 'MTB', '1. 6. 2026', '31. 8. 2026', '30'),
        ('MTB-WINTER', 'Mountain bike winter 2026/27', 'MTB', '1. 12. 2026', '28. 2. 2027', '20'),
        ('ROAD-SUMMER', 'Road bike summer 2026', 'ROAD', '1. 6. 2026', '31. 8. 2026', '35'),
    ], [1350, 2200, 1150, 1200, 1200, 1218])
    g.p('Osnovne cene vrst koles iz FAZE 1 (CITY 15, MTB 25, ROAD 30) veljajo v obdobjih brez cenika, npr. jeseni.')
    g.lead('Postopek:', '')
    g.numbered([
        'Objavite aplikacijo (Ctrl+F5).',
        'V iskalniku (Alt+Q) poiščite `Rental Price List` in odprite stran. Izberite akcijo **New**. Odpre se kartica Rental Price Card.',
        'Vnesite Code, Description, v polju Rental Type Code izberite vrsto kolesa, nato vnesite Starting Date, Ending Date in Daily Rate. Datume vnesite v obliki, ki jo uporablja vaš Business Central (npr. 01.06.2026).',
        'Kartico zaprite. Cenik se shrani.',
        'Ponovite za ostale tri cenike.',
    ])
    g.slika('4.2-a', 'Kartica Rental Price Card z označenimi obveznimi polji')
    g.slika('4.2-b', 'Seznam Rental Price List s štirimi ceniki')
    g.lead('Preverjanje:', 'na seznamu so štirje ceniki za tri vrste koles in dve obdobji. Iz seznama se odpre kartica izbranega cenika.')

    # ---------------------------------------------------------------- Naloga 4.3
    g.h2('Naloga 4.3:', 'Uporaba cenika')
    g.zahteve([
        'Pri izposoji se mora avtomatsko določiti pravilna cena. Dopolnite logiko izposoje tako, da:',
        '- se ob dodajanju vrstice izposoje (Rental Line) določi cena iz cenika',
        '- sistem poišče ustrezen cenik glede na: vrsto kolesa, datum izposoje',
        'Sistem mora poiskati cenik, ki izpolnjuje naslednje pogoje:',
        '- Rental Type Code = vrsta izbranega kolesa',
        '- Starting Date <= datum izposoje',
        '- Ending Date >= datum izposoje',
        'Če ustrezen cenik obstaja, naj sistem uporabi Daily Rate iz cenika. Če cenik ne obstaja, naj sistem uporabi osnovno ceno iz Rental Type.',
        'Pri implementaciji upoštevajte:',
        '- datum izposoje pridobite iz glave dokumenta (Rental Header → Rental Date),',
        '- cena naj se določi ob vnosu kolesa na vrstico izposoje,',
        '- po določitvi cene naj se ponovno izračuna tudi znesek vrstice (Line Amount).',
        '- ob spremembi datuma izposoje (Rental Date) na glavi naj se cene na obstoječih vrsticah ponovno določijo. To velja samo, dokler ima izposoja status Open.',
        'Sistem naj izpiše napako v naslednjih primerih:',
        '- če za izbrano vrstico ne obstaja glava izposoje (Rental Header),',
        '- če izbranega kolesa ni mogoče najti,',
        '- če izbrano kolo nima določene vrste kolesa,',
        '- če za izbrano vrsto kolesa ne obstaja niti veljaven cenik niti osnovna cena v tabeli Rental Type.',
    ])
    g.p('Ceno vrstice določa procedura `SetDailyRate` v tabeli Rental Line (FAZA 2), ki jo kliče trigger OnValidate polja Bicycle No. Napaki za neobstoječe kolo in kolo brez vrste že javlja ta trigger (FAZA 2). V tej nalogi proceduro najprej preoblikujete tako, da dobi glavo izposoje, nato dodate iskanje v ceniku in na koncu ponoven izračun cen ob spremembi datuma na glavi.')

    g.h3('4.3.1', 'Razdelite SetDailyRate na dve proceduri z istim imenom')
    g.lead('Kaj naredite:', 'v tabeli Rental Line proceduro `SetDailyRate(Bicycle)` zamenjate z dvema procedurama z istim imenom: prva poišče glavo izposoje, druga določi ceno za podano kolo in glavo.')
    g.lead('Zakaj:', 'za iskanje v ceniku potrebujete datum izposoje z glave. Ob vnosu kolesa vrstica glavo prebere sama, ob spremembi datuma na glavi (Korak 4.3.4) pa jo bo podala glava, ker nov datum takrat še ni shranjen. Obnašanje se v tem koraku še ne spremeni.')
    k.code(g, P_RL, RL_431)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Preobremenitev procedur** (overloading): v istem objektu sta lahko dve proceduri z istim imenom, če se razlikujeta po parametrih. Prevajalnik po podanih argumentih izbere pravo: `SetDailyRate(Bicycle)` pokliče prvo, `SetDailyRate(Bicycle, RentalHeader)` drugo. Klic v triggerju polja Bicycle No. ostane nespremenjen.',
        'Prva procedura prebere glavo izposoje in javi napako `RentalHeaderNotFoundErr` (Label iz FAZE 2), če glave ni (zahteva »če za izbrano vrstico ne obstaja glava izposoje«). Nato pokliče drugo.',
        'Parameter `RentalHeader: Record "Rental Header"` je brez `var`: procedura dobi kopijo zapisa, tudi z vrednostmi, ki še niso shranjene v bazo.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.3.2', 'Poiščite ceno v ceniku')
    g.lead('Kaj naredite:', 'dodate proceduro `GetDailyRateFromRentalPriceList`, ki vrne ceno iz veljavnega cenika ali iz vrste kolesa, Label `NoDailyRateErr` in ceno vrstice določite s to proceduro.')
    g.lead('Zakaj:', 'to je jedro Naloge 4.3: cenik, ki velja na datum izposoje, ima prednost pred osnovno ceno vrste kolesa.')
    k.code(g, P_RL, RL_432)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Vrnjena vrednost procedure:** zapis `: Decimal` za oklepajem parametrov pomeni, da procedura vrne decimalno število. Klic procedure lahko zato uporabite kot vrednost, npr. kot drugi argument v `Validate("Daily Rate", GetDailyRateFromRentalPriceList(…))`.',
        '`exit(RentalPriceList."Daily Rate")` – konča proceduro in vrne podano vrednost. Ko je cenik najden, se koda za `exit` ne izvede več.',
        'Filtri izvedejo pogoje iz naloge: ista vrsta kolesa, `Starting Date <= Rental Date` in `Ending Date >= Rental Date`. Ker se obdobja za isto vrsto ne prekrivajo (Korak 4.1.4), filtru ustreza največ en cenik.',
        'Če cenika ni, procedura vrne osnovno ceno iz Rental Type. Če je tudi ta 0, javi napako `NoDailyRateErr` (zadnja zahteva naloge).',
        '`Validate("Daily Rate", …)` sproži OnValidate polja Daily Rate, ki ponovno izračuna Line Amount (zahteva »po določitvi cene naj se ponovno izračuna tudi znesek vrstice«).',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.3.3', 'Omogočite ponoven izračun cene vrstice')
    g.lead('Kaj naredite:', 'tabeli Rental Line dodate javno proceduro `RecalculateDailyRate`, ki ponovno določi ceno vrstice za podano glavo izposoje.')
    g.lead('Zakaj:', 'glava izposoje bo ob spremembi datuma (naslednji korak) ponovno določila cene na vseh vrsticah. Procedura SetDailyRate je lokalna, zato glava potrebuje javno proceduro, ki jo lahko pokliče.')
    k.code(g, P_RL, RL_433)
    g.lead('Razlaga:', '')
    g.bullets([
        'Procedura brez `local` je javna: kliče jo lahko koda v drugih objektih, npr. `RentalLine.RecalculateDailyRate(Rec)` v tabeli Rental Header.',
        'Vrstica brez kolesa nima cene, zato procedura v tem primeru konča brez napake.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.3.4', 'Ob spremembi datuma izposoje ponovno določite cene')
    g.lead('Kaj naredite:', 'tabeli Rental Header dodate proceduro `RecalculateRentalLinePrices` in jo pokličete v triggerju OnValidate polja Rental Date, ko se datum spremeni.')
    g.lead('Zakaj:', 'zahteva »ob spremembi datuma izposoje na glavi naj se cene na obstoječih vrsticah ponovno določijo, samo dokler ima izposoja status Open«.')
    k.code(g, P_RH, RH_43)
    g.lead('Razlaga:', '')
    g.bullets([
        '`if "Rental Date" <> xRec."Rental Date"` – cene se ponovno določijo samo, če se je datum res spremenil.',
        '`FindSet(true)` – poišče zapise za branje in sprotno spreminjanje. Parameter `true` Business Centralu pove, da boste najdene zapise v zanki spreminjali (Modify).',
        '`RentalLine.RecalculateDailyRate(Rec)` – vrstici poda trenutno glavo `Rec` z novim datumom, ki v bazi še ni shranjen. Zato vrstica glave ne bere iz baze (glej Korak 4.3.1).',
        '`RentalLine.Modify(true)` sproži OnModify vrstice, ki preveri, da je izposoja odprta (FAZA 2). Ker procedura na začetku konča za vse statuse razen Open, do te napake ne pride.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.3.5', 'Osvežite kartico izposoje ob spremembi datuma')
    g.lead('Kaj naredite:', 'polju Rental Date na kartici izposoje dodate trigger `OnValidate`, ki osveži stran.')
    g.lead('Zakaj:', 'glava spremeni vrstice v bazi, podstran pa jih prikazuje iz svojega pomnilnika. `CurrPage.Update()` shrani glavo in osveži podstran, da uporabnik takoj vidi nove cene in skupni znesek.')
    k.code(g, P_CARD, CARD_43)
    g.lead('Preverjanje:', PREVEDI + ' Delovanje preizkusite v Nalogi 4.6.')

    # ---------------------------------------------------------------- Naloga 4.4
    g.h2('Naloga 4.4:', 'Uporaba prodajnih cenikov Business Central')
    g.zahteve([
        'DODATNO: Naloga 4.4 ni obvezna. Če je ne naredite, se cena vedno določa po pravilih iz Naloge 4.3, polji Rental Item No. in Line Discount % pa ne dodate. V Fazi 6 se v tem primeru vedno uporabi privzeti artikel iz Rental Setup, popusta pa ne prenašate.',
        'Podjetje želi cene in popuste izposoje voditi tudi v standardnih prodajnih cenikih Business Central (npr. posebne cene ali popusti za posamezno stranko). Dopolnite logiko izposoje tako, da lahko cena izposoje izhaja iz prodajne cene storitvenega artikla.',
        'Na tabelo Rental Type dodajte polje:',
        '- Rental Item No. – storitveni artikel za obračun izposoje (povezava na Item, samo tipa Service ali Non-Inventory); artikel in prodajni cenik v Business Central pripravite v Nalogi 4.5',
        'Na tabelo Rental Line dodajte polje:',
        '- Line Discount % – odstotek popusta na vrstici (od 0 do 100)',
        'Pri implementaciji upoštevajte:',
        '- logiko izračuna cene implementirajte v Codeunit-u Rental Price Calculation,',
        '- za izračun uporabite začasni (temporary) zapis Sales Header in Sales Line – standardna logika BC ob validaciji stranke, artikla in količine sama poišče ustrezno ceno in popust,',
        '- če ima vrsta izbranega kolesa izpolnjen Rental Item No., naj sistem ceno in popust pridobi iz prodajnih cenikov BC (glede na stranko, artikel, datum izposoje in število dni); stranka mora biti na glavi izposoje izpolnjena,',
        '- če Rental Item No. ni izpolnjen, naj se cena določi po pravilih iz Naloge 4.3, popust na vrstici pa naj bo 0,',
        '- ob spremembi števila dni (Rental Days) naj se cena ponovno izračuna, saj je lahko odvisna od količine,',
        '- ob vračilu (Process Return), ko se Rental Days ponovno izračunajo, naj se pri vrstah koles z artiklom ponovno izračuna tudi cena; pri ostalih vrstah cena ostane nespremenjena,',
        '- ob spremembi stranke (Customer No.) na glavi naj se cene na obstoječih vrsticah ponovno izračunajo (samo, dokler ima izposoja status Open),',
        '- znesek vrstice se izračuna kot: Daily Rate × Rental Days – popust (Line Discount %).',
        'Sistem naj izpiše napako, če za artikel vrste izbranega kolesa ni mogoče najti prodajne cene (prodajna cena ni večja od 0).',
    ])
    g.p('Vse korake te naloge vodnik izvede, ker jih referenčna rešitev vsebuje in jih FAZA 6 predpostavlja (prodajno naročilo uporabi artikel vrste kolesa in popust z vrstice). Najprej dodate obe novi polji, nato codeunit za izračun prodajne cene, ga uporabite v vrstici izposoje in na koncu dodate ponoven izračun ob spremembi števila dni in stranke. Process Return v codeunitu Rental Management ne potrebuje spremembe (Korak 4.4.6).')

    g.h3('4.4.1', 'Dodajte polje Rental Item No. na vrsto kolesa (DODATNO)')
    g.lead('Kaj naredite:', 'tabeli Rental Type dodate polje Rental Item No., kartici Rental Type Card pa isto polje v skupino Rental Info.')
    g.lead('Zakaj:', 'artikel poveže vrsto kolesa s prodajnimi ceniki Business Central. ' + DODATNO_STAVEK)
    k.code(g, P_RT, E[P_RT])
    k.code(g, P_RTC, E[P_RTC])
    g.lead('Razlaga:', '')
    g.bullets([
        '`Item` je standardna tabela artiklov Business Central. Na standardne tabele se v kodi sklicujete z imenom, enako kot na svoje (simboli so v mapi `.alpackages`).',
        '`TableRelation = Item."No." where(Type = filter(Service | "Non-Inventory"))` – relacija s pogojem. `filter(…)` dovoli več vrednosti, ločenih z `|` (»ali«). Izbira ponudi samo storitvene in nezalogovne artikle, saj izposoja ne zmanjšuje zaloge.',
        'Polje je neobvezno: vrste koles brez artikla se še naprej obračunajo po ceniku iz Naloge 4.3.',
        'ToolTip polja omenja tudi prodajna naročila, ki jih boste iz izposoj ustvarjali v FAZI 6.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.4.2', 'Dodajte popust na vrstico izposoje (DODATNO)')
    g.lead('Kaj naredite:', 'tabeli Rental Line dodate polje Line Discount % in popust upoštevate v izračunu zneska vrstice, podstrani Rental Line Subpage pa polje dodate pred Line Amount.')
    g.lead('Zakaj:', 'zahteva »znesek vrstice se izračuna kot Daily Rate × Rental Days – popust«. Polje mora obstajati, preden ga uporabi CalculateLineAmount, zato sta obe spremembi v istem koraku. ' + DODATNO_STAVEK)
    k.code(g, P_RL, RL_442)
    k.code(g, P_SUB, E[P_SUB])
    g.lead('Razlaga:', '')
    g.bullets([
        'Polje ima številko 9, ker številko 8 dobi polje Line Type v FAZI 6.',
        '`DecimalPlaces = 0 : 5` – polje prikaže najmanj 0 in največ 5 decimalnih mest (npr. 10 ali 12,5), kot standardno polje popusta v Business Central.',
        '`MaxValue = 100` – največja dovoljena vrednost, skupaj z `MinValue = 0` omeji popust na 0–100 %.',
        'Popust se izračuna od zaokroženega bruto zneska in se tudi sam zaokroži, zato je znesek vrstice vedno na cente natančen.',
        'Na podstrani je polje samo za branje (`Editable = false`): popust določi sistem iz prodajnega cenika ali ga nastavi na 0. Komentar v kodi to pove razvijalcu.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.4.3', 'Ustvarite codeunit Rental Price Calculation (DODATNO)')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Codeunits/RentalPriceCalculation.Codeunit.al` s codeunitom, ki za stranko, artikel, datum in število dni vrne prodajno ceno in popust iz prodajnih cenikov Business Central.')
    g.lead('Zakaj:', 'iskanje cen v prodajnih cenikih je zapleteno (stranka, skupine strank, obdobja, količine, najboljša cena). Namesto da ga programirate sami, uporabite standardno logiko prodajne vrstice (zahteva iz naloge). ' + DODATNO_STAVEK)
    k.code(g, P_CU, E[P_CU])
    g.lead('Razlaga:', '')
    g.bullets([
        '**Začasni zapis:** `Record "Sales Header" temporary` je spremenljivka, katere zapisi obstajajo samo v pomnilniku, dokler se koda izvaja. `Insert` in `Modify` ne pišeta v bazo, zato se v Business Central ne ustvari nobeno prodajno naročilo. Ime začasne spremenljivke se po dogovoru začne s `Temp`.',
        '**Standardne tabele v kodi:** Sales Header (glava prodajnega dokumenta) in Sales Line (prodajna vrstica) sta tabeli Business Central. Ko na prodajni vrstici z `Validate` nastavite artikel in količino, standardna koda sama poišče ceno in popust za stranko z glave, tako kot pri ročnem vnosu prodajnega naročila.',
        '**Izhodni parametri:** `var UnitPrice: Decimal` in `var LineDiscountPct: Decimal` sta parametra z `var`, zato procedura v njih vrne rezultat klicatelju. Tako ena procedura vrne dve vrednosti (vrnjena vrednost procedure je lahko samo ena).',
        '`Init()` – nastavi vsa polja zapisa na privzete vrednosti. Nato nastavite primarni ključ (Document Type, No. oziroma Document No., Line No.) in datume.',
        '`SetHideValidationDialog(true)` – standardna procedura glave prodajnega dokumenta, ki med validacijo izklopi vprašanja in opozorila uporabniku (npr. o kreditnem limitu stranke). Izračun cene teče v ozadju in ne sme ničesar spraševati.',
        '`Validate("Sell-to Customer No.", CustomerNo)` – izpolni glavo s podatki stranke (cenovna skupina, popustna skupina, cene z DDV ali brez …), ki jih iskanje cene potrebuje.',
        '`SetSalesHeader(TempSalesHeader)` – standardna procedura prodajne vrstice, ki ji poda glavo. Začasne glave vrstica ne more prebrati iz baze, zato ji jo podate neposredno.',
        '`Validate(Type, …)`, `Validate("No.", ItemNo)`, `Validate(Quantity, RentalDays)` – vrstica dobi artikel in količino (število dni). Ob validaciji količine standardna logika upošteva tudi količinske cene (Minimum Quantity).',
        'Število dni je najmanj 1, ker prodajna vrstica s količino 0 cene ne poišče.',
        'Procedura `GetSalesPrice` je javna in jo bo klicala tabela Rental Line, pomožni proceduri pa sta lokalni.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.4.4', 'Dodajte codeunit v permission set (DODATNO)')
    g.lead('Kaj naredite:', 'v permission set dodate pravico izvajanja za codeunit Rental Price Calculation.')
    g.lead('Zakaj:', 'permission set mora pokrivati vse objekte rešitve.')
    k.code(g, P_PS, E[P_PS])
    g.p('Začasni zapisi Sales Header in Sales Line ne potrebujejo pravic nad podatki, ker se ne zapišejo v bazo.')
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.4.5', 'Določite ceno iz prodajnega cenika (DODATNO)')
    g.lead('Kaj naredite:', 'tabeli Rental Line dodate proceduro `ApplySalesPrice`, ki pokliče codeunit Rental Price Calculation, Label `NoSalesPriceErr`, v proceduri `SetDailyRate` pa izberete način določanja cene glede na to, ali ima vrsta kolesa artikel.')
    g.lead('Zakaj:', 'zahtevi »če ima vrsta kolesa izpolnjen Rental Item No., naj sistem ceno in popust pridobi iz prodajnih cenikov BC« in »če Rental Item No. ni izpolnjen, naj se cena določi po pravilih iz Naloge 4.3, popust na vrstici pa naj bo 0«. ' + DODATNO_STAVEK)
    k.code(g, P_RL, RL_445)
    g.lead('Razlaga:', '')
    g.bullets([
        'Rdeče prečrtana vrstica v `SetDailyRate` se zamenja z rumenim blokom `if … else begin … end;`. V veji `else` je cena določena kot v Nalogi 4.3, popust pa je 0.',
        '`RentalHeader.TestField("Customer No.")` – brez stranke prodajne cene ni mogoče poiskati, zato sistem javi standardno napako, da mora imeti Customer No. na glavi izposoje vrednost.',
        'Klic `GetSalesPrice` je zaradi dolžine zapisan v več vrsticah. Argumenti so v istem vrstnem redu kot parametri procedure. Zadnja dva sta izhodna: po klicu sta v spremenljivkah `DailyRate` in `LineDiscountPct` cena in popust.',
        '`Validate("Daily Rate", DailyRate)` in `Validate("Line Discount %", LineDiscountPct)` ponovno izračunata znesek vrstice.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.4.6', 'Ob spremembi števila dni ponovno izračunajte ceno (DODATNO)')
    g.lead('Kaj naredite:', 'dodate proceduro `UpdateDailyRateForRentalDays` in jo pokličete v triggerju OnValidate polja Rental Days pred izračunom zneska.')
    g.lead('Zakaj:', 'prodajna cena je lahko odvisna od količine (npr. nižja cena od 7 dni naprej), zato se mora ob spremembi števila dni ponovno izračunati. Cena iz cenika Rental Price List je odvisna samo od datuma, zato se pri vrstah koles brez artikla ne spremeni. ' + DODATNO_STAVEK)
    k.code(g, P_RL, E[P_RL])
    g.lead('Razlaga:', '')
    g.bullets([
        'Procedura konča brez sprememb, če vrstica nima kolesa ali vrsta kolesa nima artikla. Sicer pokliče `SetDailyRate(Bicycle)`, ki prebere glavo iz baze in uporabi novo število dni.',
        '**Process Return ne potrebuje spremembe:** procedura ProcessReturn v codeunitu Rental Management (FAZA 2) nastavi dejansko število dni z `RentalLine.Validate("Rental Days", ActualRentalDays)`. Validate sproži OnValidate polja Rental Days in s tem `UpdateDailyRateForRentalDays`: pri vrstah koles z artiklom se cena ponovno izračuna glede na dejansko število dni, pri ostalih ostane nespremenjena (zahteva iz naloge). Ker ProcessReturn vrstico shrani z `Modify(false)`, se OnModify vrstice s kontrolo statusa Open ne izvede.',
    ])
    g.lead('Preverjanje:', PREVEDI)

    g.h3('4.4.7', 'Ob spremembi stranke ponovno izračunajte cene (DODATNO)')
    g.lead('Kaj naredite:', 'polju Customer No. v tabeli Rental Header dodate trigger `OnValidate`, ki ob spremembi stranke pokliče `RecalculateRentalLinePrices` (Korak 4.3.4), na kartici izposoje pa polju Customer No. trigger, ki osveži stran.')
    g.lead('Zakaj:', 'prodajna cena in popust sta lahko odvisna od stranke. Procedura RecalculateRentalLinePrices že upošteva samo odprte izposoje. ' + DODATNO_STAVEK)
    k.code(g, P_RH, E[P_RH])
    k.code(g, P_CARD, E[P_CARD])
    g.p('Triggerja ne uvajata novih pojmov: enaka sta kot pri polju Rental Date v Korakih 4.3.4 in 4.3.5.')
    g.lead('Preverjanje:', PREVEDI)

    # ---------------------------------------------------------------- Naloga 4.5
    g.h2('Naloga 4.5:', 'Storitveni artikel in prodajni cenik')
    g.zahteve([
        'Za preizkus Naloge 4.4 (in pozneje za prodajno naročilo v Fazi 6) potrebujete v Business Central storitveni artikel z mersko enoto za dan in prodajni cenik zanj. Merska enota, artikel in knjižne skupine so potrebni v vsakem primeru (Faza 6), prodajni cenik in polje Rental Item No. pa samo, če ste naredili Nalogo 4.4. Koraki:',
        '- Merska enota: v iskalniku odprite Units of Measure in preverite, ali enota za dan (npr. DAY) že obstaja. Če ne obstaja, jo dodajte (Code: DAY, Description: Day).',
        '- Storitveni artikel: odprite Items in z akcijo New ustvarite nov artikel. Če Business Central ponudi izbiro predloge, izberite predlogo za storitve. Izpolnite No. (npr. RENT-CITY), Description (npr. City bike rental), Type = Service in Base Unit of Measure = DAY. Ko nastavite osnovno mersko enoto, jo Business Central doda tudi med merske enote artikla (Item Units of Measure).',
        '- Knjižne skupine: na zavihku Costs & Posting nastavite Gen. Prod. Posting Group in VAT Prod. Posting Group. Izberite skupini, ki ju v Cronus bazi uporablja že obstoječi storitveni artikel. Brez knjižnih skupin prodajnega naročila v Fazi 6 ne boste mogli knjižiti.',
        '- DODATNO (Naloga 4.4): Prodajni cenik: odprite Sales Price Lists in z akcijo New ustvarite cenik. V glavi določite, za koga cenik velja (Assign-to Type, npr. All Customers ali Customer z izbrano stranko), in obdobje veljavnosti. Polje Defines nastavite na Price & Discount, če želite v vrstici vnesti ceno in popust. V vrstico dodajte artikel (Product Type = Item, Product No. = vaš artikel), mersko enoto DAY, ceno na dan (Unit Price) in po želji popust (Line Discount %). Za količinsko ceno dodajte še vrstico z Minimum Quantity (npr. nižja cena od 7 dni naprej). Na koncu cenik aktivirajte (Status = Active).',
        '- DODATNO (Naloga 4.4): artikel vnesite v polje Rental Item No. na izbrani vrsti kolesa. Za vrste koles brez artikla se cena še naprej določa po pravilih iz Naloge 4.3.',
        'Če v okolju namesto strani Sales Price Lists vidite star način vodenja cen (Sales Prices), v Feature Management vklopite funkcijo za novo izkušnjo prodajnih cen (New sales pricing experience).',
    ])
    g.p('Naloga nima kode: vse nastavite v Business Central. Vodnik pripravi en artikel, RENT-CITY za vrsto CITY. Vrsti MTB in ROAD ostaneta brez artikla, zato lahko v Nalogi 4.6 preizkusite oba načina določanja cene. Ko vrsta CITY dobi artikel, cenik CITY-SUMMER iz Koraka 4.2.5 zanjo ne velja več. Ostane pa v tabeli, zato vrste CITY še vedno ni mogoče izbrisati.')

    g.h3('4.5.1', 'Preverite mersko enoto DAY')
    g.lead('Kaj naredite:', 'preverite, ali v Business Central obstaja merska enota za dan, in jo po potrebi dodate.')
    g.lead('Postopek:', '')
    g.numbered([
        'V iskalniku (Alt+Q) poiščite `Units of Measure` in odprite stran.',
        'Poiščite vrstico s kodo DAY. Če obstaja, je korak končan.',
        'Če je ni, izberite akcijo **New** in vnesite Code `DAY` in Description `Day`. Stran zaprite.',
    ])
    g.lead('Preverjanje:', 'na strani Units of Measure je merska enota DAY.')

    g.h3('4.5.2', 'Ustvarite storitveni artikel RENT-CITY')
    g.lead('Kaj naredite:', 'ustvarite storitveni artikel za obračun izposoje mestnih koles z mersko enoto DAY in knjižnimi skupinami.')
    g.lead('Postopek:', '')
    g.numbered([
        'Najprej poiščite knjižni skupini: v iskalniku odprite `Items`, v seznamu nastavite filter Type = Service in odprite katerikoli obstoječi storitveni artikel. Na zavihku **Costs & Posting** si zapišite vrednosti **Gen. Prod. Posting Group** in **VAT Prod. Posting Group**. Kartico zaprite.',
        'Na seznamu Items izberite akcijo **New**. Če Business Central ponudi izbiro predloge, izberite predlogo za storitve (npr. SERVICE).',
        'Vnesite No. `RENT-CITY` in Description `City bike rental`.',
        'Preverite, da je Type = **Service**, in v polju **Base Unit of Measure** izberite `DAY`.',
        'Na zavihku **Costs & Posting** nastavite Gen. Prod. Posting Group in VAT Prod. Posting Group na vrednosti iz 1. točke, če ju predloga ni že izpolnila.',
        'Polje **Unit Price** na zavihku Prices & Sales pustite 0. Cena bo v prodajnem ceniku (naslednji korak), artikel brez cenika pa naj nima cene, da lahko preizkusite napako »ni prodajne cene«.',
        'Kartico zaprite.',
    ])
    g.slika('4.5-a', 'Kartica artikla RENT-CITY s Type = Service, Base Unit of Measure = DAY in knjižnima skupinama')
    g.lead('Preverjanje:', 'artikel RENT-CITY je na seznamu Items s tipom Service in osnovno mersko enoto DAY. Business Central je enoto DAY dodal med merske enote artikla (akcija Units of Measure na kartici artikla).')

    g.h3('4.5.3', 'Ustvarite prodajna cenika (DODATNO)')
    g.lead('Kaj naredite:', 'ustvarite dva prodajna cenika za artikel RENT-CITY: cenik za vse stranke s količinsko ceno in cenik s popustom za stranko 10000. Korak je po nalogi neobvezen (DODATNO), vodnik pa ga izvede za preizkus Naloge 4.4.')
    g.p('Pripravite naslednja cenika:', keep_next=True)
    g.table([
        ('Cenik', 'Assign-to Type', 'Assign-to No.', 'Defines', 'Minimum Quantity', 'Unit Price', 'Line Discount %'),
        ('Bike rental 2026', 'All Customers', '', 'Price & Discount', '0', '16', '0'),
        ('', '', '', '', '7', '12', '0'),
        ('Rental discount 10000', 'Customer', '10000', 'Discount', '0', '', '10'),
    ], [1700, 1250, 1000, 1350, 1050, 900, 1068])
    g.p('Obe vrstici prvega cenika in vrstica drugega imajo Product Type = Item, Product No. = RENT-CITY in Unit of Measure Code = DAY. Pri iskanju cene Business Central upošteva najnižjo veljavno ceno in najvišji veljavni popust: stranka 10000 dobi 10 % popusta, ostale stranke ne, od 7 dni naprej pa je cena 12 namesto 16.')
    g.lead('Postopek:', '')
    g.numbered([
        'V iskalniku poiščite `Sales Price Lists` in odprite stran. Če je ne najdete, glejte zadnji odstavek zahtev naloge (Feature Management).',
        'Izberite akcijo **New**. Code se izpolni iz številske serije. Vnesite Description `Bike rental 2026`.',
        'V glavi nastavite **Assign-to Type** = `All Customers`, **Starting Date** = 1. 1. 2026 (Ending Date pustite prazen) in **Defines** = `Price & Discount`.',
        'V vrstico vnesite Product Type `Item`, Product No. `RENT-CITY`, Unit of Measure Code `DAY`, Minimum Quantity `0` in Unit Price `16`.',
        'V drugo vrstico vnesite enako, le z Minimum Quantity `7` in Unit Price `12`.',
        'V glavi nastavite **Status** = `Active`. Če Business Central zahteva potrditev, jo potrdite. Cenik zaprite.',
        'Ustvarite drugi cenik: Description `Rental discount 10000`, Assign-to Type `Customer`, Assign-to No. `10000`, Starting Date 1. 1. 2026, Defines `Discount`. V vrstico vnesite Product Type `Item`, Product No. `RENT-CITY`, Unit of Measure Code `DAY` in Line Discount % `10`. Nastavite Status = `Active` in cenik zaprite.',
    ])
    g.slika('4.5-b', 'Prodajni cenik Bike rental 2026 z dvema vrsticama za RENT-CITY in statusom Active')
    g.lead('Preverjanje:', 'na strani Sales Price Lists sta oba cenika s statusom Active.')

    g.h3('4.5.4', 'Povežite vrsto kolesa CITY z artiklom (DODATNO)')
    g.lead('Kaj naredite:', 'na vrsti kolesa CITY izpolnite polje Rental Item No. Korak je po nalogi neobvezen (DODATNO), vodnik pa ga izvede za preizkus Naloge 4.4.')
    g.lead('Postopek:', '')
    g.numbered([
        'Če še niste, objavite aplikacijo (Ctrl+F5).',
        'Odprite Rental Type List in kartico vrste CITY.',
        'V skupini Rental Info v polju **Rental Item No.** odprite izbiro: seznam ponudi samo storitvene in nezalogovne artikle. Izberite `RENT-CITY`.',
        'Kartico zaprite.',
    ])
    g.slika('4.5-c', 'Kartica Rental Type Card za vrsto CITY z izpolnjenim poljem Rental Item No.')
    g.lead('Preverjanje:', 'vrsta CITY ima Rental Item No. = RENT-CITY, vrsti MTB in ROAD pa sta brez artikla.')

    # ---------------------------------------------------------------- Naloga 4.6
    g.h2('Naloga 4.6:', 'Preizkus faze 4')
    g.zahteve([
        'Pred preizkusom pripravite cenike iz Naloge 4.2 ter, če ste naredili Nalogo 4.4, storitveni artikel in prodajni cenik iz Naloge 4.5. Nato preverite:',
        '- Na Rental Price Card poskusite shraniti cenik brez vrste kolesa ali datumov, z začetnim datumom po končnem ali z negativno ceno – vsakič mora sistem javiti napako. Za isto vrsto kolesa vnesite dva cenika s prekrivajočima se obdobjema. Drugega ne sme biti mogoče shraniti, enako velja ob spremembi datumov obstoječega cenika.',
        '- Na odprti izposoji izberite kolo vrste brez artikla. Cena mora priti iz cenika, ki velja na datum izposoje, če takega cenika ni, pa iz Rental Type. Ko na glavi spremenite Rental Date v drugo obdobje, se morajo cene na vrsticah ponovno določiti.',
        '- Za vrsto kolesa brez veljavnega cenika in brez osnovne cene mora izbira kolesa javiti napako.',
        '- DODATNO (Naloga 4.4): izberite kolo vrste z nastavljenim artiklom (Naloga 4.5): cena in popust morata priti iz prodajnega cenika. Spremenite Rental Days čez mejo količinske cene in nato še stranko na glavi – cena se mora vsakič ponovno izračunati. Če na glavi ni stranke ali če za artikel ni prodajne cene, mora izbira takega kolesa javiti napako.',
        '- Na izposoji, ki ni v statusu Open, cen na vrsticah ni več mogoče spremeniti. DODATNO (Naloga 4.4): ob vračilu (Process Return) se pri vrstah koles z artiklom cena ponovno izračuna glede na dejansko število dni (količinske cene), pri ostalih vrstah pa ostane nespremenjena.',
    ])
    g.p('Pripravljeni so ceniki iz Koraka 4.2.5 ter artikel, prodajna cenika in artikel na vrsti CITY iz Naloge 4.5. Aplikacija mora biti objavljena z zadnjo kodo (Ctrl+F5). Za preizkus nastavite delovni datum na **15. 12. 2026**: ikona za nastavitve (zobnik) → **My Settings** → **Work Date**. Vsi datumi v nadaljevanju so izbrani glede na ta delovni datum in cenike. Datume vnašajte v obliki vaših nastavitev, v sporočilih napak pa se izpišejo v tej obliki.')
    g.p('Za izposoje potrebujete kolesa s statusom Available. Če je kolo iz navodil zaradi prejšnjih preizkusov izposojeno, izberite drugo kolo iste vrste.')

    g.h3('4.6.1', 'Kontrole na kartici cenika')
    g.numbered([
        'Odprite Rental Price List in izberite **New**. Vnesite Code `TEST-1` in kartico zaprite brez drugih podatkov: Business Central javi napako, da mora imeti Rental Type Code vrednost. Cenik se ne shrani. Če se kartica po napaki zapre, jo ponovno odprite z akcijo New in znova vnesite Code `TEST-1`.',
        'Izberite Rental Type Code `ROAD` in kartico zaprite brez datumov: Business Central javi napako, da mora imeti Starting Date vrednost. Če se kartica zapre, jo odprite z New in znova vnesite Code `TEST-1` in Rental Type Code `ROAD`.',
        'Vnesite Ending Date 30. 9. 2026 in nato Starting Date 1. 10. 2026: prikaže se napaka »Starting Date cannot be after Ending Date.« Vnesite Starting Date 1. 9. 2026 in nato Ending Date 31. 8. 2026: prikaže se napaka »Ending Date cannot be before Starting Date.«',
        'V Daily Rate vnesite `-5`: Business Central javi napako, da vrednost ne sme biti manjša od 0.',
        'Nastavite Starting Date 1. 9. 2026, Ending Date 30. 9. 2026, Daily Rate `32` in kartico zaprite: cenik TEST-1 se shrani (z ROAD-SUMMER se ne prekriva).',
        'Ustvarite nov cenik: Code `TEST-2`, Rental Type Code `ROAD`, Starting Date 1. 8. 2026, Ending Date 15. 9. 2026, Daily Rate `33`. Kartico zaprite: prikaže se napaka »A price list with an overlapping period already exists for ROAD.« Cenik se ne shrani.',
        'Odprite kartico cenika TEST-1 in spremenite Starting Date na 15. 8. 2026: prikaže se ista napaka, Starting Date ostane 1. 9. 2026.',
        'Cenik TEST-1 izbrišite (akcija Delete na seznamu).',
    ])
    g.slika('4.6-a', 'Napaka ob shranjevanju cenika s prekrivajočim se obdobjem')
    g.lead('Pričakovan rezultat:', 'cenika brez vrste kolesa ali datumov, z obrnjenimi datumi, z negativno ceno ali s prekrivajočim se obdobjem ni mogoče shraniti, niti ob vnosu niti ob spremembi.')

    g.h3('4.6.2', 'Cena iz cenika in ob spremembi datuma izposoje')
    g.numbered([
        'Odprite Rental List in z akcijo **New** ustvarite izposojo. Izberite stranko `10000`. Rental Date je 15. 12. 2026, Expected Return Date pustite prazen.',
        'V vrstico izberite kolo vrste MTB (npr. BIKE-003): Daily Rate je `20` (cenik MTB-WINTER), Rental Days 1, Line Discount % 0, Line Amount 20.',
        'V drugo vrstico izberite kolo vrste ROAD (BIKE-005): Daily Rate je `30` (osnovna cena vrste ROAD, ker cenik zanjo decembra ne velja).',
        'Na glavi spremenite Rental Date na 15. 7. 2026: cene na vrsticah se spremenijo na `30` (MTB-SUMMER) in `35` (ROAD-SUMMER), Total Amount na 65.',
        'Spremenite Rental Date na 15. 10. 2026: obe vrstici dobita osnovno ceno vrste kolesa, `25` in `30`.',
        'Izposojo obdržite za Korak 4.6.3.',
    ])
    g.slika('4.6-b', 'Kartica izposoje z vrsticama MTB in ROAD po spremembi Rental Date na poletni datum')
    g.lead('Pričakovan rezultat:', 'cena vrstice pride iz cenika, ki velja na datum izposoje, sicer iz Rental Type. Ob spremembi Rental Date se cene na vseh vrsticah ponovno določijo.')

    g.h3('4.6.3', 'Vrsta kolesa brez cene in brisanje vrste s cenikom')
    g.numbered([
        'Na Rental Type List ustvarite vrsto `TEST` (Description `Test`, Daily Rate 0), na Bicycle List pa kolo `BIKE-TEST` vrste TEST.',
        'Na izposoji iz Koraka 4.6.2 (Rental Date 15. 10. 2026) v novo vrstico izberite BIKE-TEST: prikaže se napaka »No valid price list exists for rental type TEST on 15.10.2026 and the rental type has no daily rate.« (datum v obliki vaših nastavitev). Vrstica se ne shrani.',
        'Kolo BIKE-TEST izbrišite.',
        'Na Rental Price List ustvarite cenik `TEST-PL` za vrsto TEST (1. 1. 2026–31. 12. 2026, Daily Rate 10).',
        'Na Rental Type List poskusite izbrisati vrsto TEST: prikaže se napaka »Rental type TEST cannot be deleted because it is used on price list TEST-PL.«',
        'Izbrišite cenik TEST-PL in nato vrsto TEST: zdaj se izbriše.',
    ])
    g.lead('Pričakovan rezultat:', 'kolesa vrste brez veljavnega cenika in brez osnovne cene ni mogoče dodati na izposojo, vrste kolesa s cenikom ni mogoče izbrisati.')

    g.h3('4.6.4', 'Cena iz prodajnega cenika (DODATNO)')
    g.numbered([
        'Ustvarite novo izposojo za stranko `10000` z Rental Date 15. 12. 2026 in Expected Return Date 18. 12. 2026.',
        'V vrstico izberite kolo vrste CITY (npr. BIKE-001): Rental Days je 3, Daily Rate `16`, Line Discount % `10`, Line Amount `43,20` (48 − 10 %).',
        'Na vrstici spremenite Rental Days na `7`: Daily Rate se spremeni na `12` (količinska cena), Line Amount na `75,60`.',
        'Na glavi spremenite Customer No. na `20000`: Line Discount % se spremeni na 0, Line Amount na `84,00`.',
        'Na glavi spremenite Rental Date na 15. 12. 2025: prikaže se napaka »No sales price was found for item RENT-CITY (rental type CITY).«, ker prodajna cenika veljata šele od 1. 1. 2026. Rental Date ostane 15. 12. 2026.',
        'Ustvarite še eno izposojo, ne da bi izbrali stranko, in v vrstico izberite kolo vrste CITY: Business Central javi napako, da mora imeti Customer No. na glavi izposoje vrednost. Izposojo brez vrstic izbrišite.',
    ])
    g.slika('4.6-c', 'Vrstica izposoje za kolo CITY s ceno in popustom iz prodajnega cenika')
    g.lead('Pričakovan rezultat:', 'za vrsto kolesa z artiklom cena in popust prideta iz prodajnih cenikov in se ponovno izračunata ob spremembi števila dni in stranke. Brez stranke ali prodajne cene izbira kolesa javi napako.')

    g.h3('4.6.5', 'Izposoja, ki ni odprta, in vračilo')
    g.numbered([
        'Ustvarite izposojo za stranko `10000` tako, da najprej spremenite Rental Date na 5. 12. 2026 in nato vnesete Expected Return Date 8. 12. 2026. Dodajte kolo vrste CITY (npr. BIKE-002) in kolo vrste MTB (npr. BIKE-004). Obe vrstici imata Rental Days 3. CITY: Daily Rate 16, popust 10 %, Line Amount 43,20. MTB: Daily Rate 20 (cenik MTB-WINTER), Line Amount 60.',
        'Izberite akcijo **Start Rental**. Status je Active. Polja glave in vrstic niso več urejljiva, zato Rental Date, stranke in cen ni mogoče spremeniti.',
        'Izberite akcijo **Process Return**. Actual Return Date je 15. 12. 2026, Rental Days na obeh vrsticah je 10.',
        'Vrstica CITY: Daily Rate se je ponovno izračunal na `12` (količinska cena od 7 dni), popust ostane 10 %, Line Amount je `108,00`. Vrstica MTB: Daily Rate ostane `20`, Line Amount je `200,00`.',
        'Izposojo iz Koraka 4.6.2 lahko izbrišete, saj je še odprta.',
    ])
    g.slika('4.6-d', 'Vrnjena izposoja z ponovno izračunano ceno vrstice CITY in nespremenjeno ceno vrstice MTB')
    g.lead('Pričakovan rezultat:', 'na izposoji, ki ni odprta, cen ni mogoče spremeniti. Ob vračilu se pri vrsti kolesa z artiklom cena ponovno izračuna glede na dejansko število dni, pri vrsti brez artikla pa ostane nespremenjena.')

    # ---------------------------------------------------------------- Povzetek
    g.h3plain('Povzetek faze 4')
    g.p('V FAZI 4 so nastali naslednji objekti:', keep_next=True)
    g.tree('''src/
├─ Codeunits/RentalPriceCalculation.Codeunit.al        (nov)
├─ Pages/BikeRental/RentalPrice/
│  ├─ RentalPriceCard.Page.al                         (nova)
│  └─ RentalPriceList.Page.al                         (nova)
└─ Tables/BikeRental/RentalPriceList.Table.al         (nova)''')
    g.p('Poleg tega ste dopolnili tabele Rental Type, Rental Line in Rental Header, strani Rental Type Card, Rental Card in Rental Line Subpage ter permission set. Vsebina vseh datotek se mora ujemati z mapo `koda_po_fazah/faza4`.')
    g.p('V naslednjih fazah boste te objekte dopolnili:', keep_next=True)
    g.bullets([
        'FAZA 5 (Naloga 5.3): trigger OnValidate polja Customer No. na glavi izposoje dobi še kontrolo največjega števila aktivnih izposoj stranke.',
        'FAZA 6 (Naloga 6.2): prodajno naročilo uporabi artikel iz Rental Item No. vrste kolesa (sicer privzeti artikel iz Rental Setup) in popust z vrstice.',
        'FAZA 6 (Naloga 6.4): vrstica izposoje dobi polje Line Type. Ceno iz cenika določajo samo vrstice izposoje, ne korekcije, zato procedure RecalculateDailyRate, UpdateDailyRateForRentalDays in RecalculateRentalLinePrices dobijo pogoj za Line Type.',
        'Tabela in strani cenika ter codeunit Rental Price Calculation se do konca ne spremenijo.',
    ])

    k.konec()
