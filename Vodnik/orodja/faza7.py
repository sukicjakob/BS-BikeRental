# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 7 – Integracije."""
from faze import STANJE, Koda, rm, rm_block, rm_lines, rm_label, rm_actions, permset

S = STANJE[6]   # stanje ob začetku faze
E = STANJE[7]   # stanje ob koncu faze (referenčna koda src/)

P_BAPI = 'src/APIs/BicycleAPI.Page.al'
P_RAPI = 'src/APIs/RentalAPI.Page.al'
P_XP = 'src/XMLports/BicycleImport.XmlPort.al'
P_BL = 'src/Pages/Bicycle/BicycleList.Page.al'
P_PS = 'src/PermissionSets/BSBikeRental.PermissionSet.al'

# Rental API: najprej brez triggerja OnAfterGetRecord (7.1.2), nato s CalcFields (7.1.3)
RAPI_1 = rm_block(E[P_RAPI], 'trigger OnAfterGetRecord()')

# XMLport: 7.2.1 shema, 7.2.2 preverjanje zapisov in števca, 7.2.3 povzetek uvoza
XP_2 = rm_block(E[P_XP], 'trigger OnPostXmlPort()')
XP_2 = '\n'.join(l for l in XP_2.split('\n') if 'ImportSummaryMsg: Label' not in l)
XP_1 = rm_block(XP_2, 'trigger OnBeforeInsertRecord()')
XP_1 = rm(XP_1, XP_1[XP_1.index('\n\n    // Kolo uvozimo'):XP_1.rindex('\n}')])

# Permission set: 7.1.4 API strani, 7.2.5 XMLport
PS_1 = permset(E[P_PS], 'xmlport "Bicycle Import" = X')

TEST_XML = '''<?xml version="1.0" encoding="UTF-8"?>
<Bicycles>
    <Bicycle>
        <No>TEST-BIKE-01</No>
        <RentalType>CITY</RentalType>
        <Description>Valid city bicycle</Description>
    </Bicycle>
    <Bicycle>
        <No>TEST-BIKE-01</No>
        <RentalType>CITY</RentalType>
        <Description>Duplicate bicycle number</Description>
    </Bicycle>
    <Bicycle>
        <No></No>
        <RentalType>MTB</RentalType>
        <Description>Blank bicycle number</Description>
    </Bicycle>
    <Bicycle>
        <No>TEST-BIKE-02</No>
        <RentalType>INVALID</RentalType>
        <Description>Invalid rental type</Description>
    </Bicycle>
    <Bicycle>
        <No>TEST-BIKE-03</No>
        <RentalType>MTB</RentalType>
        <Description>Valid mountain bicycle</Description>
    </Bicycle>
    <Bicycle>
        <No>TEST-BIKE-04</No>
        <RentalType>CITY</RentalType>
    </Bicycle>
</Bicycles>'''

BASE_LOC = 'http://{strežnik}:7048/{instanca}/api'
BASE_SAAS = 'https://api.businesscentral.dynamics.com/v2.0/{tenant}/{okolje}/api'
OWN = '/bsbikerental/rental/v1.0/companies({companyId})'


