# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 6 – Fakturiranje."""
from faze import STANJE, Koda, rm, rm_block, rm_lines, rm_label, rm_actions, permset

S = STANJE[5]   # stanje ob začetku faze
E = STANJE[6]   # stanje ob koncu faze (cilj)

P_RS = 'src/Tables/BikeRental/RentalSetup.Table.al'
P_RSP = 'src/Pages/BikeRental/RentalSetup.Page.al'
P_RH = 'src/Tables/BikeRental/RentalHeader.Table.al'
P_RL = 'src/Tables/BikeRental/RentalLine.Table.al'
P_MG = 'src/Codeunits/RentalManagement.Codeunit.al'
P_CARD = 'src/Pages/BikeRental/RentalCard.Page.al'
P_SUB = 'src/Pages/BikeRental/RentalLineSubpage.Page.al'
P_Q = 'src/Queries/RentalAnalysis.Query.al'
P_PS = 'src/PermissionSets/BSBikeRental.PermissionSet.al'
P_ES = 'src/Codeunits/RentalEventSubscribers.Codeunit.al'
P_ENUM = 'src/Enums/BikeRental/RentalLineType.Enum.al'
P_LOOK = 'src/Pages/BikeRental/RentalAdjustment/RentalBicycleLookup.Page.al'
P_DLG = 'src/Pages/BikeRental/Dialogs/RentalAdjustmentDialog.Page.al'

LT_FILTER = 'RentalLine.SetRange("Line Type", RentalLine."Line Type"::Rental);'

# ------------------------------------------------------------------ Rental Header
RH_2 = E[P_RH]
RH_1 = rm_lines(RH_2, '        ' + LT_FILTER)

# ------------------------------------------------------------------ Rental Management (nazaj od končnega stanja)
MG_7 = E[P_MG]
# 6.4.9 (DODATNO): obstoječe prodajno naročilo pri korekciji
MG_6 = rm(MG_7, '''        SalesHeader: Record "Sales Header";
        SalesLine: Record "Sales Line";
''')
MG_6 = rm(MG_6, '''        // Če prodajno naročilo že obstaja, mora biti odprto in še neknjiženo
        if RentalHeader."Sales Order No." <> '' then begin
            SalesHeader.LockTable();

            if not SalesHeader.Get(SalesHeader."Document Type"::Order, RentalHeader."Sales Order No.") then
                Error(SalesOrderNotFoundErr, RentalHeader."Sales Order No.");

            SalesHeader.TestField(Status, SalesHeader.Status::Open);
            SalesHeader.TestField("Sell-to Customer No.", RentalHeader."Customer No.");
        end;

''')
MG_6 = rm(MG_6, '''        AdjustmentLine.Insert(false);

        // Če prodajno naročilo že obstaja, mu dodamo samo novo negativno vrstico
        if RentalHeader."Sales Order No." = '' then
            exit;

        SalesLine.LockTable();
        SalesLine.SetRange("Document Type", SalesHeader."Document Type");
        SalesLine.SetRange("Document No.", SalesHeader."No.");
        if SalesLine.FindLast() then
            NextLineNo := SalesLine."Line No." + 10000
        else
            NextLineNo := 10000;

        InsertSalesLine(SalesHeader, AdjustmentLine, NextLineNo);
    end;''', '''        AdjustmentLine.Insert(false);
    end;''')
MG_6 = rm_label(MG_6, 'SalesOrderNotFoundErr')
# 6.4.8: zapis vrstice korekcije
MG_5 = rm(MG_6, '''        AdjustmentLine: Record "Rental Line";
''')
MG_5 = rm(MG_5, '''        NextLineNo: Integer;
''')
MG_5 = rm(MG_5, '''

        // Poiščemo naslednjo prosto številko vrstice izposoje
        AdjustmentLine.SetRange("Rental No.", RentalHeader."No.");
        if AdjustmentLine.FindLast() then
            NextLineNo := AdjustmentLine."Line No." + 10000
        else
            NextLineNo := 10000;

        AdjustmentLine.Init();
        AdjustmentLine."Rental No." := RentalHeader."No.";
        AdjustmentLine."Line No." := NextLineNo;
        AdjustmentLine."Line Type" := AdjustmentLine."Line Type"::Adjustment;
        AdjustmentLine."Bicycle No." := BicycleNo;
        AdjustmentLine.Description := AdjustmentReason;
        AdjustmentLine.Validate("Rental Days", AdjustmentDays);
        AdjustmentLine.Validate("Daily Rate", -OriginalLine."Daily Rate");
        AdjustmentLine.Validate("Line Discount %", OriginalLine."Line Discount %");
        AdjustmentLine.Insert(false);''')
# 6.4.7: kontrole korekcije
MG_4 = rm_block(MG_5, 'procedure AddRentalAdjustment(')
for lb in ('BicycleNotOnRentalErr', 'AdjustmentDaysErr', 'AdjustmentReasonMissingErr', 'DailyRateZeroErr',
           'TooManyAdjustmentDaysErr'):
    MG_4 = rm_label(MG_4, lb)
# 6.4.4: filtri Line Type (3x)
MG_3 = '\n'.join(l for l in MG_4.split('\n') if l.strip() != LT_FILTER)
# 6.2.9 (DODATNO): preklic vrnjene izposoje
MG_2 = rm(MG_3, '''            RentalHeader.Status::Returned:
                if RentalHeader."Sales Order No." <> '' then
                    Error(CancelSalesOrderExistsErr, RentalHeader."No.", RentalHeader."Sales Order No.");
''')
MG_2 = rm_label(MG_2, 'CancelSalesOrderExistsErr')
# 6.2.4: CreateSalesOrder
MG_1 = rm_block(MG_2, 'procedure CreateSalesOrder(')
MG_1 = rm_label(MG_1, 'RentalNotReturnedErr')
# 6.2.3: InsertSalesLine in GetSalesItemNo (MG_1); začetno stanje je S[P_MG]
assert rm_block(rm_block(MG_1, 'procedure InsertSalesLine('), 'procedure GetSalesItemNo(') == S[P_MG]

# ------------------------------------------------------------------ Rental Card
C_4 = E[P_CARD]
C_3 = rm_block(C_4, 'action(AddAdjustment)')
C_3 = rm(C_3, '''                actionref(AddAdjustment_Promoted; AddAdjustment)
                {
                }
''')
C_2 = rm(C_3, "CanCancel := (Rec.Status in [Rec.Status::Open, Rec.Status::Active]) or ((Rec.Status = Rec.Status::Returned) and (Rec.\"Sales Order No.\" = ''));",
         'CanCancel := Rec.Status in [Rec.Status::Open, Rec.Status::Active];')
C_1 = rm_block(C_2, 'action(CreateSalesOrder)')
C_1 = rm(C_1, '''                actionref(CreateSalesOrder_Promoted; CreateSalesOrder)
                {
                }
''')
assert rm_block(C_1, 'group(Invoicing)') == S[P_CARD]

# ------------------------------------------------------------------ Rental Event Subscribers
ES_2 = E[P_ES]
_a = ES_2.index('\n\n    [InherentPermissions(PermissionObjectType::TableData, Database::"Rental Header", \'rm\')]\n    [EventSubscriber(ObjectType::Table')
_b = ES_2.index('\n\n    var\n')
ES_1 = ES_2[:_a] + ES_2[_b:]

# ------------------------------------------------------------------ Rental Line
RL_2 = E[P_RL]
RL_1 = S[P_RL]
RL_1 = rm(RL_1, '''            Editable = false;
        }

        field(9; "Line Discount %"''', '''            Editable = false;
        }

        field(8; "Line Type"; Enum "Rental Line Type")
        {
            Caption = 'Line Type';
            ToolTip = 'Specifies whether the line is a rental or an adjustment.';
            InitValue = Rental;
            Editable = false;
        }

        field(9; "Line Discount %"''')
RL_1 = rm(RL_1, '''            SumIndexFields = "Line Amount";
        }
''', '''            SumIndexFields = "Line Amount";
        }

        key(RentalLineType; "Rental No.", "Line Type", "Bicycle No.")
        {
        }
''')

# ------------------------------------------------------------------ Rental Adjustment Dialog
# D_1: polja, spremenljivke in privzeta vrednost; D_2: povezava s kartico (procedure) in kontrole ob potrditvi;
# D_3: izbira in preverjanje kolesa (OnLookup, OnValidate)
D_3 = E[P_DLG]
_a = D_3.index('\n\n                    trigger OnLookup(')
_b = D_3.index('\n                }\n\n                field("Adjustment Days"')
D_2 = D_3[:_a] + D_3[_b:]
D_2 = rm_label(D_2, 'BicycleNotOnRentalErr')
_a = D_2.index('\n\n    trigger OnQueryClosePage(')
D_1 = D_2[:_a] + '\n}'
for lb in ('BicycleNotSelectedErr', 'AdjustmentDaysErr', 'AdjustmentReasonMissingErr'):
    D_1 = rm_label(D_1, lb)
assert D_1.rstrip().endswith('end;\n}'), D_1[-80:]

# ------------------------------------------------------------------ permission set
PS_2 = E[P_PS]
PS_1 = permset(PS_2, 'page "Rental Adjustment Dialog" = X', 'page "Rental Bicycle Lookup" = X')


def faza(g):
    k = Koda(6)
    g.h1('FAZA 6 – Fakturiranje')
    g.p('V tej fazi implementirate povezavo med izposojo in prodajnim procesom v Business Central. Cilj je, da lahko iz izposoje ustvarite prodajni dokument (naročilo), ki predstavlja obračun izposoje stranki.')
    g.p('FAZA 6 je najobsežnejša faza vodnika. Prvič boste v kodi ustvarili pravi dokument Business Central (prodajno naročilo), se odzvali na dogodke standardne kode (naročniki dogodkov) in vrsticam izposoje dodali tip, s katerim ločite korekcije od izposojenih koles.')

    # ================================================================== Naloga 6.1
    g.h2('Naloga 6.1:', 'Priprava artikla za obračun izposoje')
    g.zahteve([
        'Pred začetkom naloge v Business Central ustvarite standardni artikel/storitev za obračun izposoje:',
        '- No.: RENTAL',
        '- Description: Bike rental service',
        '- Type: Service',
        '- Unit of Measure: DAY',
        '- Nastavite knjižne skupine iz Cronus baze.',
        'Ta artikel se bo uporabil na prodajnih vrsticah, medtem ko se bodo podatki o dejansko izposojenem kolesu prenesli v opis vrstice.',
        'Artikel nato nastavite kot privzeti artikel v Rental Setup (Default Rental Item No., Naloga 6.2) ali na posamezni vrsti kolesa (Rental Item No., Naloga 4.4).',
        'Pri pripravi artikla v Business Central upoštevajte:',
        '- Artikel RENTAL ustvarite po enakem postopku kot storitveni artikel v Nalogi 4.5 (merska enota DAY, Type = Service, knjižne skupine). Prodajne cene mu ni treba določiti, saj se cena na prodajno vrstico prenese z vrstice izposoje.',
        '- Za knjiženje morata obstajati nastavitev General Posting Setup za kombinacijo knjižne skupine stranke (Gen. Bus. Posting Group) in artikla (Gen. Prod. Posting Group) s kontom prodaje (Sales Account) in nastavitev VAT Posting Setup za kombinacijo DDV skupin. V Cronus bazi za obstoječe skupine že obstajata.',
    ])
    g.p('Naloga nima kode. Artikel ustvarite v Business Central, kot privzeti artikel v Rental Setup pa ga nastavite v Koraku 6.2.10, ko polje Default Rental Item No. obstaja.')

    g.h3('6.1.1', 'Ustvarite artikel RENTAL')
    g.lead('Kaj naredite:', 'v Business Central ustvarite storitveni artikel RENTAL z osnovno mersko enoto DAY in knjižnimi skupinami.')
    g.lead('Zakaj:', 'prodajna vrstica mora imeti artikel. Za vse vrste koles, ki nimajo svojega artikla (Rental Item No. iz Naloge 4.4), bo procedura, ki ustvari prodajno naročilo, uporabila artikel RENTAL. Ker je tipa Service, nima zaloge, zato ga lahko prodajate brez nabave.')
    g.lead('Postopek:', '')
    g.numbered([
        'V iskalniku (Alt+Q) odprite **Units of Measure** in preverite, ali enota DAY obstaja (ustvarili ste jo v Nalogi 4.5). Če je ni, jo dodajte: Code `DAY`, Description `Day`.',
        'V iskalniku odprite **Items** in izberite akcijo **New**. Če Business Central ponudi izbiro predloge, izberite predlogo za storitve (enako kot v Nalogi 4.5).',
        'V polje **No.** vpišite `RENTAL`, v **Description** pa `Bike rental service`.',
        'Nastavite **Type** = `Service` in **Base Unit of Measure** = `DAY`.',
        'Na zavihku **Costs & Posting** nastavite **Gen. Prod. Posting Group** in **VAT Prod. Posting Group**. Izberite isti skupini kot na storitvenem artiklu iz Naloge 4.5.',
        'Polja **Unit Price** ne izpolnite: ceno na prodajno vrstico prenese koda iz vrstice izposoje.',
        'Kartico artikla zaprite.',
    ])
    g.slika('6.1-a', 'Kartica artikla RENTAL: Type Service, Base Unit of Measure DAY in knjižni skupini na zavihku Costs & Posting')
    g.lead('Preverjanje:', 'na seznamu Items je artikel RENTAL z opisom Bike rental service, tipom Service in osnovno mersko enoto DAY.')

    g.h3('6.1.2', 'Preverite knjižne nastavitve')
    g.lead('Kaj naredite:', 'preverite, ali za kombinacijo knjižnih skupin testne stranke in artikla RENTAL obstajata nastavitvi General Posting Setup in VAT Posting Setup.')
    g.lead('Zakaj:', 'Business Central pri knjiženju prodajnega računa iz kombinacije knjižnih skupin določi konto prodaje in stopnjo DDV. Če kombinacija ne obstaja, knjiženje v Nalogi 6.3 javi napako.')
    g.lead('Postopek:', '')
    g.numbered([
        'Odprite kartico testne stranke (npr. stranka 10000) in si na zavihku **Invoicing** zapišite **Gen. Bus. Posting Group** in **VAT Bus. Posting Group**.',
        'V iskalniku odprite **General Posting Setup** in poiščite vrstico, ki ima Gen. Bus. Posting Group stranke in Gen. Prod. Posting Group artikla RENTAL. Preverite, da je izpolnjen **Sales Account**.',
        'V iskalniku odprite **VAT Posting Setup** in poiščite vrstico z VAT Bus. Posting Group stranke in VAT Prod. Posting Group artikla RENTAL.',
    ])
    g.slika('6.1-b', 'General Posting Setup z vrstico za knjižno skupino stranke in artikla RENTAL ter izpolnjenim Sales Account')
    g.lead('Preverjanje:', 'obe vrstici obstajata. Če vrstice ni, ste na artiklu izbrali skupino, ki se v Cronus bazi ne uporablja za prodajo storitev; izberite skupini storitvenega artikla iz Naloge 4.5.')

    # ================================================================== Naloga 6.2
    g.h2('Naloga 6.2:', 'Ustvarjanje prodajnega dokumenta')
    g.zahteve([
        'Po zaključeni izposoji želi podjetje stranki zaračunati storitev izposoje. Omogočiti morate kreiranje prodajnega dokumenta na podlagi izposoje.',
        'Na strani Rental Card dodajte akcijo: Create Sales Order',
        'Ob kliku na akcijo:',
        '- ustvarite Sales Header (glavo dokumenta)',
        '- ustvarite Sales Lines (vrstice dokumenta) na podlagi Rental Line',
        'Pri implementaciji upoštevajte:',
        '- prodajni dokument naj vsebuje:',
        '- Customer No. iz izposoje',
        '- datum dokumenta in datum knjiženja (naj bo to delovni datum – WorkDate)',
        '- Your Reference → številka izposoje (Rental No.)',
        '- za vsako vrstico izposoje ustvarite eno prodajno vrstico (tudi za vrstice korekcij, če že obstajajo):',
        '- Type → Item, No. → artikel za obračun izposoje (glejte spodaj)',
        '- Description → opis z vrstice izposoje (pri kolesu opis kolesa, pri korekciji vneseni razlog)',
        '- Quantity → Rental Days',
        '- Unit Price → Daily Rate',
        '- Amount → ne nastavljajte ga ročno – BC ga izračuna iz količine, cene in popusta; enak mora biti znesku Line Amount na vrstici izposoje',
        '- akcija naj bo omogočena samo za izposoje s statusom Returned; za posamezno izposojo je mogoče ustvariti samo eno prodajno naročilo (številko naročila shranite v novo polje Sales Order No. na Rental Header); akcija naj bo onemogočena, ko je naročilo že ustvarjeno. Polje Sales Order No. naj ne bo urejljivo; prikažite ga na Rental Card v novi skupini (npr. Invoicing), klik na številko pa naj odpre prodajno naročilo.',
        '- izposoja mora imeti vsaj eno vrstico, sicer naj sistem javi napako',
        '- artikel na prodajni vrstici naj se prevzame iz vrste kolesa (Rental Item No., če ste naredili Nalogo 4.4); če ta ni izpolnjen, naj se uporabi privzeti artikel iz Rental Setup (novo polje Default Rental Item No.; tudi to polje naj dovoli samo artikle tipa Service ali Non-Inventory)',
        '- na prodajno vrstico naj se prenese tudi popust (Line Discount %) (če ste naredili Nalogo 4.4)',
        '- po ustvarjanju naj se prodajno naročilo samodejno odpre – naročilo odprite v akciji na strani Rental Card, procedura v codeunitu pa naj ga samo ustvari, da jo je mogoče uporabiti tudi brez uporabniškega vmesnika',
        '- prodajnega naročila, ki je povezano z izposojo, ni mogoče knjižiti, dokler izposoja nima statusa Returned (uporabite event subscriber na Codeunit Sales-Post; naročnike dogodkov zberite v ločenem codeunitu, npr. Rental Event Subscribers)',
        '- če je prodajno naročilo, povezano z izposojo, izbrisano, naj se na izposoji počisti polje Sales Order No., da je mogoče ustvariti novo naročilo (uporabite event subscriber na tabeli Sales Header). Če je bilo naročilo pred brisanjem knjiženo (zanj obstaja knjižen prodajni račun), naj povezava na izposoji ostane kot zgodovinski podatek.',
        'Uporabite standardne BC tabele:',
        '- Sales Header',
        '- Sales Line',
        '**Namig:** naročniki dogodkov se sprožijo pri knjiženju in brisanju vsakega prodajnega naročila, tudi pri uporabnikih brez permission seta izposoje. Proceduram naročnikov zato z atributom InherentPermissions dodelite pravice nad tabelo Rental Header (npr. [InherentPermissions(PermissionObjectType::TableData, Database::"Rental Header", \'rm\')] nad atributom [EventSubscriber(...)]), sicer bi tak uporabnik ob knjiženju ali brisanju dobil napako o manjkajočih pravicah. Lastnost Permissions na codeunitu tu ne zadošča, saj velja le za uporabnike, ki imajo nad tabelo vsaj posredne pravice.',
    ])
    g.p('Vrstni red korakov sledi odvisnostim: najprej polji v nastavitvah in na glavi izposoje, nato procedure v codeunitu Rental Management (najprej pomožni, ki ustvarita prodajno vrstico, nato glavna), nato kartica izposoje (polje in akcija, ki kliče proceduro) in na koncu naročniki dogodkov. V tej nalogi izvedete tudi zahtevo DODATNO iz Naloge 2.6 (preklic vrnjene izposoje, za katero še ni prodajnega naročila), ker potrebuje polje Sales Order No. (Korak 6.2.9).')
    g.p('Vrstice korekcij (Naloga 6.4) še ne obstajajo. Procedura CreateSalesOrder prenese vse vrstice izposoje, zato bo v Nalogi 6.4 brez sprememb prenesla tudi korekcije.')

    g.h3('6.2.1', 'Dodajte privzeti artikel v Rental Setup')
    g.lead('Kaj naredite:', 'tabeli Rental Setup dodate polje Default Rental Item No., strani Rental Setup pa skupino Items s tem poljem.')
    g.lead('Zakaj:', 'artikel za prodajno vrstico se vzame iz vrste kolesa (Rental Item No.), če pa ta ni izpolnjen, iz nastavitev izposoje. Polje dovoli samo artikle tipa Service ali Non-Inventory, enako kot Rental Item No. v Nalogi 4.4.')
    k.code(g, P_RS, E[P_RS])
    k.code(g, P_RSP, E[P_RSP])
    g.lead('Razlaga:', '')
    g.bullets([
        '`TableRelation = Item."No." where(Type = filter(Service | "Non-Inventory"))` – enaka relacija s filtrom kot pri polju Rental Item No. na vrsti kolesa (Naloga 4.4): izbira ponudi samo storitvene in nezalogovne artikle.',
        'V ToolTip-u je beseda `don\'\'t` zapisana z dvema enojnima narekovajema. Besedilo v AL je med enojnimi narekovaji, zato enojni narekovaj znotraj besedila podvojite. Uporabnik vidi en narekovaj.',
        'Skupina `Items` je na strani za skupino Numbering. Napis in ToolTip polja stran prevzame iz tabele.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.')

    g.h3('6.2.2', 'Dodajte polje Sales Order No. v glavo izposoje')
    g.lead('Kaj naredite:', 'tabeli Rental Header dodate polje Sales Order No. in ključ SalesOrder.')
    g.lead('Zakaj:', 'v polje se shrani številka ustvarjenega prodajnega naročila. Po njem akcija ugotovi, ali je naročilo že ustvarjeno, naročnika dogodkov pa po njem poiščeta izposojo, ki pripada prodajnemu naročilu.')
    k.code(g, P_RH, RH_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`field(8; ...)` – polje 8 je bilo do zdaj prosto, zato ga dobi Sales Order No. Številke polj ni treba dodeljevati po vrsti, vsaka pa mora biti v tabeli enolična.',
        '`Editable = false` – polja uporabnik ne ureja, izpolni ga samo koda.',
        '`TableRelation = "Sales Header"."No." where("Document Type" = const(Order))` – tabela Sales Header ima primarni ključ iz dveh polj (Document Type in No.), saj so v njej vse vrste prodajnih dokumentov (ponudbe, naročila, računi …). Pogoj `const(Order)` omeji relacijo na prodajna naročila.',
        '`key(SalesOrder; "Sales Order No.")` – sekundarni ključ, kot ključ CustomerStatus v Nalogi 5.3. Naročnika dogodkov iščeta izposojo po Sales Order No. ob knjiženju in brisanju vsakega prodajnega naročila, zato mora biti iskanje hitro.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.3', 'Dodajte proceduri za prodajno vrstico')
    g.lead('Kaj naredite:', 'codeunitu Rental Management dodate lokalni proceduri `InsertSalesLine` (ustvari eno prodajno vrstico iz vrstice izposoje) in `GetSalesItemNo` (določi artikel za prodajno vrstico).')
    g.lead('Zakaj:', 'prodajno vrstico boste ustvarjali na dveh mestih: pri ustvarjanju naročila (Korak 6.2.4) in pri korekciji, ko naročilo že obstaja (Korak 6.4.9). Zato je logika v ločeni proceduri.')
    k.code(g, P_MG, MG_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Ustvarjanje vrstice dokumenta v kodi:** `Init()` pripravi prazen zapis s privzetimi vrednostmi, nato nastavite primarni ključ (Document Type, Document No., Line No.) in zapis vstavite. Podobno ste v Nalogi 4.4 ustvarili začasno prodajno vrstico; ta vrstica pa je prava in se shrani v bazo.',
        '`SalesLine.Insert(true)` – `true` izvede trigger OnInsert tabele Sales Line. Standardna koda v njem preveri glavo dokumenta (npr. ali je naročilo odprto) in pripravi vrstico. Pri standardnih dokumentih vedno uporabite `Insert(true)` in `Modify(true)`, sicer obidete njihovo logiko.',
        '**Validate in ne `:=`:** ob validaciji polja `No.` Business Central iz artikla prenese opis, mersko enoto, knjižne skupine in prodajno ceno, ob validaciji `Quantity` in `Unit Price` pa izračuna znesek vrstice. Z neposredno prireditvijo (`:=`) bi bila vrstica brez teh podatkov in je ne bi bilo mogoče knjižiti.',
        '**Vrstni red validacij je pomemben:** `Description` validirate za `No.`, ker validacija artikla opis prepiše z opisom artikla. `Unit Price` validirate za `Quantity`, ker validacija količine lahko ceno ponovno poišče v prodajnih cenikih. `Line Discount %` validirate na koncu. Polja Amount ne nastavite: Business Central ga izračuna iz količine, cene in popusta.',
        '`SalesLine.Type::Item` – vrednost enuma Type v tabeli Sales Line (vrstica je artikel, ne npr. konto ali komentar).',
        '`local procedure GetSalesItemNo(RentalLine: Record "Rental Line"): Code[20]` – procedura z vrnjeno vrednostjo: tip vrednosti je za dvopičjem, vrednost pa vrne `exit(...)`. Klic `GetSalesItemNo(RentalLine)` lahko zato uporabite kot vrednost v drugem izrazu.',
        'Gnezdeni `if` stavki v GetSalesItemNo: artikel vrste kolesa se uporabi samo, če kolo in vrsta obstajata in je Rental Item No. izpolnjen. Sicer se izvajanje nadaljuje pod njimi.',
        '`RentalSetup.TestField("Default Rental Item No.")` – če privzeti artikel ni nastavljen, Business Central javi standardno napako, da mora imeti polje vrednost, in ustvarjanje naročila se prekine.',
    ])
    g.p('Proceduri sta lokalni, ker ju kliče samo koda v tem codeunitu. Dokler ju nobena procedura ne kliče, se projekt kljub temu prevede.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.4', 'Dodajte proceduro CreateSalesOrder')
    g.lead('Kaj naredite:', 'codeunitu Rental Management dodate proceduro `CreateSalesOrder`, ki iz vrnjene izposoje ustvari prodajno naročilo, in Label `RentalNotReturnedErr`.')
    g.lead('Zakaj:', 'procedura izvede vse zahteve za glavo in vrstice naročila. Naročila ne odpre, ampak ga vrne klicatelju, zato jo lahko uporabite tudi brez uporabniškega vmesnika (zahteva naloge).')
    k.code(g, P_MG, MG_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`var SalesHeader: Record "Sales Header"` – parameter `var` vrne ustvarjeno glavo klicatelju. Akcija na kartici z njim odpre naročilo.',
        '`RentalHeader.LockTable()` in `Get` – kot pri Start Rental (Korak 2.3.1): izposojo preberete znova in jo zaklenete, da dva uporabnika hkrati ne ustvarita dveh naročil.',
        '`RentalHeader.TestField("Sales Order No.", \'\')` – **TestField z vrednostjo** preveri, da ima polje navedeno vrednost (tu prazno). Če je naročilo že ustvarjeno, Business Central javi standardno napako, da mora biti Sales Order No. prazen, in navede trenutno vrednost.',
        '`RentalLine.IsEmpty()` z napako `NoRentalLinesErr` – izposoja brez vrstic ne more imeti naročila. Filtra po tipu vrstice ni, zato procedura prenese vse vrstice, tudi korekcije iz Naloge 6.4.',
        '`SalesHeader.Init()`, `"Document Type" := ...::Order` in `SalesHeader.Insert(true)` – trigger OnInsert tabele Sales Header dodeli številko naročila iz številske serije za prodajna naročila (Sales & Receivables Setup) in nastavi privzete vrednosti. Številke zato ne nastavite sami (v Nalogi 4.4 ste jo nastavili, ker je bil zapis začasen in se ni shranil).',
        '`SalesHeader.Validate("Sell-to Customer No.", ...)` – validacija stranke prenese ime, naslov, plačnika, plačilne pogoje in knjižne skupine stranke. Nato validirate datum dokumenta, datum knjiženja (oba `WorkDate()`) in Your Reference ter glavo shranite z `Modify(true)`.',
        '`LineNo += 10000` – operator `+=` prišteje vrednost spremenljivki (krajše za `LineNo := LineNo + 10000`). Vrstice dokumentov imajo številke v korakih po 10000, enako kot jih dodeli AutoSplitKey na strani.',
        'Na koncu se številka naročila zapiše v `RentalHeader."Sales Order No."`. Ker je vse v isti transakciji, se ob napaki kjerkoli v proceduri razveljavi tudi že ustvarjeno naročilo.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.5', 'Prikažite številko prodajnega naročila na kartici izposoje')
    g.lead('Kaj naredite:', 'na stran Rental Card dodate skupino Invoicing s poljem Sales Order No. Klik na številko odpre prodajno naročilo.')
    g.lead('Zakaj:', 'zahteva naloge: polje ni urejljivo, prikazano je v novi skupini, klik nanj odpre naročilo.')
    k.code(g, P_CARD, C_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnDrillDown()` – trigger polja na strani, ki se izvede, ko uporabnik klikne vrednost polja, ki ni urejljivo (prikazano je kot povezava). Nadomesti privzeto obnašanje klika.',
        '`SalesHeader.Get(SalesHeader."Document Type"::Order, Rec."Sales Order No.")` – Get s ključem iz dveh polj: vrednosti navedete v vrstnem redu polj primarnega ključa.',
        '`Page.Run(Page::"Sales Order", SalesHeader)` – odpre standardno stran Sales Order na zapisu SalesHeader. **Page.Run** stran odpre nemodalno: koda se nadaljuje takoj, uporabnik pa lahko dela na obeh straneh. `RunModal` iz Naloge 2.6 pa počaka, da uporabnik stran zapre. `Page::"Sales Order"` je ID strani, zapisan z imenom.',
        'Če naročilo ne obstaja več (npr. ker je bilo knjiženo), Get vrne `false` in klik ne naredi ničesar.',
        'Skupina Invoicing nima lastnosti `Editable = RentalEditable`, saj polje ni urejljivo v nobenem statusu.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.6', 'Dodajte akcijo Create Sales Order')
    g.lead('Kaj naredite:', 'na stran Rental Card dodate akcijo `CreateSalesOrder` in njen `actionref` v skupini Process.')
    g.lead('Zakaj:', 'akcija pokliče proceduro iz Koraka 6.2.4 in nato odpre ustvarjeno naročilo. Omogočena je samo na vrnjeni izposoji, ki še nima naročila.')
    k.code(g, P_CARD, C_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`Enabled = (Rec.Status = Rec.Status::Returned) and (Rec."Sales Order No." = \'\')` – izraz z dvema pogojema: akcija je omogočena samo, ko sta izpolnjena oba.',
        '`CurrPage.Update(false)` – kartica prebere izposojo znova, zato se prikaže nova vrednost Sales Order No. in akcija postane onemogočena.',
        '`Page.Run(Page::"Sales Order", SalesHeader)` – akcija odpre naročilo, ki ga je procedura vrnila v parametru `var`.',
        '`Image = Order` – ikona akcije.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.7', 'Ustvarite codeunit Rental Event Subscribers z naročnikom za knjiženje')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Codeunits/RentalEventSubscribers.Codeunit.al` s codeunitom 50101 in naročnikom dogodka `OnBeforePostSalesDoc`, ki prepreči knjiženje naročila, katerega izposoja nima statusa Returned.')
    g.lead('Zakaj:', 'knjiženje prodajnih dokumentov izvaja standardni codeunit Sales-Post, ki ga ne morete spremeniti. Vanj se vključite z naročnikom dogodka. Naročnike zberete v ločenem codeunitu, da so na enem mestu (zahteva naloge).')
    k.code(g, P_ES, ES_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Dogodek (event)** je točka v kodi, kjer objekt (**izdajatelj**, publisher) sporoči, da se nekaj dogaja. Codeunit Sales-Post na začetku knjiženja vsakega prodajnega dokumenta sproži dogodek `OnBeforePostSalesDoc`. **Naročnik** (subscriber) je procedura, ki jo Business Central ob dogodku pokliče samodejno. Tako standardno obnašanje razširite, ne da bi spreminjali standardno kodo.',
        '`[EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", \'OnBeforePostSalesDoc\', \'\', false, false)]` – atribut (v oglatih oklepajih nad proceduro) določa vrsto in ID izdajatelja, ime dogodka, ime elementa (uporablja se samo pri dogodkih polj, sicer je prazno) ter `SkipOnMissingLicense` in `SkipOnMissingPermission`. Z `false` se naročnik izvede vedno.',
        '**Parametri dogodka** morajo imeti enaka imena in tipe kot v izdajatelju. Podpis dogodka najdete v izdajatelju: v VS Code postavite kazalec na `"Sales-Post"` in pritisnite F12 (Go to Definition), nato v odprti datoteki poiščite `OnBeforePostSalesDoc`. Parametre, ki jih ne potrebujete, lahko izpustite; vodnik zapiše vse, kot referenčna rešitev.',
        '`var IsHandled: Boolean` – pogost vzorec v standardni kodi: če ga naročnik nastavi na `true`, standardna koda svojega dela ne izvede. Tu ga ne uporabite, ker knjiženja ne nadomestite, ampak ga z `Error` prekinete.',
        'Naročnik je `local procedure`: kliče ga samo Business Central ob dogodku. Ime procedure je poljubno; dobro ime pove, kaj naredi in ob katerem dogodku.',
        'Koda preveri samo naročila (`Document Type` = Order), poišče izposojo s to številko naročila in javi napako, če izposoja nima statusa Returned. Za prodajna naročila brez izposoje `FindFirst` vrne `false` in naročnik konča brez napake.',
        '**Lastnost Permissions na codeunitu** (`Permissions = tabledata "Rental Header" = rm;`) dodeli kodi v codeunitu posredne pravice: uporabnik, ki ima nad tabelo posredne pravice, lahko preko tega codeunita bere (r) in spreminja (m) izposoje, čeprav jih neposredno ne sme.',
        '**Atribut InherentPermissions** dodeli pravice ne glede na pravice uporabnika. Naročnik se sproži pri knjiženju vsakega prodajnega naročila, tudi pri uporabniku, ki permission seta izposoje sploh nima; brez tega atributa bi tak uporabnik dobil napako o manjkajočih pravicah nad Rental Header (namig naloge). Lastnost Permissions tu ne zadošča, ker velja samo za uporabnike, ki imajo nad tabelo vsaj posredne pravice.',
    ])
    g.p('Komentar na vrhu codeunita že omenja tudi brisanje: drugega naročnika dodate v naslednjem koraku.')
    g.p('V uporabniškem vmesniku do tega preverjanja običajno ne pridete: naročilo nastane samo iz vrnjene izposoje, ta pa statusa ne more več spremeniti (preklic izposoje z naročilom ni mogoč, Korak 6.2.9). Naročnik je varovalka za primer, ko bi izposojo spremenila druga koda.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.8', 'Dodajte naročnika za brisanje prodajnega naročila')
    g.lead('Kaj naredite:', 'codeunitu Rental Event Subscribers dodate naročnika dogodka `OnAfterDeleteEvent` tabele Sales Header, ki po brisanju neknjiženega naročila počisti Sales Order No. na izposoji.')
    g.lead('Zakaj:', 'po brisanju naročila mora biti mogoče ustvariti novo naročilo. Če je bilo naročilo knjiženo, mora povezava ostati kot zgodovinski podatek.')
    k.code(g, P_ES, ES_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Dogodki tabele:** vsaka tabela samodejno objavlja dogodke ob vstavljanju, spreminjanju, brisanju in preimenovanju zapisov (npr. `OnAfterDeleteEvent` po brisanju). Izdajatelj je tabela, zato je vrsta `ObjectType::Table`, ID pa `Database::"Sales Header"`.',
        '`var Rec: Record "Sales Header"; RunTrigger: Boolean` – parametra dogodkov tabele: izbrisani zapis in podatek, ali je bil pri brisanju izveden trigger OnDelete. Dogodek se sproži v obeh primerih.',
        '`Rec.IsTemporary()` – vrne `true`, če je zapis začasen (temporary, kot v Nalogi 4.4). Dogodki tabele se sprožijo tudi za začasne zapise, ti pa niso prava naročila, zato naročnik konča.',
        '`SalesInvoiceHeader.SetRange("Order No.", Rec."No.")` – knjižen prodajni račun (tabela Sales Invoice Header) hrani številko naročila, iz katerega je nastal. Ko Business Central naročilo v celoti knjiži, ga izbriše; ob tem se sproži ta dogodek, račun pa takrat že obstaja. Zato povezava na izposoji ostane.',
        '`RentalHeader.Modify()` – brez parametra je enako kot `Modify(false)`: trigger OnModify se ne izvede.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.9', 'Dovolite preklic vrnjene izposoje brez prodajnega naročila (DODATNO)')
    g.lead('Kaj naredite:', 'proceduri `CancelRental` dodate vejo za status Returned in Label `CancelSalesOrderExistsErr`, na kartici izposoje pa razširite pogoj za akcijo Cancel Rental.')
    g.lead('Zakaj:', 'zahteva DODATNO iz Naloge 2.6: preklic je dovoljen tudi za vrnjeno izposojo, če zanjo še ni bilo ustvarjeno prodajno naročilo. Zahteva je po nalogi neobvezna, vodnik pa jo izvede, ker jo referenčna rešitev vsebuje. Izvedete jo šele zdaj, ker potrebuje polje Sales Order No.')
    k.code(g, P_MG, MG_3)
    k.code(g, P_CARD, C_3)
    g.lead('Razlaga:', '')
    g.bullets([
        'V stavku `case` je nova veja `RentalHeader.Status::Returned`. Če naročilo obstaja, se javi napaka. Sicer se izvajanje nadaljuje za stavkom `case`, kjer se zapišeta razlog in status Cancelled. Kolesa so po vračilu že na voljo, zato jih ni treba spreminjati.',
        'Na kartici je `CanCancel` zdaj `true` za odprte in aktivne izposoje ter za vrnjene izposoje brez naročila.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.2.10', 'Dopolnite permission set, objavite in nastavite privzeti artikel')
    g.lead('Kaj naredite:', 'permission set dopolnite s codeunitom Rental Event Subscribers, aplikacijo objavite in v Rental Setup nastavite privzeti artikel RENTAL.')
    g.lead('Zakaj:', 'permission set mora pokrivati vse objekte. Privzeti artikel potrebuje procedura CreateSalesOrder za vse vrste koles brez lastnega artikla.')
    k.code(g, P_PS, PS_1)
    g.lead('Postopek:', '')
    g.numbered([
        'Prevedite projekt in ga objavite (Ctrl+F5).',
        'V iskalniku (Alt+Q) odprite **Rental Setup**. Na zavihku **Items** v polju **Default Rental Item No.** izberite artikel `RENTAL`. Izbira ponudi samo artikle tipa Service in Non-Inventory.',
        'Preverite, da je na zavihku Numbering še vedno nastavljena številska serija v polju Rental Nos.',
    ])
    g.slika('6.2-a', 'Stran Rental Setup z zavihkom Items in izbranim artiklom RENTAL v polju Default Rental Item No.')
    g.lead('Preverjanje:', 'objava uspe, na strani Rental Setup je privzeti artikel RENTAL.')

    # ================================================================== Naloga 6.3
    g.h2('Naloga 6.3:', 'Testiranje')
    g.zahteve([
        'Po implementaciji preverite, ali ustvarjanje prodajnega dokumenta deluje pravilno.',
        'Izvedite naslednje korake:',
        '- ustvarite testno izposojo',
        '- dodajte vrstice izposoje',
        '- zaključite izposojo',
        '- kliknite akcijo Create Sales Order',
        'Preverite:',
        '- ali se ustvari prodajni dokument',
        '- ali se ustvari glava dokumenta (Sales Header)',
        '- ali se ustvarijo vse prodajne vrstice (Sales Line)',
        '- ali se na vrstice pravilno prenesejo: opis, količina, cena, popust in znesek.',
        'Če želite ustvarjeno prodajno naročilo tudi knjižiti, preverite:',
        '- artikel RENTAL mora imeti pravilno nastavljene knjižne skupine',
        '- stranka mora imeti pravilno nastavljene knjižne skupine',
        '- na naročilu morajo biti pravilno izpolnjeni podatki za knjiženje',
        '- po potrebi popravite manjkajoče podatke na naročilu ali artiklu pred knjiženjem',
        'Nato lahko na ustvarjenem prodajnem naročilu izvedete akcijo:',
        '- Post oziroma Knjiži',
        'Po knjiženju preverite:',
        '- ali je nastal knjižen prodajni račun',
        '- ali so nastale knjižbe kupca',
        '- ali so nastale ustrezne glavne knjigovodske knjižbe',
    ])
    g.p('Izposojo, ki jo ustvarite v tej nalogi in katere naročilo knjižite, v nadaljevanju imenujemo **izposoja A**. Potrebovali jo boste še v Koraku 6.5.7.')

    g.h3('6.3.1', 'Pripravite in zaključite testno izposojo')
    g.lead('Kaj naredite:', 'ustvarite izposojo z dvema kolesoma, jo začnete in po treh dneh vrnete.')
    g.lead('Postopek:', '')
    g.numbered([
        'Na kartici testne stranke (npr. 10000) v skupini Rental Information preverite **Max Active Rentals**. Nastavite ga na vsaj `3`, da preizkusov ne ustavi omejitev aktivnih izposoj iz FAZE 5.',
        'Odprite **Rental List** in izberite **New**. Številka izposoje se dodeli iz serije, Rental Date je delovni datum.',
        'V **Customer No.** izberite testno stranko.',
        'Na vrstice dodajte dve kolesi s statusom Available različnih vrst, npr. `BIKE-001` (CITY) in `BIKE-003` (MTB). Cena se določi kot v FAZI 4.',
        'Izberite akcijo **Start Rental**. Status je Active.',
        'Delovni datum (zobnik → **My Settings** → **Work Date**) premaknite za tri dni naprej.',
        'Na kartici izposoje izberite **Process Return**. Status je Returned, Rental Days na obeh vrsticah je 3.',
    ])
    g.lead('Pričakovan rezultat:', 'izposoja A ima status Returned in dve vrstici. Akcija **Create Sales Order** je omogočena, Sales Order No. v skupini Invoicing je prazen.')

    g.h3('6.3.2', 'Ustvarite prodajno naročilo')
    g.lead('Postopek:', '')
    g.numbered([
        'Zapišite si Total Amount izposoje A ter Daily Rate, Rental Days, Line Discount % in Line Amount obeh vrstic.',
        'Izberite akcijo **Create Sales Order**. Odpre se stran Sales Order z novim naročilom.',
        'V glavi preverite: stranka (Customer No. oz. Customer Name) je stranka izposoje, **Document Date** in **Posting Date** sta delovni datum, **Your Reference** je številka izposoje A. Če kakšnega polja ne vidite, na zavihku General izberite **Show more**.',
        'V vrsticah preverite, da ima vsaka vrstica izposoje eno prodajno vrstico: Type `Item`, No. je artikel vrste kolesa (Rental Item No. iz Naloge 4.4) ali `RENTAL`, Description je opis kolesa, Quantity je Rental Days, Unit Price Excl. VAT je Daily Rate, Line Discount % je popust vrstice izposoje, Line Amount Excl. VAT pa je enak Line Amount vrstice izposoje.',
        'Preverite, da je **Total Excl. VAT** pod vrsticami enak Total Amount izposoje.',
        'Zaprite naročilo in se vrnite na kartico izposoje.',
    ])
    g.slika('6.3-a', 'Prodajno naročilo, ustvarjeno iz izposoje: glava z Your Reference in vrstici z opisom koles, količino, ceno in popustom')
    g.lead('Pričakovan rezultat:', 'naročilo ima glavo in vse vrstice s pravilno prenesenimi podatki. Na kartici izposoje je v skupini Invoicing izpolnjen Sales Order No., akcija Create Sales Order ni več omogočena.')

    g.h3('6.3.3', 'Knjižite prodajno naročilo')
    g.lead('Postopek:', '')
    g.numbered([
        'Na kartici izposoje A kliknite številko v polju **Sales Order No.**: odpre se prodajno naročilo.',
        'Pred knjiženjem preverite podatke za knjiženje: na zavihku Invoice Details naročila so izpolnjene knjižne skupine stranke, artikli na vrsticah pa imajo knjižne skupine (Korak 6.1.1). Če kaj manjka, dopolnite artikel ali stranko.',
        'Izberite akcijo **Post** (F9), v dialogu izberite **Ship and Invoice** in potrdite z OK.',
        'Business Central naročilo knjiži in ga izbriše. Če vas vpraša, ali želite odpreti knjižen račun, izberite Yes; sicer v iskalniku odprite **Posted Sales Invoices** in odprite zadnji račun stranke.',
        'Na knjiženem računu izberite akcijo **Find entries** (Navigate). Prikaže se seznam knjižb, ki jih je ustvarilo knjiženje.',
        'Vrnite se na kartico izposoje A in kliknite Sales Order No.',
    ])
    g.slika('6.3-b', 'Find entries za knjižen prodajni račun: knjižbe kupca (Cust. Ledger Entry) in glavne knjige (G/L Entry)')
    g.lead('Pričakovan rezultat:', 'nastal je knjižen prodajni račun z vrsticami izposoje. Find entries prikaže knjižbe kupca (Cust. Ledger Entry) in knjižbe glavne knjige (G/L Entry), med njimi knjižbo na kontu prodaje. Na izposoji A je Sales Order No. še vedno izpolnjen (naročilo je bilo knjiženo, zato naročnik iz Koraka 6.2.8 povezave ne počisti), klik nanj pa ne odpre ničesar, ker naročila ni več.')
    g.p('Če knjiženje javi napako o manjkajoči nastavitvi General Posting Setup ali VAT Posting Setup, ponovite Korak 6.1.2 za skupine, ki jih napaka navaja.')

    # ================================================================== Naloga 6.4
    g.h2('Naloga 6.4:', 'Korekcija izposoje')
    g.zahteve([
        'Po vračilu se lahko izkaže, da stranki ni mogoče zaračunati vseh dni izposoje (npr. zaradi okvare kolesa). Omogočiti morate korekcijo oziroma dobropis dni za posamezno kolo.',
        'Na tabelo Rental Line dodajte polje:',
        '- Line Type – tip vrstice (Rental, Adjustment)',
        '- Polje naj bo definirano kot Enum. Privzeta vrednost naj bo Rental; uporabnik polja ne ureja, prikažite pa ga na podstrani vrstic.',
        'Na strani Rental Card dodajte akcijo Add Adjustment. Ob kliku naj se odpre dialog, v katerem uporabnik izbere kolo (samo izmed koles na izposoji), vnese število dni in razlog korekcije. Privzeto število dni v dialogu naj bo 1.',
        'Pri implementaciji upoštevajte:',
        '- akcija je omogočena samo za izposoje s statusom Returned,',
        '- število dni mora biti vsaj 1, razlog mora biti vnesen,',
        '- skupno število odbitih dni za posamezno kolo ne sme preseči števila dni na originalni vrstici,',
        '- dnevna cena (Daily Rate) originalne vrstice mora biti večja od 0,',
        '- korekcija se zapiše kot nova vrstica tipa Adjustment z negativno dnevno ceno (Daily Rate) in enakim popustom kot na originalni vrstici; za opis vrstice korekcije uporabite vneseni razlog,',
        '- korekcijo je mogoče dodati samo, dokler za izposojo še ni ustvarjeno prodajno naročilo,',
        '- DODATNO: dovolite korekcijo tudi, ko prodajno naročilo že obstaja – korekcija se doda tudi nanj kot nova prodajna vrstica; naročilo mora imeti status Open in isto stranko kot izposoja; če naročila ni več (npr. ker je bilo že v celoti knjiženo), naj sistem javi napako in korekcije ne doda,',
        '- pri akcijah Start Rental, Process Return in pri preverjanju kolesa na vrstici naj se upoštevajo samo vrstice tipa Rental.',
        '- vrstice korekcij se vštevajo v Total Amount izposoje in v poročilo (Naloga 3.2), v analizo s Query objektom (Naloga 3.1) pa ne.',
        '**Namig:** za dialog uporabite stran tipa StandardDialog (kot pri preklicu v Nalogi 2.6), za izbiro kolesa pa lookup stran nad vrsticami tipa Rental te izposoje (kolo, opis, število dni).',
    ])
    g.p('Naloga je razdeljena na tri dele. Najprej vrstici izposoje dodate tip in ga upoštevate v obstoječi kodi (Koraki 6.4.1–6.4.6). Pri tem izvedete tudi zahtevo iz Naloge 3.1, da analiza upošteva samo vrstice tipa Rental, ki je bila tam odložena, ker polja Line Type še ni bilo (Korak 6.4.5). Nato v codeunitu napišete proceduro za korekcijo (Koraki 6.4.7–6.4.9), na koncu pa uporabniški vmesnik: lookup stran, dialog in akcijo (Koraki 6.4.10–6.4.15).')
    g.p('Zahtevo »korekcijo je mogoče dodati samo, dokler za izposojo še ni ustvarjeno prodajno naročilo« nadomesti zahteva DODATNO, ki korekcijo dovoli tudi na obstoječem odprtem naročilu (Korak 6.4.9). Total Amount in poročilo iz Naloge 3.2 vrstice korekcij vštevata brez sprememb kode, saj seštevata vse vrstice izposoje.')

    g.h3('6.4.1', 'Ustvarite enum Rental Line Type')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Enums/BikeRental/RentalLineType.Enum.al` z vrednostma Rental in Adjustment.')
    g.lead('Zakaj:', 'polje Line Type je tipa enum (zahteva naloge). Enum mora obstajati pred tabelo, ki ga uporablja.')
    k.code(g, P_ENUM, E[P_ENUM])
    g.p('Enum ne uvaja novih pojmov (enum Bicycle Status, Korak 1.2.1). Vrednost 0 (Rental) je privzeta vrednost polja.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.2', 'Dodajte polje Line Type na vrstico izposoje')
    g.lead('Kaj naredite:', 'tabeli Rental Line dodate polje 8 Line Type in ključ RentalLineType.')
    g.lead('Zakaj:', 'polje loči vrstice izposojenih koles od vrstic korekcij. Uporabnik ga ne ureja, privzeto je Rental. Ključ pospeši iskanje vrstic izposoje po tipu in kolesu, ki ga uporablja procedura za korekcijo.')
    k.code(g, P_RL, RL_1)
    g.lead('Razlaga:', '')
    g.bullets([
        'Polje 8 je bilo prosto (polje 9 Line Discount % ste dodali v FAZI 4). V tabeli je zapisano po vrsti številk, med poljema 7 in 9.',
        '`InitValue = Rental` – privzeta vrednost. Obstoječe vrstice v bazi imajo ob objavi vrednost 0, kar je prav Rental.',
        '`key(RentalLineType; "Rental No.", "Line Type", "Bicycle No.")` – sekundarni ključ s tremi polji v vrstnem redu filtrov, ki jih nastavi procedura za korekcijo.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.3', 'Upoštevajte tip vrstice v tabeli Rental Line')
    g.lead('Kaj naredite:', 'v kodi tabele Rental Line upoštevate tip vrstice: pri preverjanju podvojenega kolesa, pri kontroli negativne cene in pri ponovnem izračunu cene.')
    g.lead('Zakaj:', 'vrstica korekcije ima isto kolo kot originalna vrstica in negativno dnevno ceno. Preverjanje kolesa naj upošteva samo vrstice tipa Rental (zahteva naloge), negativna cena pa mora biti na korekciji dovoljena. Ceno korekcije določi procedura iz originalne vrstice, zato je izračun cene iz cenikov ne sme prepisati.')
    k.code(g, P_RL, RL_2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`ExistingRentalLine.SetRange("Line Type", "Line Type"::Rental)` – **enum v filtru**: SetRange sprejme vrednost enuma kot vsako drugo vrednost. `"Line Type"::Rental` je vrednost enuma, zapisana z imenom polja trenutnega zapisa.',
        '`if ("Line Type" = "Line Type"::Rental) and ("Daily Rate" < 0) then` – negativna cena javi napako samo na vrsticah tipa Rental.',
        '`if "Line Type" <> "Line Type"::Rental then exit;` v procedurah `RecalculateDailyRate` in `UpdateDailyRateForRentalDays` – na korekciji se cena ne izračuna znova. Brez tega bi validacija Rental Days na korekciji pri vrsti kolesa z artiklom (Naloga 4.4) negativno ceno prepisala s ceno iz prodajnega cenika.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.4', 'Upoštevajte tip vrstice v glavi izposoje in v Rental Management')
    g.lead('Kaj naredite:', 'filter `"Line Type" = Rental` dodate v proceduro `RecalculateRentalLinePrices` tabele Rental Header ter v procedure `StartRental`, `CancelRental` in `ProcessReturn`.')
    g.lead('Zakaj:', 'zahteva naloge: pri akcijah Start Rental in Process Return se upoštevajo samo vrstice tipa Rental. Enako velja za spreminjanje statusa koles pri preklicu in za ponoven izračun cen ob spremembi stranke ali datuma.')
    k.code(g, P_RH, RH_2)
    k.code(g, P_MG, MG_4)
    g.p('Korak ne uvaja novih pojmov. Korekcije nastanejo samo na vrnjenih izposojah, zato na odprtih in aktivnih izposojah filter danes ne spremeni rezultata. Z njim pa je koda pravilna tudi, če bi korekcije kdaj nastale prej.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.5', 'Izločite korekcije iz analize')
    g.lead('Kaj naredite:', 'podatkovnemu elementu RentalLine v query Rental Analysis dodate filter po tipu vrstice.')
    g.lead('Zakaj:', 'zahteva iz Naloge 3.1 »upoštevajte samo vrstice tipa Rental« je bila odložena do te naloge, ker polja Line Type v FAZI 3 še ni bilo. Vrstice korekcij se v analizo ne vštevajo.')
    k.code(g, P_Q, E[P_Q])
    g.p('`DataItemTableFilter` poznate iz Naloge 3.1 (filter Status na glavi izposoje). Filter `const(Rental)` uporablja ime vrednosti enuma.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.6', 'Prikažite tip vrstice na podstrani')
    g.lead('Kaj naredite:', 'na stran Rental Line Subpage kot prvi stolpec dodate polje Line Type.')
    g.lead('Zakaj:', 'zahteva naloge: polje je prikazano na podstrani vrstic, uporabnik ga ne ureja (`Editable = false` na tabeli).')
    k.code(g, P_SUB, E[P_SUB])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.7', 'Dodajte proceduro AddRentalAdjustment s kontrolami')
    g.lead('Kaj naredite:', 'codeunitu Rental Management dodate proceduro `AddRentalAdjustment` z vsemi kontrolami korekcije in pet Label-ov z besedili napak.')
    g.lead('Zakaj:', 'procedura je dolga, zato jo napišete v treh korakih. V tem koraku preveri vse pogoje iz naloge, v Koraku 6.4.8 zapiše vrstico korekcije, v Koraku 6.4.9 pa jo doda še na obstoječe prodajno naročilo. Kontrole so v codeunitu (in ne samo v dialogu), da procedura deluje pravilno tudi brez uporabniškega vmesnika.')
    k.code(g, P_MG, MG_5)
    g.lead('Razlaga:', '')
    g.bullets([
        '`RentalHeader.TestField(Status, RentalHeader.Status::Returned)` – TestField z vrednostjo enuma: če izposoja nima statusa Returned, Business Central javi standardno napako, da mora imeti Status vrednost Returned.',
        'Število dni in razlog procedura preveri enako kot razlog preklica v Nalogi 2.6 (`DelChr` odstrani presledke).',
        '`OriginalLine` – originalna vrstica tipa Rental za izbrano kolo. Če je ni, kolo ni na izposoji (`BicycleNotOnRentalErr`). Njena dnevna cena mora biti večja od 0 (`DailyRateZeroErr`).',
        '`ExistingAdjustment.CalcSums("Rental Days")` – **CalcSums** sešteje polje v vseh zapisih, ki ustrezajo filtrom, in vsoto zapiše v isto polje spremenljivke. Tako dobite število dni vseh dosedanjih korekcij za to kolo. Za razliko od FlowField-a (Total Amount) vsote ne opišete na tabeli, ampak jo izračunate v kodi.',
        'Skupaj z novo korekcijo število odbitih dni ne sme preseči števila dni originalne vrstice. Napaka `TooManyAdjustmentDaysErr` pove, koliko dni je še mogoče odbiti.',
    ])
    g.p('Procedura še nič ne zapiše in je še nobena akcija ne kliče. Label `BicycleNotOnRentalErr` ima enako besedilo kot Label v dialogu iz Koraka 6.4.13: procedura in dialog preverjata isto, vsak v svojem objektu.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.8', 'Zapišite vrstico korekcije')
    g.lead('Kaj naredite:', 'proceduri `AddRentalAdjustment` dodate zapis nove vrstice tipa Adjustment.')
    g.lead('Zakaj:', 'korekcija je nova vrstica izposoje z negativno dnevno ceno, enakim popustom kot originalna vrstica in razlogom v opisu (zahteva naloge).')
    k.code(g, P_MG, MG_6)
    g.lead('Razlaga:', '')
    g.bullets([
        '`AdjustmentLine.FindLast()` – **FindLast** poišče zadnji zapis, ki ustreza filtrom (po primarnem ključu). Nova vrstica dobi številko zadnje vrstice izposoje + 10000.',
        'Ključ, tip vrstice, kolo in opis nastavite z `:=`. Za `"Bicycle No."` ne uporabite Validate, ker bi trigger OnValidate preveril, ali je kolo na voljo in ali je že na izposoji, ter določil ceno iz cenika.',
        '`"Line Type"` nastavite pred validacijami: zaradi Koraka 6.4.3 validacija Rental Days na korekciji ne izračuna cene znova, negativna dnevna cena pa je dovoljena.',
        '`Validate("Daily Rate", -OriginalLine."Daily Rate")` – znak minus pred izrazom spremeni predznak. Validate izračuna Line Amount, ki je zato negativen.',
        '`AdjustmentLine.Insert(false)` – brez triggerja OnInsert. Ta (Korak 2.1.11) dovoli nove vrstice samo na odprtih izposojah, korekcija pa se doda vrnjeni izposoji. Kontrole, ki jih trigger obide, je procedura izvedla sama.',
    ])
    g.p('Na tej točki procedura korekcijo zapiše tudi, če prodajno naročilo že obstaja, na naročilo pa je ne doda. To dopolnite v naslednjem koraku.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.9', 'Dodajte korekcijo na obstoječe prodajno naročilo (DODATNO)')
    g.lead('Kaj naredite:', 'proceduri `AddRentalAdjustment` dodate preverjanje obstoječega prodajnega naročila, vstavljanje prodajne vrstice za korekcijo in Label `SalesOrderNotFoundErr`.')
    g.lead('Zakaj:', 'zahteva DODATNO iz Naloge 6.4: korekcija se doda tudi na obstoječe naročilo, ki mora biti odprto in imeti isto stranko kot izposoja; če naročila ni več, procedura javi napako. Zahteva je po nalogi neobvezna, vodnik pa jo izvede, ker jo referenčna rešitev vsebuje. Brez nje bi morala procedura korekcijo na izposoji z naročilom zavrniti.')
    k.code(g, P_MG, MG_7)
    g.lead('Razlaga:', '')
    g.bullets([
        'Naročilo procedura preveri pred zapisom vrstice korekcije: najprej vse kontrole, nato spremembe.',
        '`SalesHeader.TestField(Status, SalesHeader.Status::Open)` – izdanemu naročilu (Released) vrstic ni mogoče dodajati. `TestField("Sell-to Customer No.", RentalHeader."Customer No.")` preveri, da je stranka na naročilu ista kot na izposoji.',
        'Za zapisom vrstice korekcije procedura konča z `exit`, če izposoja nima naročila (Sales Order No. je prazen). Sicer poišče zadnjo prodajno vrstico naročila (`FindLast`) in s proceduro `InsertSalesLine` iz Koraka 6.2.3 doda novo vrstico z negativno ceno.',
        'Spremenljivka `NextLineNo` se uporabi dvakrat: najprej za številko vrstice izposoje, nato za številko prodajne vrstice.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.10', 'Ustvarite stran Rental Bicycle Lookup')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalAdjustment/RentalBicycleLookup.Page.al` s seznamom vrstic izposoje za izbiro kolesa.')
    g.lead('Zakaj:', 'namig naloge: za izbiro kolesa v dialogu uporabite lookup stran nad vrsticami tipa Rental te izposoje (kolo, opis, število dni). Stran mora obstajati pred dialogom, ki jo odpre.')
    k.code(g, P_LOOK, E[P_LOOK])
    g.lead('Razlaga:', '')
    g.bullets([
        '**Lookup stran** je seznam, iz katerega uporabnik izbere zapis. Stran je navaden seznam (`PageType = List`); kot lookup jo odpre koda v dialogu (Korak 6.4.13), ki ji nastavi tudi filtre.',
        'Stran nima `UsageCategory`, zato je ni v iskalniku, in nima `CardPageId`. Je samo za branje (`Editable = false`).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.11', 'Ustvarite dialog Rental Adjustment Dialog')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/Dialogs/RentalAdjustmentDialog.Page.al` z dialogom za vnos kolesa, števila dni in razloga.')
    g.lead('Zakaj:', 'namig naloge: dialog je stran tipa StandardDialog, kot dialog za preklic v Nalogi 2.6. Dialog zgradite v treh korakih: najprej polja, nato kontrole ob potrditvi, na koncu izbiro kolesa.')
    k.code(g, P_DLG, D_1)
    g.lead('Razlaga:', '')
    g.bullets([
        '**StandardDialog z več polji:** vsako polje prikazuje svojo globalno spremenljivko strani (`BicycleNo`, `AdjustmentDays`, `AdjustmentReason`). Ker polja niso iz tabele, imajo Caption in ToolTip zapisana na strani.',
        '`MinValue = 1` na polju strani – enako kot na polju tabele: vrednosti, manjše od 1, Business Central zavrne že ob vnosu.',
        '`trigger OnOpenPage()` z `AdjustmentDays := 1` – **privzeta vrednost** v dialogu: spremenljivka se nastavi ob odprtju strani, preden jo uporabnik vidi (zahteva naloge: privzeto število dni je 1).',
        'Spremenljivko `RentalNo` (številka izposoje) bo dialog potreboval za izbiro kolesa; nastavi jo kartica izposoje s proceduro iz Koraka 6.4.12.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.12', 'Dodajte kontrole ob potrditvi in procedure za kartico')
    g.lead('Kaj naredite:', 'dialogu dodate trigger `OnQueryClosePage` s kontrolami, tri Label-e ter procedure `GetBicycleNo`, `GetAdjustmentDays`, `GetReason` in `SetRentalNo`.')
    g.lead('Zakaj:', 'dialoga ni mogoče potrditi brez kolesa, z manj kot 1 dnem ali brez razloga (zahteva naloge). S procedurami kartica izposoje dialogu poda številko izposoje in po potrditvi prebere vnesene vrednosti.')
    k.code(g, P_DLG, D_2)
    g.p('Korak ne uvaja novih pojmov: enako ste naredili v dialogu za preklic (Naloga 2.6). Kontrola števila dni dopolnjuje MinValue: če uporabnik polje izprazni, je vrednost 0.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.13', 'Dodajte izbiro in preverjanje kolesa v dialogu')
    g.lead('Kaj naredite:', 'polju Bicycle No. v dialogu dodate triggerja `OnLookup` (izbira s strani Rental Bicycle Lookup) in `OnValidate` (preverjanje ročno vpisanega kolesa) ter Label `BicycleNotOnRentalErr`.')
    g.lead('Zakaj:', 'uporabnik lahko izbere samo kolo, ki je na tej izposoji v vrstici tipa Rental (zahteva naloge).')
    k.code(g, P_DLG, D_3)
    g.lead('Razlaga:', '')
    g.bullets([
        '**Zakaj OnLookup in ne TableRelation ali LookupPageId:** polje prikazuje spremenljivko, ne polja tabele. Izbiro je treba omejiti na vrstice izposoje, katere številka je v spremenljivki `RentalNo`, tega pa relacija ne more izraziti. Tabela Rental Line tudi nima LookupPageId. Zato izbiro odprete s kodo.',
        '`trigger OnLookup(var Text: Text): Boolean` – izvede se, ko uporabnik odpre izbiro v polju (puščica ob polju). Kolo zapišete neposredno v spremenljivko `BicycleNo`, zato trigger ne vrne vrednosti (vrne `false`) in Business Central parametra `Text` ne uporabi.',
        '`RentalBicycleLookup.SetTableView(RentalLine)` – stran prevzame filtre spremenljivke RentalLine: samo vrstice tipa Rental te izposoje.',
        '`LookupMode(true)` – stran se odpre v načinu izbire. `RunModal() = Action::LookupOK` pomeni, da je uporabnik zapis izbral in potrdil.',
        '`RentalBicycleLookup.GetRecord(RentalLine)` – prebere zapis, ki ga je uporabnik izbral na strani.',
        '`trigger OnValidate()` na polju strani – izvede se, ko uporabnik vrednost vpiše ročno. Preveri, ali je kolo na tej izposoji, sicer javi napako `BicycleNotOnRentalErr`.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.14', 'Dodajte akcijo Add Adjustment')
    g.lead('Kaj naredite:', 'na stran Rental Card dodate akcijo `AddAdjustment` in njen `actionref`.')
    g.lead('Zakaj:', 'akcija odpre dialog in po potrditvi pokliče proceduro AddRentalAdjustment. Omogočena je samo za vrnjene izposoje (zahteva naloge).')
    k.code(g, P_CARD, C_4)
    g.lead('Razlaga:', '')
    g.bullets([
        'Akcija je zgrajena enako kot Cancel Rental (Naloga 2.6): `SetRentalNo` poda številko izposoje, `RunModal` odpre dialog, ob preklicu akcija konča, sicer prebere vrednosti s procedurami `Get…` in jih poda codeunitu.',
        '`CurrPage.Update(false)` osveži kartico: nova vrstica se prikaže na podstrani, Total Amount se zmanjša.',
        '`Image = EditAdjustments` – ikona akcije. ToolTip že omenja posodobitev odprtega naročila (Korak 6.4.9).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('6.4.15', 'Dopolnite permission set in objavite')
    g.lead('Kaj naredite:', 'permission set dopolnite z novima stranema in aplikacijo objavite.')
    k.code(g, P_PS, E[P_PS])
    g.lead('Postopek:', '')
    g.numbered([
        'Prevedite projekt in ga objavite (Ctrl+F5).',
        'Odprite izposojo A (status Returned). Na podstrani je stolpec **Line Type** z vrednostjo Rental na obeh vrsticah.',
        'Izberite akcijo **Add Adjustment**. Odpre se dialog Add Rental Adjustment, Adjustment Days je 1.',
        'V polju Bicycle No. odprite izbiro: prikažeta se samo kolesi izposoje A. Izbiro zaprite, dialog pa zaprite s **Cancel**.',
    ])
    g.slika('6.4-a', 'Dialog Add Rental Adjustment s privzetim številom dni 1')
    g.slika('6.4-b', 'Lookup stran Select Rental Bicycle s kolesi izposoje')
    g.lead('Preverjanje:', 'objava uspe, dialog in izbira kolesa delujeta. Korekcije še ne dodajte: preizkus je v Nalogi 6.5.')

    # ================================================================== Naloga 6.5
    g.h2('Naloga 6.5:', 'Preizkus faze 6')
    g.zahteve([
        'Pred preizkusom preverite, ali sta v Rental Setup nastavljena privzeti artikel in številska serija ter ali ima testna stranka nastavljen Max Active Rentals. Nato preverite:',
        '- Create Sales Order je omogočena samo na vrnjeni izposoji brez naročila. Odpre se prodajno naročilo s stranko izposoje, delovnim datumom kot datumom dokumenta in knjiženja ter številko izposoje v Your Reference. Za vsako vrstico izposoje ima eno vrstico z artiklom vrste kolesa ali privzetim artiklom, opisom, količino, ceno in popustom. Znesek naročila je enak Total Amount izposoje.',
        '- Na kartici izposoje je izpolnjen Sales Order No. in klik nanj odpre naročilo. Akcija Create Sales Order ni več omogočena, preklic izposoje pa ni več mogoč.',
        '- Ko neknjiženo naročilo izbrišete, se Sales Order No. na izposoji počisti in naročilo lahko ustvarite ponovno.',
        '- Z akcijo Add Adjustment dodajte korekcijo. Lookup ponudi samo kolesa te izposoje. Brez razloga ali z 0 dnevi dialoga ni mogoče potrditi, prav tako ne morete odbiti več dni, kot jih ima originalna vrstica (skupaj s prejšnjimi korekcijami). Nova vrstica tipa Adjustment ima negativno dnevno ceno in razlog v opisu, Total Amount pa se zmanjša.',
        '- Na izposoji, za katero je prodajno naročilo že ustvarjeno, korekcije ni mogoče dodati. DODATNO: korekcija na izposoji z odprtim naročilom doda vrstico tudi na naročilo, pri izdanem naročilu (Released) pa javi napako.',
        '- Po knjiženju naročila (Naloga 6.3) ostane Sales Order No. na izposoji izpolnjen, nova korekcija pa javi napako, da naročila ni več.',
        '- Poročilo iz Naloge 3.2 izpiše tudi vrstice korekcij, query iz Naloge 3.1 pa jih ne prikaže.',
    ])
    g.p('Aplikacija je objavljena (Korak 6.4.15). Za preizkus potrebujete novo izposojo, ki jo v nadaljevanju imenujemo **izposoja B**. Izposoja A iz Naloge 6.3 ima knjiženo naročilo, potrebujete jo v Koraku 6.5.7. Ker je vodnik izvedel zahtevo DODATNO, se korekcija na izposoji z odprtim naročilom doda (Korak 6.5.6), namesto da bi javila napako.')

    g.h3('6.5.1', 'Priprava in omogočenost akcije Create Sales Order')
    g.numbered([
        'Odprite **Rental Setup**: izpolnjena sta Rental Nos. in Default Rental Item No. (RENTAL). Na kartici testne stranke je Max Active Rentals vsaj 3 (Korak 6.3.1).',
        'Ustvarite izposojo B za testno stranko z dvema kolesoma s statusom Available, npr. `BIKE-002` (CITY) in `BIKE-004` (MTB). Izposoja ima status Open: akcija **Create Sales Order** ni omogočena.',
        'Izberite **Start Rental**. Status je Active: Create Sales Order še vedno ni omogočena.',
        'Delovni datum premaknite za tri dni naprej in izberite **Process Return**. Status je Returned, Rental Days na obeh vrsticah je 3: Create Sales Order je omogočena.',
    ])
    g.lead('Pričakovan rezultat:', 'akcija Create Sales Order je omogočena samo na vrnjeni izposoji brez naročila.')

    g.h3('6.5.2', 'Prodajno naročilo in povezava z izposojo')
    g.numbered([
        'Na izposoji B izberite **Create Sales Order**. Odpre se prodajno naročilo.',
        'Preverite glavo in vrstice kot v Koraku 6.3.2: stranka, Document Date in Posting Date (delovni datum), Your Reference (številka izposoje B), za vsako vrstico izposoje ena vrstica z artiklom vrste kolesa ali RENTAL, opisom kolesa, količino 3, ceno in popustom. Total Excl. VAT je enak Total Amount izposoje B.',
        'Naročilo zaprite. Na kartici izposoje B je v skupini **Invoicing** izpolnjen Sales Order No.',
        'Kliknite številko naročila: odpre se isto naročilo. Zaprite ga.',
        'Na kartici izposoje B preverite akcije: **Create Sales Order** in **Cancel Rental** nista omogočeni.',
    ])
    g.slika('6.5-a', 'Kartica izposoje B s skupino Invoicing in izpolnjenim Sales Order No.; akciji Create Sales Order in Cancel Rental nista omogočeni')
    g.lead('Pričakovan rezultat:', 'naročilo vsebuje vse podatke izposoje, povezava na kartici odpre naročilo, drugega naročila ni mogoče ustvariti, preklic ni mogoč.')

    g.h3('6.5.3', 'Brisanje neknjiženega naročila')
    g.numbered([
        'Na kartici izposoje B kliknite Sales Order No. in na prodajnem naročilu izberite akcijo **Delete**. Brisanje potrdite.',
        'Vrnite se na kartico izposoje B (po potrebi jo zaprite in znova odprite).',
    ])
    g.lead('Pričakovan rezultat:', 'Sales Order No. je prazen, akciji Create Sales Order in Cancel Rental sta spet omogočeni. Naročila še ne ustvarite znova: najprej preizkusite korekcijo brez naročila.')

    g.h3('6.5.4', 'Korekcija na izposoji brez naročila')
    g.numbered([
        'Na izposoji B izberite **Add Adjustment**. V polju Bicycle No. odprite izbiro: prikažeta se samo kolesi izposoje B (BIKE-002 in BIKE-004).',
        'V Bicycle No. ročno vpišite kolo, ki ni na izposoji, npr. `BIKE-005`: prikaže se napaka »Bicycle BIKE-005 is not on rental RENT00002.« (namesto RENT00002 je številka izposoje B).',
        'Izberite `BIKE-002`, Reason pustite prazen in izberite **OK**: prikaže se napaka »Enter a reason for the adjustment.« Dialog ostane odprt.',
        'V Adjustment Days vnesite `0`: Business Central javi napako, da vrednost ne sme biti manjša od 1.',
        'Vnesite Adjustment Days `4` in Reason `Flat tire` ter izberite **OK**: prikaže se napaka »Only 3 additional days can be deducted for bicycle BIKE-002.« Korekcija se ne doda.',
        'Ponovite z Adjustment Days `1` in Reason `Flat tire`. Na podstrani se prikaže nova vrstica.',
        'Dodajte še eno korekcijo za BIKE-002 s 3 dnevi: prikaže se napaka »Only 2 additional days can be deducted for bicycle BIKE-002.«',
    ])
    g.slika('6.5-b', 'Napaka ob korekciji z več dnevi, kot jih ima originalna vrstica')
    g.slika('6.5-c', 'Vrstice izposoje B z novo vrstico tipa Adjustment, negativno dnevno ceno in razlogom v opisu')
    g.lead('Pričakovan rezultat:', 'nova vrstica ima Line Type Adjustment, kolo BIKE-002, Description »Flat tire«, Rental Days 1, Daily Rate z enako vrednostjo kot vrstica BIKE-002, a z negativnim predznakom, enak Line Discount % in negativen Line Amount. Total Amount izposoje se je zmanjšal za znesek enega dne izposoje kolesa BIKE-002 (po popustu).')

    g.h3('6.5.5', 'Ponovno naročilo s korekcijo')
    g.numbered([
        'Na izposoji B izberite **Create Sales Order**.',
        'Na naročilu preverite tri vrstice: dve za kolesi in tretjo za korekcijo z opisom »Flat tire«, količino 1 in negativno ceno.',
        'Total Excl. VAT je enak novemu Total Amount izposoje B. Naročilo zaprite.',
    ])
    g.lead('Pričakovan rezultat:', 'naročilo lahko po brisanju ustvarite znova, prenese tudi vrstico korekcije.')

    g.h3('6.5.6', 'Korekcija na izposoji z naročilom (DODATNO)')
    g.numbered([
        'Na izposoji B (naročilo je odprto) izberite **Add Adjustment**, izberite `BIKE-004`, Adjustment Days `1`, Reason `Brake repair` in **OK**.',
        'Na izposoji je nova vrstica korekcije. Kliknite Sales Order No.: naročilo ima četrto vrstico z opisom »Brake repair« in negativno ceno, Total Excl. VAT je enak Total Amount izposoje.',
        'Na naročilu izberite akcijo **Release**. Status naročila je Released. Naročilo zaprite.',
        'Na izposoji B ponovno dodajte korekcijo za BIKE-004 z 1 dnem: Business Central javi standardno napako, da mora imeti Status prodajnega naročila vrednost Open. Korekcija se ne doda ne na izposojo ne na naročilo.',
        'Na naročilu izberite **Reopen**, da je naročilo spet odprto.',
    ])
    g.lead('Pričakovan rezultat:', 'korekcija na izposoji z odprtim naročilom doda vrstico tudi na naročilo, pri izdanem naročilu javi napako.')
    g.p('Brez zahteve DODATNO bi morala korekcija na izposoji z naročilom vedno javiti napako (osnovna zahteva naloge).')

    g.h3('6.5.7', 'Korekcija po knjiženju naročila')
    g.numbered([
        'Odprite izposojo A iz Naloge 6.3. Sales Order No. je še vedno izpolnjen, čeprav je bilo naročilo knjiženo in izbrisano.',
        'Izberite **Add Adjustment**, izberite kolo izposoje A, Adjustment Days `1`, Reason `Late damage report` in **OK**.',
    ])
    g.lead('Pričakovan rezultat:', 'prikaže se napaka »Sales order S-ORD101001 no longer exists. It may have been fully posted or deleted. No adjustment was added.« (namesto S-ORD101001 je številka knjiženega naročila izposoje A). Na izposoji A ni nove vrstice.')

    g.h3('6.5.8', 'Poročilo in analiza')
    g.numbered([
        'Odprite **Rental List** in izberite akcijo **Rental Report**. V filtru izposoj vnesite številko izposoje B in izberite **Preview**.',
        'V poročilu so pri izposoji B vse vrstice, tudi korekciji z negativnima zneskoma. Seštevek je enak Total Amount izposoje B.',
        'Odprite analizo iz Naloge 3.1 (v iskalniku **Active Rentals Analysis**).',
    ])
    g.slika('6.5-d', 'Poročilo Rental Report z vrsticama korekcij pri izposoji B')
    g.lead('Pričakovan rezultat:', 'poročilo izpiše vrstice korekcij, analiza jih ne prikaže. Analiza prikazuje samo aktivne izposoje, korekcije pa nastanejo samo na vrnjenih, zato izposoje B v analizi sploh ni. Filter po tipu vrstice (Korak 6.4.5) zagotavlja, da korekcije v analizo ne bi prišle niti, če bi bila izposoja s korekcijo aktivna.')
    g.p('Delovni datum lahko zdaj nastavite nazaj na običajni datum.')

    g.h3plain('Povzetek faze 6')
    g.p('V FAZI 6 so nastali naslednji objekti:', keep_next=True)
    g.tree('''src/
├─ Codeunits/RentalEventSubscribers.Codeunit.al
├─ Enums/BikeRental/RentalLineType.Enum.al
└─ Pages/BikeRental/
   ├─ Dialogs/RentalAdjustmentDialog.Page.al
   └─ RentalAdjustment/RentalBicycleLookup.Page.al''')
    g.p('Spremenili so se:', keep_next=True)
    g.bullets([
        'tabele Rental Setup (Default Rental Item No.), Rental Header (Sales Order No., ključ SalesOrder, filter v RecalculateRentalLinePrices) in Rental Line (Line Type, ključ RentalLineType, upoštevanje tipa vrstice),',
        'codeunit Rental Management (CreateSalesOrder, AddRentalAdjustment, InsertSalesLine, GetSalesItemNo, filtri po tipu vrstice, preklic vrnjene izposoje),',
        'strani Rental Setup (skupina Items), Rental Card (skupina Invoicing, akciji Create Sales Order in Add Adjustment, pogoj CanCancel) in Rental Line Subpage (Line Type),',
        'query Rental Analysis (filter Line Type) in permission set.',
    ])
    g.p('Vsebina vseh datotek se mora ujemati z mapo `koda_po_fazah/faza6`.')
    g.p('V naslednji fazi boste te objekte dopolnili:', keep_next=True)
    g.bullets([
        'FAZA 7: objekti iz FAZE 6 se ne spreminjajo več. Permission set dobi nove objekte FAZE 7 (API strani in XMLport za uvoz koles).',
    ])

    k.konec()