def faza(g):
    k = Koda(7)
    g.h1('FAZA 7 – Integracije')
    g.p('V tej fazi omogočite povezavo sistema z zunanjimi aplikacijami. Sistem bo omogočal dostop do podatkov preko API in uvoz podatkov iz datoteke.')
    g.p('V fazi ustvarite tri nove objekte: dve API strani (kolesa in izposoje) in XMLport za uvoz koles. Seznam koles dobi akcijo za uvoz, permission set pa nove objekte. Nato API preizkusite z orodjem Postman, na koncu pa preizkusite še uvoz, pravice in celotno rešitev od začetka do konca. Po zadnjem koraku te faze je vaš projekt enak referenčni rešitvi.')

    # ---- Naloga 7.1
    g.h2('Naloga 7.1:', 'API Page')
    g.zahteve([
        'Zunanji sistemi (npr. spletna aplikacija ali mobilna aplikacija) morajo imeti dostop do podatkov o kolesih. Ustvariti je potrebno API page, ki omogoča dostop do podatkov o kolesih preko REST API. API mora omogočati:',
        '- pregled podatkov o kolesih',
        '- dostop do podatkov preko HTTP (GET zahteva)',
        'API naj vključuje naslednja polja:',
        '- No.',
        '- Description',
        '- Status',
        '- Rental Type',
        'Pri implementaciji upoštevajte:',
        '- uporabite PageType = API',
        '- omogočite samo branje podatkov (GET)',
        '- onemogočite spreminjanje podatkov (insert, modify, delete = false)',
        '- nastavite: API Publisher, API Group, API Version (npr. bsbikerental, rental, v1.0) ter EntityName in EntitySetName (npr. bicycle, bicycles)',
        '- kot ključ uporabite SystemId in ga v API vključite kot polje id',
        '**Namig:** lastnosti InsertAllowed, ModifyAllowed in DeleteAllowed = false, DataAccessIntent = ReadOnly in ODataKeyFields = SystemId.',
        'Delovati mora:',
        '- API vrne seznam koles',
        '- podatki so pravilno prikazani',
        '- API je dostopen preko URL-ja',
        'DODATNO: na enak način pripravite še API page za izposoje (Rental Header, npr. entiteta rentals), ki vključuje polja No., Customer No., Rental Date, Expected Return Date, Actual Return Date, Status in Total Amount. Ker je Total Amount FlowField, ga morate za vsak zapis izračunati (CalcFields).',
    ])
    g.p('V tej nalogi API strani samo napišete in prevedete. Da API vrne seznam koles in je dostopen preko URL-ja, preverite v Nalogi 7.3, ko aplikacijo objavite in pošljete prve zahteve.')

    g.h3('7.1.1', 'Ustvarite API stran Bicycle API')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/APIs/BicycleAPI.Page.al` s stranjo Bicycle API, ki zunanjim sistemom ponudi seznam koles samo za branje.')
    g.lead('Zakaj:', 'API stran je vmesnik REST, preko katerega zunanja aplikacija z zahtevo HTTP GET prebere podatke iz Business Central. Vse zahteve naloge (samo branje, ključ SystemId, imena v URL-ju) izvedete z lastnostmi strani, brez kode.')
    k.code(g, P_BAPI, E[P_BAPI])
    g.lead('Razlaga:', '')
    g.bullets([
        '**API stran** (`PageType = API`) ni namenjena uporabniku v Business Central: ne pojavi se v iskalniku in nima akcij. Business Central jo samodejno ponudi kot spletno storitev REST (protokol OData v4), ki vrača podatke v obliki JSON. Zato na API strani ne potrebujete lastnosti ApplicationArea, UsageCategory in ToolTip.',
        '`APIPublisher`, `APIGroup`, `APIVersion` – trije deli naslova (URL) vašega API: `…/api/bsbikerental/rental/v1.0/…`. Zapišete jih z malimi črkami brez presledkov. Različica ima obliko `v1.0` (ali `beta`); ko API kasneje spremenite tako, da stari odjemalci ne bi več delovali, ustvarite novo stran z višjo različico.',
        '`EntityName` in `EntitySetName` – ime ene entitete (`bicycle`) in ime zbirke (`bicycles`). Ime zbirke je zadnji del URL-ja, na katerega pošljete zahtevo. `EntityCaption` in `EntitySetCaption` sta napisa, ki ju prikažejo orodja, ki API uporabljajo (npr. Power Automate).',
        '`InsertAllowed`, `ModifyAllowed`, `DeleteAllowed = false` – stran ne dovoli vstavljanja, spreminjanja in brisanja zapisov. Na API strani to pomeni, da zahteve POST, PATCH in DELETE vrnejo napako. Lastnosti InsertAllowed in DeleteAllowed poznate iz FAZE 2, ModifyAllowed deluje enako za spreminjanje.',
        '`ODataKeyFields = SystemId` – ključ, s katerim odjemalec naslovi posamezen zapis, npr. `…/bicycles(<id>)`. **SystemId** je sistemsko polje tipa GUID, ki ga Business Central samodejno doda vsaki tabeli. Je enolično in se ne spremeni, tudi če se spremeni primarni ključ (npr. številka kolesa), zato je primernejše za zunanje sisteme kot No.',
        '`DataAccessIntent = ReadOnly` – stran podatke samo bere. Business Central lahko take zahteve izvede na kopiji baze, namenjeni samo branju, in s tem ne obremenjuje glavne baze. Pisanje na taki strani ni mogoče.',
        '`Editable = false` – kot na seznamih iz FAZE 1: nobeno polje ni urejljivo. Skupaj s tremi lastnostmi `…Allowed` je API v celoti samo za branje.',
        '`field(id; Rec."SystemId")` – ime kontrole polja (`id`, `no`, `rentalType` …) je ime lastnosti v odgovoru JSON. Na API straneh imena zapisujete v slogu **camelCase**: prva beseda z malo, vsaka naslednja z veliko začetnico, brez presledkov in pik. Polje Rental Type Code je zato v API `rentalType`, polje SystemId pa `id` (zahteva naloge).',
        '`DelayedInsert` – API strani, ki dovoljujejo vstavljanje, imajo običajno `DelayedInsert = true`, da se zapis vstavi šele, ko so prebrane vse vrednosti iz zahteve. Vaša stran vstavljanja ne dovoli, zato lastnosti ne potrebuje.',
    ])
    g.p('API strani so v mapi `src/APIs`. Stran Bicycle API ima ID 50109, stran Rental API v naslednjem koraku pa ID 50117, enako kot v referenčni rešitvi.')
    g.lead('Preverjanje:', 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.')

    g.h3('7.1.2', 'Ustvarite API stran Rental API (DODATNO)')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/APIs/RentalAPI.Page.al` s stranjo Rental API, ki ponudi glave izposoj samo za branje.')
    g.lead('Zakaj:', 'zahteva DODATNO iz naloge. Po nalogi je neobvezna, vodnik pa jo izvede, ker jo vsebuje referenčna rešitev in jo Naloga 7.3 in preizkus v Nalogi 7.4 predpostavljata. Stran ima enake lastnosti kot Bicycle API, le entiteta je `rental` oziroma `rentals`, izvorna tabela pa Rental Header.')
    k.code(g, P_RAPI, RAPI_1)
    g.lead('Razlaga:', '')
    g.bullets([
        'Stran nima novih pojmov. Lastnosti so zapisane v drugem vrstnem redu kot na strani Bicycle API in brez praznih vrstic: vrstni red lastnosti na prevajanje ne vpliva, vodnik ga zapisuje enako kot referenčna rešitev.',
        'Obe API strani imata enak APIPublisher, APIGroup in APIVersion, zato sta v istem API: `…/api/bsbikerental/rental/v1.0/companies(…)/bicycles` in `…/rentals`.',
        '`field(id; Rec.SystemId)` – tu je SystemId zapisan brez narekovajev, ker je enobesedno ime (kot Description v Koraku 1.3.4).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('7.1.3', 'Izračunajte Total Amount za vsako izposojo (DODATNO)')
    g.lead('Kaj naredite:', 'strani Rental API dodate trigger `OnAfterGetRecord`, ki za vsak zapis izračuna FlowField Total Amount.')
    g.lead('Zakaj:', 'Total Amount je FlowField (FAZA 2): njegova vrednost ni shranjena v tabeli, ampak se izračuna iz vrstic izposoje. Na običajni strani Business Central FlowField, ki je prikazan na strani, izračuna sam. Na API strani ga izračunate izrecno, kot zahteva naloga, sicer bi lahko API vračal vrednost 0.')
    k.code(g, P_RAPI, E[P_RAPI])
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnAfterGetRecord()` – trigger strani, ki se izvede za vsak zapis, ko ga stran prebere iz baze, preden ga prikaže oziroma pošlje odjemalcu. Na API strani se izvede za vsak zapis v odgovoru.',
        '`Rec.CalcFields("Total Amount")` – izračuna vrednost FlowFielda za trenutni zapis (vsoto Line Amount vseh vrstic izposoje). Brez klica CalcFields ima FlowField v spremenljivki zapisa vrednost 0.',
        'Trigger je zapisan za razdelkom `layout`, tik pred zaključnim zavitim oklepajem strani.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('7.1.4', 'Dopolnite permission set z API stranema')
    g.lead('Kaj naredite:', 'v permission set dodate pravico izvajanja za strani Bicycle API in Rental API.')
    g.lead('Zakaj:', 'tudi API strani so objekti rešitve. Uporabnik, s katerim se zunanji sistem prijavi, mora imeti pravico izvajanja strani, sicer API vrne napako o manjkajočih pravicah. Vnosa sta razvrščena po abecedi med ostale strani.')
    k.code(g, P_PS, PS_1)
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ---- Naloga 7.2
    g.h2('Naloga 7.2:', 'XMLport')
    g.zahteve([
        'Podatke o kolesih mora biti mogoče uvoziti iz zunanje datoteke. Potrebno je ustvariti XMLport, ki omogoča uvoz podatkov o kolesih. XML mora vsebovati naslednje podatke:',
        '- No.',
        '- Rental Type',
        '- Description',
        'Struktura datoteke: korenski element <Bicycles>, za vsako kolo element <Bicycle> s podelementi <No>, <RentalType> in <Description>. Element <Description> ni obvezen.',
        'Pri implementaciji:',
        '- XMLport naj omogoča uvoz podatkov (Import)',
        '- ob uvozu ustvarite nov zapis kolesa',
        '- preverite, ali vrsta kolesa obstaja v sistemu',
        '- če zapis ni veljaven, ga preskočite (ne ustavite celotnega uvoza)',
        '- zapis brez številke kolesa (No.) je neveljaven',
        '- kolo, ki v sistemu že obstaja, naj se preskoči',
        '- novo uvoženo kolo naj ima status Available',
        '- če opis v datoteki ni podan, naj se prenese opis vrste kolesa',
        '- na strani Bicycle List dodajte akcijo Import Bicycles, ki zažene XMLport',
        '- po končanem uvozu naj se prikaže povzetek s številom uvoženih in preskočenih koles',
        'Za testiranje pripravite XML datoteko z veljavnimi in neveljavnimi zapisi (podvojena številka kolesa, prazna številka, neobstoječa vrsta kolesa) in preverite, ali povzetek uvoza ustreza pričakovanju.',
    ])
    g.p('XMLport zgradite v treh korakih: najprej shemo datoteke, nato preverjanje zapisov in na koncu povzetek uvoza. Akcijo Import Bicycles dodate šele, ko XMLport obstaja, sicer se projekt ne bi prevedel. Testno datoteko pripravite v zadnjem koraku naloge, uvoz pa preizkusite v Nalogi 7.4.')

    g.h3('7.2.1', 'Ustvarite XMLport Bicycle Import s shemo datoteke')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/XMLports/BicycleImport.XmlPort.al` z XMLportom, ki opisuje strukturo datoteke XML in vsak element `<Bicycle>` prenese v nov zapis tabele Bicycle.')
    g.lead('Zakaj:', '**XMLport** je objekt AL za uvoz in izvoz podatkov v obliki XML (ali besedilnih datotek). V razdelku `schema` opišete strukturo datoteke, Business Central pa sam prebere datoteko in vrednosti elementov prepiše v polja zapisov. Ta korak izvede strukturo iz naloge, pravila veljavnosti pa dodate v naslednjem koraku.')
    k.code(g, P_XP, XP_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`xmlport 50100 "Bicycle Import"` – XMLporti imajo svoje zaporedje ID-jev, zato je to prvi XMLport v obsegu 50100–50149.',
        '`Direction = Import` – XMLport samo uvaža (možnosti so še Export in Both). `Format = Xml` – datoteka je v obliki XML (možnost je še npr. VariableText za datoteke CSV).',
        '`schema` – drevo elementov, ki ustreza strukturi datoteke. Zamiki v kodi sledijo gnezdenju elementov v datoteki.',
        '`textelement(Bicycles)` – element, ki ni povezan s tabelo. Tu je to korenski element `<Bicycles>`, ki samo združuje kolesa.',
        '`tableelement(BicycleRecord; Bicycle)` – element, ki ustreza enemu zapisu tabele Bicycle. `BicycleRecord` je ime spremenljivke zapisa, ki jo XMLport ustvari sam in jo lahko uporabljate v kodi XMLporta. Element se lahko v datoteki ponovi poljubnokrat: za vsak `<Bicycle>` XMLport pripravi nov prazen zapis.',
        '`XmlName = \'Bicycle\'` – ime elementa v datoteki. Brez te lastnosti bi bilo ime elementa enako imenu v AL (`BicycleRecord`).',
        '`fieldelement(No; BicycleRecord."No.")` – element `<No>`, katerega vrednost XMLport prepiše v polje No. zapisa. Ime elementa je hkrati ime v datoteki, zato je `No` brez pike (pika v imenu elementa XML ni primerna).',
        '`FieldValidate = No` – vrednost se v polje prepiše kot z `:=`, brez triggerja OnValidate in brez preverjanja TableRelation. Privzeto XMLport vrednost polja potrdi (Validate). Pri neobstoječi vrsti kolesa bi to javilo napako in ustavilo celoten uvoz, naloga pa zahteva, da se neveljaven zapis samo preskoči. Zato vrednosti prevzamete brez potrditve, veljavnost pa preverite sami (Korak 7.2.2).',
        '`MinOccurs = Zero` – element v datoteki ni obvezen (privzeta vrednost `Once` pomeni, da mora element obstajati natanko enkrat). Brez te lastnosti bi kolo brez `<Description>` povzročilo napako.',
        '**AutoSave**, **AutoReplace**, **AutoUpdate** – lastnosti elementa tableelement, ki jih ne nastavite, ker so privzete vrednosti prave: `AutoSave = true` pomeni, da XMLport po branju vsakega elementa `<Bicycle>` zapis sam vstavi v tabelo; `AutoReplace = false` in `AutoUpdate = false` pomenita, da obstoječega zapisa ne zamenja in ne posodobi. Zapis z obstoječo številko kolesa bi zato javil napako, da zapis že obstaja, in ustavil uvoz. Tudi to preprečite v naslednjem koraku.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('7.2.2', 'Preverite vsak zapis pred vstavljanjem')
    g.lead('Kaj naredite:', 'elementu `BicycleRecord` dodate trigger `OnBeforeInsertRecord`, XMLportu pa lokalno proceduro `CanImportBicycle` in števca uvoženih in preskočenih koles.')
    g.lead('Zakaj:', 'pravila naloge: zapis brez številke, kolo, ki že obstaja, in kolo z neobstoječo vrsto se preskočijo, uvoz pa se nadaljuje. Novo kolo dobi status Available, kolo brez opisa pa opis vrste kolesa. Števca potrebujete za povzetek v Koraku 7.2.3.')
    k.code(g, P_XP, XP_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnBeforeInsertRecord()` – trigger elementa tableelement. Izvede se, ko so prebrani vsi podelementi enega `<Bicycle>`, tik preden XMLport zapis vstavi v tabelo. Je pravo mesto za preverjanje celotnega zapisa. Elementi imajo še druge triggerje, npr. `OnAfterAssignVariable` na elementu fieldelement (izvede se, ko je vrednost enega elementa prepisana v polje) in `OnAfterInsertRecord` (po vstavljanju). Tu jih ne potrebujete.',
        '`currXMLport.Skip()` – trenutni zapis se ne vstavi, uvoz pa se nadaljuje z naslednjim elementom `<Bicycle>`. `currXMLport` je trenutni XMLport (podobno kot `CurrPage` na strani). Za Skip() trigger končate z `exit`, da se ostala koda ne izvede.',
        '`SkippedCount += 1` – operator `+=` prišteje vrednost k spremenljivki; enako kot `SkippedCount := SkippedCount + 1`.',
        '`local procedure CanImportBicycle(var BicycleRentalType: Record "Rental Type"): Boolean` – `: Boolean` za oklepajem pomeni, da procedura vrne vrednost tipa Boolean, zato jo lahko uporabite v pogoju `if not CanImportBicycle(…)`. `exit(false)` proceduro konča in vrne `false`. Parameter `var` vrne kličočemu triggerju prebrano vrsto kolesa, da iz nje prepiše opis.',
        '`exit(BicycleRentalType.Get(BicycleRecord."Rental Type Code"))` – vrne rezultat branja vrste kolesa: `true`, če vrsta obstaja, sicer `false`. Neobstoječa ali prazna vrsta kolesa zapis torej preskoči.',
        '`ExistingBicycle.Get(BicycleRecord."No.")` – preverjanje, ali kolo že obstaja, uporablja ločeno spremenljivko. Spremenljivke `BicycleRecord` ne smete brati z Get, ker vsebuje zapis iz datoteke, ki ga XMLport še vstavlja.',
        'Status nastavite z neposredno dodelitvijo (`:=`). Opis iz datoteke ostane, če je podan; sicer se prepiše opis vrste kolesa.',
        '`var` na koncu XMLporta – globalni spremenljivki `ImportedCount` in `SkippedCount` obstajata ves čas izvajanja XMLporta, zato štejeta vse zapise datoteke.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('7.2.3', 'Prikažite povzetek uvoza')
    g.lead('Kaj naredite:', 'XMLportu dodate trigger `OnPostXmlPort`, ki po končanem uvozu prikaže sporočilo s številom uvoženih in preskočenih koles, besedilo sporočila pa zapišete v Label.')
    g.lead('Zakaj:', 'zahteva naloge »po končanem uvozu naj se prikaže povzetek s številom uvoženih in preskočenih koles«.')
    k.code(g, P_XP, E[P_XP])
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnPostXmlPort()` – trigger XMLporta, ki se izvede enkrat, ko je obdelana celotna datoteka. Njegov par je `OnPreXmlPort`, ki se izvede pred začetkom.',
        '`Message(ImportSummaryMsg, ImportedCount, SkippedCount)` – prikaže informativno sporočilo z gumbom OK. Za razliko od Error ne prekine izvajanja in ne razveljavi sprememb. Parametra se vstavita na mesti %1 in %2. Končnica `Msg` v imenu Label-a pove, da gre za sporočilo.',
        '`GuiAllowed()` – vrne `true`, če koda teče v uporabniškem vmesniku. Če XMLport zažene koda brez uporabnika (npr. spletna storitev ali čakalna vrsta opravil), sporočila ni komu prikazati, zato se ne prikaže.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('7.2.4', 'Dodajte akcijo Import Bicycles na seznam koles')
    g.lead('Kaj naredite:', 'strani Bicycle List dodate razdelek `actions` z akcijo Import Bicycles, ki zažene XMLport, in akcijo promovirate.')
    g.lead('Zakaj:', 'zahteva naloge »na strani Bicycle List dodajte akcijo Import Bicycles, ki zažene XMLport«. XMLport že obstaja, zato se projekt po tem koraku prevede.')
    k.code(g, P_BL, E[P_BL])
    g.lead('Razlaga:', '')
    g.bullets([
        '`Xmlport.Run(Xmlport::"Bicycle Import", true, true)` – zažene XMLport. Drugi parameter (`true`) pomeni, da se uporabniku prikaže okno pred zagonom: pri uvozu v brskalniku je to okno za izbiro in nalaganje datoteke. Tretji parameter (`true`) pomeni uvoz (`false` bi pomenil izvoz).',
        '`CurrPage.Update(false)` – po uvozu osveži seznam, da so nova kolesa takoj vidna.',
        '`Image = Import` – ikona akcije. `area(Promoted)` z `group(Category_Process)` in `actionref` akcijo prikaže v skupini Process v vrstici z akcijami, enako kot akcije na kartici izposoje (FAZA 2).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('7.2.5', 'Dopolnite permission set z XMLportom')
    g.lead('Kaj naredite:', 'v permission set dodate pravico izvajanja XMLporta Bicycle Import.')
    g.lead('Zakaj:', 'XMLport je zadnji novi objekt rešitve. Uporabnik brez pravice izvajanja XMLporta akcije Import Bicycles ne bi mogel uporabiti. Vnos za XMLport je med vnosi za codeunite in strani, kot ga razvrsti ukaz `AL: Generate permission set containing current extension objects`.')
    k.code(g, P_PS, E[P_PS])
    g.p('Permission set zdaj pokriva vse objekte rešitve. Preizkusite ga v Nalogi 7.4.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak. Nato aplikacijo objavite (Ctrl+F5), odprite Bicycle List in preverite, da je v vrstici z akcijami (skupina Process) akcija Import Bicycles. Akcije še ne zaženite, testno datoteko pripravite v naslednjem koraku.')
    g.slika('7.2-a', 'Seznam Bicycle List z akcijo Import Bicycles v vrstici z akcijami')

    g.h3('7.2.6', 'Pripravite testno datoteko XML')
    g.lead('Kaj naredite:', 'ustvarite datoteko `BicycleImportTest.xml` z veljavnimi in neveljavnimi zapisi in vnaprej določite, kakšen mora biti povzetek uvoza.')
    g.lead('Zakaj:', 'zahteva naloge: datoteka mora vsebovati podvojeno številko kolesa, prazno številko in neobstoječo vrsto kolesa. Ker pričakovani rezultat določite pred uvozom, lahko v Nalogi 7.4 preverite, ali XMLport deluje pravilno.')
    g.lead('Postopek:', '')
    g.numbered([
        'V VS Code izberite **File → New Text File** in vpišite spodnjo vsebino.',
        'Datoteko shranite (Ctrl+S) z imenom `BicycleImportTest.xml` zunaj mape projekta, npr. na namizje. Datoteka ni del razširitve in je prevajalnik ne potrebuje. VS Code jo shrani v kodiranju UTF-8, kot je navedeno v prvi vrstici datoteke.',
    ])
    g.p('Vsebina datoteke `BicycleImportTest.xml`:', keep_next=True)
    g.tree(TEST_XML)
    g.p('Pričakovani rezultat uvoza ob predpostavki testnih podatkov iz FAZE 1 (vrsti CITY z opisom City bike in MTB obstajata, vrsta INVALID in kolesa TEST-BIKE-… ne obstajajo):', keep_next=True)
    g.table([
        ('Zapis', 'No.', 'RentalType', 'Rezultat', 'Razlog'),
        ('1', 'TEST-BIKE-01', 'CITY', 'uvožen', 'veljaven zapis, opis Valid city bicycle iz datoteke'),
        ('2', 'TEST-BIKE-01', 'CITY', 'preskočen', 'kolo že obstaja (uvozil ga je 1. zapis)'),
        ('3', '(prazno)', 'MTB', 'preskočen', 'zapis brez številke kolesa'),
        ('4', 'TEST-BIKE-02', 'INVALID', 'preskočen', 'vrsta kolesa ne obstaja'),
        ('5', 'TEST-BIKE-03', 'MTB', 'uvožen', 'veljaven zapis, opis Valid mountain bicycle iz datoteke'),
        ('6', 'TEST-BIKE-04', 'CITY', 'uvožen', 'opisa v datoteki ni, prenese se opis vrste: City bike'),
    ], [700, 1500, 1200, 1100, 3818])
    g.p('Povzetek prvega uvoza mora biti torej »Import completed. Imported bicycles: 3. Skipped records: 3.« Ob ponovnem uvozu iste datoteke vsa tri kolesa že obstajajo, zato mora biti povzetek »Import completed. Imported bicycles: 0. Skipped records: 6.«')
    g.lead('Preverjanje:', 'datoteka je shranjena kot `BicycleImportTest.xml` in jo VS Code prikaže z barvanjem sintakse XML. Projekt se prevede kot v prejšnjem koraku, saj se koda ni spremenila.')

    # ---- Naloga 7.3
    g.h2('Naloga 7.3:', 'Testiranje API')
    g.zahteve([
        'Po implementaciji morate preveriti, ali API deluje pravilno. Za testiranje uporabite orodje, npr. Postman.',
        'Vaša naloga je:',
        '- pošljite GET zahtevo na API',
        '- preverite vrnjene podatke',
        'Primer GET zahteve:',
        '- GET https://api.businesscentral.dynamics.com/v2.0/{tenant}/{environment}/api/{APIPublisher}/{APIGroup}/{APIVersion}/companies({companyId})/bicycles (opomba: URL prilagodite glede na svoje okolje) – za API iz Naloge 7.1 z vrednostmi iz primera: …/api/bsbikerental/rental/v1.0/companies({companyId})/bicycles',
        'Pri testiranju upoštevajte:',
        '- Najprej pridobite ID podjetja: zahteva GET …/api/v2.0/companies vrne seznam podjetij, iz odgovora pa prepišite id Cronus podjetja in ga uporabite v zahtevah za svoj API.',
        '- V spletnem okolju (SaaS) se v Postmanu prijavite z OAuth 2.0 (Microsoft Entra ID). V lokalnem okolju (npr. Docker) se naslov začne s http://{strežnik}:7048/{instanca}/api/, nadaljuje pa enako kot zgoraj. Prijavite se z uporabniškim imenom in geslom uporabnika Business Central, API storitve pa morajo biti v okolju omogočene.',
        '- Preverite, da zahteve POST, PATCH in DELETE vrnejo napako, saj je API namenjen samo branju.',
        'DODATNO:',
        '- filtrirajte podatke (npr. samo Available kolesa) – parameter $filter, npr. ?$filter=status eq \'Available\'',
        '- omejite število vrnjenih zapisov – parameter $top, npr. ?$top=2',
        '- preverite še API za izposoje (…/rentals) iz Naloge 7.1',
    ])
    g.p('Koraki so napisani za lokalno okolje (Docker), v katerem razvijate. Razlike za spletno okolje (SaaS) so opisane v Koraku 7.3.1. V vseh naslovih zamenjajte zavite oklepaje s svojimi vrednostmi in jih ne pišite v naslov.')

    g.h3('7.3.1', 'Objavite aplikacijo in pripravite Postman')
    g.lead('Kaj naredite:', 'aplikacijo objavite, ugotovite osnovni naslov API vašega okolja in v Postmanu pripravite zahtevo z ustrezno prijavo.')
    g.lead('Zakaj:', 'API strani so dostopne šele, ko je aplikacija objavljena. Postman je orodje, s katerim pošiljate zahteve HTTP in pregledujete odgovore, ne da bi napisali svojo aplikacijo.')
    g.lead('Postopek:', '')
    g.numbered([
        'Če aplikacije po Koraku 7.2.5 niste objavili, jo objavite (Ctrl+F5).',
        'V VS Code odprite `.vscode/launch.json`. Vrednost `server` (npr. `http://bcsandbox`) je strežnik, vrednost `serverInstance` (npr. `BC`) pa instanca. Osnovni naslov API je potem `http://{strežnik}:7048/{instanca}/api`, npr. `http://bcsandbox:7048/BC/api`. Vrata 7048 so privzeta vrata spletnih storitev OData in API.',
        'Namestite in odprite Postman (namizna aplikacija ali spletna različica s Postman Agentom, ki lahko dostopa do lokalnega strežnika). Izberite **New → HTTP** (nova zahteva).',
        'Na zavihku **Authorization** izberite tip **Basic Auth** ter vpišite uporabniško ime in geslo, s katerima se prijavljate v Business Central.',
        'Spletno okolje (SaaS): osnovni naslov je `https://api.businesscentral.dynamics.com/v2.0/{tenant}/{okolje}/api`, kjer sta tenant in ime okolja enaka kot v naslovu, s katerim odprete Business Central v brskalniku (`https://businesscentral.dynamics.com/{tenant}/{okolje}`). Na zavihku Authorization izberite tip **OAuth 2.0** in s **Get New Access Token** pridobite žeton Microsoft Entra ID. Za to potrebujete registracijo aplikacije v Microsoft Entra ID (Client ID, Client Secret, Auth URL `https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize`, Access Token URL `https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token`, Scope `https://api.businesscentral.dynamics.com/.default`). Podatke registracije vam da mentor.',
    ])
    g.slika('7.3-a', 'Postman: nova zahteva GET z izbrano prijavo Basic Auth na zavihku Authorization')
    g.lead('Preverjanje:', 'aplikacija je objavljena, v Postmanu je pripravljena nova zahteva z izbrano prijavo.')

    g.h3('7.3.2', 'Pridobite ID podjetja')
    g.lead('Kaj naredite:', 's standardnim API Business Central preberete seznam podjetij in prepišete id podjetja Cronus.')
    g.lead('Zakaj:', 'podatki v Business Central so ločeni po podjetjih, zato naslov vsakega API vsebuje ID podjetja (`companies({companyId})`). Standardni API Business Central (`api/v2.0`) je vedno na voljo in z njim hkrati preverite, ali prijava in API storitve delujejo.')
    g.lead('Postopek:', '')
    g.numbered([
        'V Postmanu izberite metodo **GET** in vpišite naslov `http://{strežnik}:7048/{instanca}/api/v2.0/companies`.',
        'Kliknite **Send**.',
        'V odgovoru (spodnji del okna, zavihek Body) poiščite v seznamu `value` podjetje, katerega `name` je ime podjetja Cronus v vašem okolju (npr. CRONUS International Ltd.), in prepišite njegovo vrednost `id` (GUID, npr. `5d115c9c-…`).',
    ])
    g.lead('Pričakovan rezultat:', 'odgovor ima status **200 OK**, telo pa vsebuje seznam podjetij v obliki JSON. Status 401 pomeni napačno uporabniško ime ali geslo. Če odgovor sporoča, da API storitve niso omogočene, mora skrbnik okolja v nastavitvah strežniške instance Business Central vklopiti API storitve (nastavitev Enable API Services) in instanco ponovno zagnati.')
    g.slika('7.3-b', 'Postman: odgovor zahteve …/api/v2.0/companies z označenim id podjetja Cronus')

    g.h3('7.3.3', 'Preberite seznam koles preko API')
    g.lead('Kaj naredite:', 'pošljete zahtevo GET na svoj API Bicycle API in preverite vrnjene podatke.')
    g.lead('Zakaj:', 'zahteve naloge: API vrne seznam koles, podatki so pravilno prikazani in API je dostopen preko URL-ja.')
    g.lead('Postopek:', '')
    g.numbered([
        'Izberite metodo **GET** in vpišite naslov `http://{strežnik}:7048/{instanca}/api/bsbikerental/rental/v1.0/companies({companyId})/bicycles`, kjer `{companyId}` zamenjate z id iz Koraka 7.3.2 (brez narekovajev in zavitih oklepajev, npr. `companies(5d115c9c-…)/bicycles`).',
        'Kliknite **Send**.',
        'Odgovor primerjajte s seznamom Bicycle List v Business Central: število koles, številke, opisi, statusi in vrste koles se morajo ujemati.',
        'Iz odgovora prepišite `id` enega kolesa (npr. BIKE-001) in pošljite zahtevo GET na `…/bicycles({id})`. Odgovor vsebuje samo to kolo.',
    ])
    g.p('Odgovor ima naslednjo obliko (vrednosti so odvisne od vaših podatkov, statusi koles pa od izposoj iz prejšnjih faz):', keep_next=True)
    g.tree('''{
  "@odata.context": "http://bcsandbox:7048/BC/api/bsbikerental/rental/v1.0/$metadata#companies(…)/bicycles",
  "value": [
    {
      "@odata.etag": "W/\\"JzE5OzEy…\\"",
      "id": "4e1f8a3c-…",
      "no": "BIKE-001",
      "description": "City bike",
      "status": "Available",
      "rentalType": "CITY"
    },
    …
  ]
}''')
    g.lead('Pričakovan rezultat:', 'status **200 OK**, seznam `value` vsebuje vsa kolesa z lastnostmi `id`, `no`, `description`, `status` in `rentalType`, kot ste jih poimenovali na strani Bicycle API. Vrednost `status` je ime vrednosti enuma (npr. Available). Lastnost `@odata.etag` doda Business Central sam: to je oznaka različice zapisa, ki jo uporabljajo zahteve za spreminjanje.')
    g.slika('7.3-c', 'Postman: odgovor zahteve …/bicycles s seznamom koles v obliki JSON')

    g.h3('7.3.4', 'Preverite, da API ne dovoli sprememb')
    g.lead('Kaj naredite:', 'pošljete zahteve POST (vstavljanje), PATCH (spreminjanje) in DELETE (brisanje) in preverite, da vse vrnejo napako.')
    g.lead('Zakaj:', 'zahteva naloge: API je namenjen samo branju. To zagotavljajo lastnosti InsertAllowed, ModifyAllowed, DeleteAllowed, Editable in DataAccessIntent iz Koraka 7.1.1.')
    g.lead('Postopek:', '')
    g.numbered([
        'POST: izberite metodo **POST** z naslovom `…/bicycles`. Na zavihku **Body** izberite **raw** in **JSON** ter vpišite `{"no": "BIKE-API", "description": "API test"}`. Kliknite Send.',
        'PATCH: izberite metodo **PATCH** z naslovom `…/bicycles({id})` (id iz Koraka 7.3.3). Na zavihku **Headers** dodajte glavo `If-Match` z vrednostjo `*` (Business Central jo za spreminjanje in brisanje zahteva; `*` pomeni katerokoli različico zapisa). V Body (raw, JSON) vpišite `{"description": "Changed by API"}`. Kliknite Send.',
        'DELETE: izberite metodo **DELETE** z naslovom `…/bicycles({id})` in glavo `If-Match: *`. Kliknite Send.',
        'Ponovno pošljite zahtevo GET na `…/bicycles` in odprite Bicycle List v Business Central.',
    ])
    g.lead('Pričakovan rezultat:', 'vse tri zahteve vrnejo status napake (4xx, ne 200 ali 201), telo odgovora pa objekt `error` s kodo in sporočilom, da operacija na tej strani ni dovoljena. Kolo BIKE-API ne obstaja, opis kolesa se ni spremenil in kolo ni izbrisano.')
    g.slika('7.3-d', 'Postman: odgovor zahteve POST na …/bicycles s statusom napake in objektom error')

    g.h3('7.3.5', 'Filtrirajte in omejite rezultat (DODATNO)')
    g.lead('Kaj naredite:', 'zahtevi GET dodate parametra OData `$filter` in `$top`.')
    g.lead('Zakaj:', 'zahteva DODATNO iz naloge. Po nalogi je neobvezna, vodnik pa jo izvede, ker jo referenčna rešitev podpira (parametre OData podpira vsaka API stran brez dodatne kode). Zunanji sistem tako prebere samo podatke, ki jih potrebuje.')
    g.lead('Postopek:', '')
    g.numbered([
        'Pošljite GET na `…/bicycles?$filter=status eq \'Available\'`. Postman presledke v naslovu sam pretvori v `%20`.',
        'Pošljite GET na `…/bicycles?$top=2`.',
        'Parametra združite z znakom `&`: `…/bicycles?$filter=status eq \'Available\'&$top=2`.',
        'Filtrirate lahko po kateremkoli polju API, npr. `…/bicycles?$filter=rentalType eq \'MTB\'`.',
    ])
    g.lead('Pričakovan rezultat:', 'prva zahteva vrne samo kolesa s statusom Available (primerjajte s seznamom Bicycle List, filtriranim po statusu), druga največ dve kolesi, tretja največ dve kolesi s statusom Available. V `$filter` uporabite ime polja iz API (`status`, `rentalType`), ne ime polja v tabeli.')

    g.h3('7.3.6', 'Preverite API za izposoje (DODATNO)')
    g.lead('Kaj naredite:', 'pošljete zahtevo GET na API Rental API in preverite, ali je Total Amount pravilno izračunan.')
    g.lead('Zakaj:', 'zahteva DODATNO iz naloge. Po nalogi je neobvezna, vodnik pa jo izvede, ker referenčna rešitev vsebuje stran Rental API (Koraka 7.1.2 in 7.1.3).')
    g.lead('Postopek:', '')
    g.numbered([
        'Pošljite GET na `http://{strežnik}:7048/{instanca}/api/bsbikerental/rental/v1.0/companies({companyId})/rentals`.',
        'V Business Central odprite Rental List in izberite izposojo, ki ima vrstice. Na kartici izposoje si zapišite No., Status in Total Amount.',
        'Pošljite GET na `…/rentals?$filter=no eq \'{številka izposoje}\'`, npr. `…/rentals?$filter=no eq \'RENT00001\'`.',
    ])
    g.lead('Pričakovan rezultat:', 'odgovor vsebuje izposoje z lastnostmi `id`, `no`, `customerNo`, `rentalDate`, `expectedReturnDate`, `actualReturnDate`, `status` in `totalAmount`. Datumi so v obliki `2026-03-01`, prazen datum je `0001-01-01`. Vrednost `totalAmount` je enaka Total Amount na kartici izposoje (in ni 0 pri izposoji z vrsticami), ker jo trigger OnAfterGetRecord izračuna s CalcFields.')

    # ---- Naloga 7.4
    g.h2('Naloga 7.4:', 'Preizkus uvoza koles in pravic')
    g.zahteve([
        'Za zaključek preverite še uvoz koles, pravice in delovanje celotne rešitve:',
        '- Na Bicycle List zaženite akcijo Import Bicycles in izberite testno XML datoteko iz Naloge 7.2. Povzetek mora prikazati pričakovano število uvoženih in preskočenih zapisov. Uvožena kolesa imajo status Available in opis iz datoteke ali, če ga ni, iz vrste kolesa. Ponoven uvoz iste datoteke ne sme uvoziti nobenega kolesa.',
        '- Permission set preizkusite s testnim uporabnikom, ki nima pravic SUPER. Na strani Users odprite uporabnika, v delu User Permission Sets dodajte permission set rešitve (skupaj s standardnimi pravicami za delo s strankami in prodajo) in z njim preverite, ali lahko odpre vse strani, poročilo in query ter izvede vse akcije.',
        '- Nato z uporabnikom, ki ima samo standardne pravice za prodajo (brez permission seta rešitve), knjižite ali izbrišite prodajno naročilo, ki ni povezano z izposojo. Sistem ne sme javiti napake o manjkajočih pravicah na tabelah rešitve.',
        '- Na koncu na novi izposoji ponovite celoten proces od začetka do konca (vnos, začetek, vračilo, korekcija, prodajno naročilo, poročilo, API). Tako preverite, da kasnejše faze niso pokvarile delovanja prejšnjih.',
    ])
    g.p('Vrstni red je delno spremenjen: celoten proces na novi izposoji (Korak 7.4.4) izvedete s testnim uporabnikom s permission setom rešitve, saj tako hkrati preverite, da lahko izvede vse akcije. Permission set mu odvzamete šele nato, za preizkus prodajnega naročila brez pravic rešitve (Korak 7.4.5). Aplikacija mora biti objavljena v končni obliki (Korak 7.2.5).')

    g.h3('7.4.1', 'Uvozite testno datoteko')
    g.lead('Kaj naredite:', 's svojim uporabnikom dvakrat uvozite datoteko `BicycleImportTest.xml` in preverite povzetka ter uvožena kolesa.')
    g.lead('Postopek:', '')
    g.numbered([
        'Preko iskalnika (Alt+Q) odprite Bicycle List in izberite akcijo **Import Bicycles**.',
        'Odpre se okno za nalaganje datoteke. Izberite datoteko `BicycleImportTest.xml` iz Koraka 7.2.6 in potrdite.',
        'Prikaže se sporočilo »Import completed. Imported bicycles: 3. Skipped records: 3.« Potrdite ga z OK.',
        'Na seznamu poiščite nova kolesa: TEST-BIKE-01 (CITY, opis Valid city bicycle), TEST-BIKE-03 (MTB, opis Valid mountain bicycle) in TEST-BIKE-04 (CITY, opis City bike). Vsa imajo status Available. Kolesa TEST-BIKE-02 ni.',
        'Akcijo Import Bicycles zaženite še enkrat z isto datoteko.',
    ])
    g.slika('7.4-a', 'Okno za nalaganje datoteke ob zagonu akcije Import Bicycles')
    g.slika('7.4-b', 'Sporočilo s povzetkom uvoza: Imported bicycles: 3, Skipped records: 3')
    g.lead('Pričakovan rezultat:', 'prvi uvoz uvozi tri kolesa in tri zapise preskoči, kot določa tabela v Koraku 7.2.6. Drugi uvoz prikaže »Import completed. Imported bicycles: 0. Skipped records: 6.« in ne ustvari nobenega kolesa. Uvoz se pri neveljavnih zapisih nikoli ne ustavi z napako.')

    g.h3('7.4.2', 'Pripravite testnega uporabnika')
    g.lead('Kaj naredite:', 'ustvarite uporabnika brez pravic SUPER in mu dodelite permission set rešitve ter standardne pravice za delo s strankami in prodajo.')
    g.lead('Zakaj:', 'vaš uporabnik ima pravice SUPER (vse pravice), zato z njim ne morete ugotoviti, ali permission set pokriva vse objekte. Preizkus je smiseln samo z uporabnikom, ki ima natanko pravice, ki mu jih dodelite.')
    g.lead('Postopek:', '')
    g.numbered([
        'Lokalno okolje (Docker): preko iskalnika odprite stran **Users** in izberite **New**. Vpišite User Name, npr. `RENTALTEST`, in na kartici uporabnika nastavite geslo (polje Password). V spletnem okolju (SaaS) uporabnika ne ustvarite sami: ustvari ga skrbnik v skrbniškem centru Microsoft 365, nato pa ga na strani Users prenesete z akcijo za posodobitev uporabnikov iz Microsoft 365. Za to se obrnite na mentorja.',
        'Na kartici uporabnika v delu **User Permission Sets** v novo vrstico v stolpcu Permission Set izberite `BS BIKE RENTAL` (opis Bike Rental - Full Access). Polje Company pustite prazno, da permission set velja v vseh podjetjih.',
        'V naslednjo vrstico dodajte standardni permission set za delo s strankami in prodajo, npr. `D365 BUS FULL ACCESS`. V oknu za izbiro permission seta lahko filtrirate stolpec z imenom (npr. vse, ki se začnejo z D365) in preberete opise. Če v vašem podjetju uporabljate drugačne standardne nabore pravic, vprašajte mentorja, katere dodeliti.',
        'Preverite, da uporabnik nima permission seta SUPER.',
    ])
    g.slika('7.4-c', 'Kartica uporabnika RENTALTEST z dodeljenima permission setoma BS BIKE RENTAL in D365 BUS FULL ACCESS')
    g.lead('Pričakovan rezultat:', 'uporabnik RENTALTEST obstaja in ima dodeljena samo permission set rešitve in standardni nabor pravic za prodajo.')

    g.h3('7.4.3', 'Preizkusite permission set rešitve')
    g.lead('Kaj naredite:', 'kot testni uporabnik odprete vse strani, poročilo in query rešitve ter zaženete uvoz koles.')
    g.lead('Postopek:', '')
    g.numbered([
        'Odprite novo zasebno okno brskalnika (npr. Ctrl+Shift+N), odprite Business Central na istem naslovu in se prijavite kot RENTALTEST.',
        'Preko iskalnika odprite strani Rental Type List, Bicycle List, Rental Price List, Rental List in Rental Setup. Na vsakem seznamu odprite kartico enega zapisa (Rental Type Card, Bicycle Card, Rental Price Card, Rental Card).',
        'Odprite kartico stranke 10000 (Customers) in preverite, da je vidna skupina Rental Information.',
        'Preko iskalnika zaženite poročilo **Rental Report** in ga prikažite v predogledu (Preview).',
        'Preko iskalnika odprite query **Active Rentals Analysis**.',
        'Na Bicycle List zaženite **Import Bicycles** z datoteko `BicycleImportTest.xml`.',
    ])
    g.lead('Pričakovan rezultat:', 'vse strani, poročilo in query se odprejo brez napake o manjkajočih pravicah. Uvoz prikaže »Import completed. Imported bicycles: 0. Skipped records: 6.«, saj kolesa že obstajajo. Akcije na kartici izposoje preizkusite v naslednjem koraku.')

    g.h3('7.4.4', 'Ponovite celoten proces na novi izposoji')
    g.lead('Kaj naredite:', 'kot testni uporabnik RENTALTEST izvedete celoten proces izposoje od vnosa do prodajnega naročila, poročila in API.')
    g.lead('Zakaj:', 'preverite, da kasnejše faze niso pokvarile delovanja prejšnjih, in hkrati, da lahko uporabnik s permission setom rešitve izvede vse akcije. Uporabite uvoženo kolo TEST-BIKE-03, s čimer preverite tudi, da je uvoženo kolo uporabno za izposojo.')
    g.lead('Postopek:', '')
    g.numbered([
        'Nastavite delovni datum (zobnik → **My Settings** → **Work Date**) na dan, ki ga uporabljate za preizkuse, npr. 1. 6. 2026. Delovni datum velja za uporabnika, zato ga nastavite kot RENTALTEST.',
        'Na kartici stranke 10000 preverite Max Active Rentals (skupina Rental Information): biti mora večji od števila njenih aktivnih izposoj, sicer ga povečajte (FAZA 5).',
        'Vnos: na Rental List izberite **New**. Vnesite Customer No. `10000`, Rental Date enak delovnemu datumu in Expected Return Date tri dni kasneje. V vrstico izposoje vnesite Bicycle No. `TEST-BIKE-03`. Description, Daily Rate (iz cenika ali vrste kolesa, FAZA 4) in Rental Days (3) se izpolnijo sami.',
        'Začetek: izberite akcijo **Start Rental**. Status izposoje je Active, kolo TEST-BIKE-03 ima na Bicycle List status Rented.',
        'Vračilo: delovni datum premaknite za tri dni naprej (npr. 4. 6. 2026), odprite izposojo in izberite **Process Return**. Status je Returned, Actual Return Date je enak delovnemu datumu, Rental Days na vrstici je 3, kolo ima status Available.',
        'Korekcija: izberite **Add Adjustment**. V oknu Add Rental Adjustment izberite Bicycle No. `TEST-BIKE-03`, Adjustment Days pustite 1 in vnesite Reason, npr. `Flat tire`. Potrdite z OK. Na izposoji je nova vrstica tipa Adjustment z negativno dnevno ceno, Total Amount se je zmanjšal za en dan.',
        'Prodajno naročilo: izberite **Create Sales Order**. Odpre se prodajno naročilo za stranko 10000 z vrstico izposoje (Quantity 3) in vrstico korekcije (Quantity 1, negativna cena). Your Reference je številka izposoje. Naročilo zaprite; na kartici izposoje je v skupini Invoicing izpolnjen Sales Order No.',
        'Poročilo: na Rental List izberite akcijo **Rental Report**, filtrirajte stranko 10000 in izberite Preview. Izposoja je v poročilu pri stranki 10000.',
        'API: v Postmanu (prijava kot RENTALTEST) pošljite GET na `…/rentals?$filter=no eq \'{številka izposoje}\'` in GET na `…/bicycles?$filter=no eq \'TEST-BIKE-03\'`.',
        'Preklic: ustvarite še eno izposojo za stranko 10000 s kolesom TEST-BIKE-04 in izberite **Cancel Rental**. Vnesite razlog preklica in potrdite. Status izposoje je Cancelled.',
    ])
    g.slika('7.4-d', 'Postman: odgovor zahteve …/rentals za novo izposojo s statusom Returned in zneskom totalAmount')
    g.lead('Pričakovan rezultat:', 'vse akcije se izvedejo brez napake o manjkajočih pravicah. API vrne izposojo s `status` Returned in `totalAmount`, enakim Total Amount na kartici izposoje, ter kolo TEST-BIKE-03 s statusom Available. Če katerikoli korak javi napako o manjkajočih pravicah, v permission setu manjka objekt, ki ga napaka navaja.')

    g.h3('7.4.5', 'Knjižite in izbrišite prodajno naročilo brez permission seta rešitve')
    g.lead('Kaj naredite:', 'testnemu uporabniku odvzamete permission set rešitve in z njim knjižite eno ter izbrišete drugo prodajno naročilo, ki ni povezano z izposojo.')
    g.lead('Zakaj:', 'naročnika dogodkov iz FAZE 6 se sprožita pri knjiženju in brisanju vsakega prodajnega naročila in bereta tabelo Rental Header. Atribut InherentPermissions jima da pravice nad to tabelo tudi pri uporabniku brez permission seta rešitve. Ta korak preveri, da prodajni uporabniki, ki izposoje ne uporabljajo, pri svojem delu ne dobijo napake.')
    g.lead('Postopek:', '')
    g.numbered([
        'S svojim uporabnikom odprite kartico uporabnika RENTALTEST in v delu User Permission Sets izbrišite vrstico BS BIKE RENTAL. Ostane samo standardni nabor pravic (npr. D365 BUS FULL ACCESS).',
        'Kot RENTALTEST se odjavite in ponovno prijavite, da začnejo veljati nove pravice. Za kontrolo poskusite odpreti Rental List: Business Central javi napako, da uporabnik nima pravic (pričakovano).',
        'Preko iskalnika odprite **Sales Orders** in izberite **New**. Vnesite Customer No. `10000`, v vrstico pa Type Item, No. `RENTAL` (storitveni artikel iz FAZE 6), Quantity 1 in Unit Price, npr. 10.',
        'Izberite **Post** (Knjiži) in možnost **Ship and Invoice**.',
        'Ustvarite še eno prodajno naročilo na enak način in ga izbrišite (akcija **Delete**, potrdite).',
    ])
    g.lead('Pričakovan rezultat:', 'naročilo se knjiži (nastane knjižen prodajni račun), drugo naročilo se izbriše. Nobena od akcij ne javi napake o manjkajočih pravicah nad Rental Header ali drugimi tabelami rešitve. Po preizkusu lahko uporabniku RENTALTEST permission set BS BIKE RENTAL ponovno dodelite.')

    # ---- Povzetek
    g.h3plain('Povzetek faze 7')
    g.p('V FAZI 7 so nastale naslednje nove datoteke:', keep_next=True)
    g.tree('''BSBikeRental/
└─ src/
   ├─ APIs/
   │  ├─ BicycleAPI.Page.al
   │  └─ RentalAPI.Page.al
   └─ XMLports/BicycleImport.XmlPort.al''')
    g.p('V obstoječih datotekah ste dopolnili seznam Bicycle List (akcija Import Bicycles) in permission set (Bicycle API, Rental API, Bicycle Import). Vsebina vseh datotek se mora ujemati z mapo `koda_po_fazah/faza7`.')
    g.p('FAZA 7 je zadnja faza s kodo. Vaš projekt je zdaj enak referenčni rešitvi BSBikeRental (razen GUID-a v app.json). Objektov te faze nobena kasnejša faza ne dopolnjuje več. FAZA 8 vsebuje samo vprašanja za razmislek.')
    k.konec()
