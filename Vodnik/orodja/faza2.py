# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 2 – Izposoja."""
from faze import STANJE, Koda, rm, rm_block, rm_lines, rm_label
import faza2_code as c

S = STANJE[1]
E = STANJE[2]

P_SETUP_T, P_SETUP_P, P_RSTATUS = c.P_SETUP_T, c.P_SETUP_P, c.P_RSTATUS
P_RH, P_RL, P_B, P_SUB, P_CARD, P_LIST = c.P_RH, c.P_RL, c.P_B, c.P_SUB, c.P_CARD, c.P_LIST
P_CANCEL, P_MGMT, P_PERM = c.P_CANCEL, c.P_MGMT, c.P_PERM

# ------------------------------------------------------------------ Rental Line po korakih
L5 = E[P_RL]                                                     # 2.1.12 (SumIndexFields)
L4 = rm(L5, '\n            SumIndexFields = "Line Amount";')     # 2.1.11 kontrola statusa
L3 = L4
for m in ('trigger OnInsert()', 'trigger OnModify()', 'trigger OnDelete()', 'local procedure EnsureRentalIsOpen()'):
    L3 = rm_block(L3, m)
L3 = rm_label(rm_label(L3, 'RentalHeaderNotFoundErr'), 'RentalNotOpenErr')   # 2.1.10 (DODATNO) predlog dni
L2 = rm(L3, c._RL_SUGGEST_CALL)
L2 = rm_block(L2, 'local procedure SuggestRentalDays()')       # 2.1.9 kontrole kolesa
_a = L2.index('\n\n            trigger OnValidate()\n            var\n                Bicycle: Record Bicycle;')
_b = L2.index('SetDailyRate(Bicycle);\n            end;') + len('SetDailyRate(Bicycle);\n            end;')
L1 = L2[:_a] + L2[_b:]
L1 = rm_block(L1, 'local procedure SetDailyRate(')
for lb in ('BicycleNotFoundErr', 'NoRentalTypeErr', 'BicycleAlreadyOnRentalErr', 'BicycleNotAvailableErr', 'RentalTypeNotFoundErr'):
    L1 = rm_label(L1, lb)                                        # 2.1.8 znesek vrstice
L0 = rm(L1, '''
            trigger OnValidate()
            begin
                if "Daily Rate" < 0 then
                    Error(NegativeDailyRateErr);

                CalculateLineAmount();
            end;''')
L0 = rm(L0, '''

            trigger OnValidate()
            begin
                CalculateLineAmount();
            end;''')
L0 = L0[:L0.index('\n\n    var\n')] + '\n}'                     # 2.1.7 polja in ključ

# ------------------------------------------------------------------ Rental Header po korakih
H0, H1, H2, H3, H4 = c.RH_1, c.RH_2, c.RH_3, c.RH_4, c.RH_5      # 2.1.4, 2.1.5, 2.1.6, 2.1.12, 2.1.13
H_ASSIST = c.RH_7                                                # 2.2.7 (DODATNO) ročne številke
H_LOOKUP = c.brez(H_ASSIST, c._RH_NO_VALIDATE, c._RH_ASSIST)    # 2.2.6 lookup
assert c.brez(H_LOOKUP, c._RH_LOOKUP) == H4

# ------------------------------------------------------------------ Rental Card po korakih
CARD_ASSIST = c.CARD_2                                           # 2.2.7
C2 = rm(CARD_ASSIST, '''

                    trigger OnAssistEdit()
                    begin
                        if Rec.AssistEdit(xRec) then
                            CurrPage.Update();
                    end;''')                                     # 2.2.4 urejanje glede na status
C1 = C2.replace('\n                Editable = RentalEditable;', '')
C1 = C1[:C1.index('\n\n    var\n')] + '\n}'                     # 2.2.3 podstran in Totals
C0 = rm_block(rm_block(C1, 'part(RentalLines;'), 'group(Totals)')  # 2.2.2 kartica
CARD_ACTIONS = c.CARD_3                                          # 2.3.4
CARD_CANCEL_FIELD = c.brez(E[P_CARD], c._CARD_CANCEL_ACTION, c._CARD_CANCEL_REF, c._CARD_CANCAN_VAR, c._CARD_CANCAN)  # 2.6.1

# ------------------------------------------------------------------ Rental Management po korakih
M1 = c.MGMT_1                                                    # 2.3.2 vrstice in kolesa
_a = M1.index('\n\n        RentalLine.FindSet();\n        repeat\n            RentalLine.TestField')
_b = M1.index('\n\n        RentalHeader.Status := RentalHeader.Status::Active;')
M0 = M1[:_a] + M1[_b:]
M0 = rm(M0, '        Bicycle.LockTable();\n\n')
M0 = rm(M0, '        Bicycle: Record Bicycle;\n        RentalType: Record "Rental Type";\n')
M0 = rm(M0, '        // Najprej preverimo vse vrstice, šele nato spremenimo status koles\n')
for lb in ('BicycleNotFoundErr', 'RentalTypeNotFoundErr', 'BicycleNotAvailableErr', 'MaxRentalDaysExceededErr'):
    M0 = rm_label(M0, lb)                                        # 2.3.1 codeunit s StartRental (glava)
M2 = c.MGMT_2                                                    # 2.3.3 ProcessReturn

PERM_23 = c.PERMSET_2_3

# napake (dobesedno iz Label-ov, za preizkuse)
ERR_DATE_AFTER = 'Rental Date cannot be after the Expected Return Date.'
ERR_RET_BEFORE = 'Expected Return Date cannot be before the Rental Date.'


def faza(g):
    k = Koda(2)
    g.h1('FAZA 2 – Izposoja')
    g.p('V tej fazi implementirate proces izposoje koles.')
    g.p('FAZA 2 nadaljuje iz stanja ob koncu FAZE 1 (`koda_po_fazah/faza1`). Ustvarite deset novih objektov: tabele Rental Setup, Rental Header in Rental Line, enum Rental Status, strani Rental Setup, Rental List, Rental Card, Rental Line Subpage in Rental Cancel Dialog ter codeunit Rental Management. Tabela Bicycle in permission set dobita dopolnitve.')

    # ================================================================== Naloga 2.1
    g.h2('Naloga 2.1:', 'Ustvarite tabeli Rental Header in Rental Line')
    g.zahteve([
        'Izposoja mora biti sestavljena iz glave (kdo, kdaj) in vrstic (katera kolesa).',
        'Pred izdelavo tabel ustvarite še tabelo Rental Setup (nastavitve izposoje) in pripadajočo stran Rental Setup. Tabela naj vsebuje polje Rental Nos. – številska serija izposoj (povezava na No. Series). Stran Rental Setup naj bo dosegljiva preko iskalnika in naj vedno prikazuje en sam zapis nastavitev. Številsko serijo v Business Central pripravite in jo na strani Rental Setup nastavite v Nalogi 2.4.',
        '**Namig:** zapis nastavitev ustvarite v triggerju OnOpenPage, če še ne obstaja (Get, Insert), na strani pa nastavite InsertAllowed in DeleteAllowed = false.',
        'Rental Header mora vsebovati:',
        '- No. - Enolična številka izposoje.',
        '- Customer No. - Šifra stranke, ki si izposoja kolesa (povezava na Customer).',
        '- Rental Date - Datum začetka izposoje.',
        '- Expected Return Date - Predviden datum vračila koles.',
        '- Actual Return Date - Dejanski datum vračila (izpolni se ob vračilu). Na kartici izposoje naj polje ne bo urejljivo.',
        '- Status - Status izposoje, ki določa, v kateri fazi je izposoja (Open, Active, Returned, Cancelled)',
        '- Polje status naj bo definirano kot Enum. Privzeta vrednost naj bo Open.',
        '- Total Amount - skupni znesek izposoje',
        '- Polje skupni znesek naj bo definirano kot FlowField.',
        '- Vrednost naj se izračuna kot vsota polja Line Amount iz pripadajočih vrstic izposoje',
        '- No. Series - Številska serija, iz katere je bila dodeljena številka izposoje.',
        'Rental Line mora vsebovati:',
        '- Rental No. - Povezava na glavo izposoje (Rental Header).',
        '- Line No. - Zaporedna številka vrstice. Številka naj se dodeli samodejno.',
        '- Bicycle No. - Šifra kolesa, ki se izposoja (povezava na Bicycle).',
        '- Description - Opis kolesa (naj se prenese iz tabele Bicycle).',
        '- Daily Rate - Cena izposoje na dan.',
        '- Rental Days - Število dni izposoje.',
        '- Line Amount - Znesek vrstice (izračunan podatek).',
        'Pri implementaciji upoštevajte:',
        '- Expected Return Date ne sme biti manjši od Rental Date (preverite ob vnosu obeh datumov).',
        '- Rental Days mora biti večji od 0. Privzeta vrednost naj bo 1.',
        '- DODATNO: ob izbiri kolesa na novi vrstici naj se število dni predlaga iz razlike med Expected Return Date in Rental Date (najmanj 1 dan).',
        '- Številka kupca ne sme biti prazna.',
        '- Kolo mora imeti status Available (Na voljo), da ga lahko izberete. Seznam za izbiro kolesa naj prikazuje samo razpoložljiva kolesa (TableRelation s pogojem).',
        '- Ob izbiri kolesa naj se opis samodejno prenese na vrstico.',
        '- Isto kolo ne sme biti na isti izposoji večkrat.',
        '- Znesek vrstice (Line Amount) se izračuna kot: Daily Rate × Rental Days.',
        '- Daily Rate na vrstici izposoje ne sme biti negativen (izjema so vrstice korekcij iz Naloge 6.4).',
        '- Skupni znesek (Total Amount) naj bo izračunan s pomočjo FlowField polja na tabeli Rental Header.',
        '- Total Amount naj sešteva vse vrednosti Line Amount iz tabele Rental Line, kjer je Rental Line.Rental No. = Rental Header.No.',
        '- Izposojo je mogoče izbrisati samo s statusom Open ali Cancelled; ob brisanju glave se izbrišejo tudi vse pripadajoče vrstice.',
        '- Vrstice izposoje je mogoče dodajati, spreminjati in brisati samo, ko ima izposoja status Open. Kontrolo implementirajte v triggerjih tabele Rental Line (OnInsert, OnModify, OnDelete).',
        '- Rental Date naj ima ob vnosu nove izposoje privzeto vrednost delovnega datuma (WorkDate). Datum nastavite že ob odprtju nove izposoje (trigger OnNewRecord na strani Rental Card), da kontrola Expected Return Date deluje pravilno že pri prvem vnosu.',
        '- Številka izposoje (No.) naj se ob vnosu nove izposoje samodejno dodeli iz številske serije v Rental Setup.',
        '- DODATNO: če številska serija dovoljuje ročne številke, naj uporabnik številko lahko vnese tudi sam, z gumbom ob polju (AssistEdit) pa naj lahko izbere drugo povezano serijo.',
        '**Namig:** številko vrstice dodeli podstran sama z lastnostjo AutoSplitKey. Kontrola statusa v triggerjih Rental Line ne sme ustaviti sistemskih sprememb vrstic v kasnejših nalogah (ponoven izračun dni ob vračilu, vrstice korekcij) – take zapise spreminjajte brez triggerjev, npr. z Modify(false) in Insert(false).',
    ])
    g.p('Tabeli zgradite postopoma: najprej nastavitve in enum, nato glavo in vrstice s polji, nato pa kontrole eno za drugo. Tako po vsakem koraku prevedete majhen del kode. Pravilo iz Naloge 1.2 (kolesa ni mogoče izbrisati, če je na izposoji Open ali Active) izvedete v Koraku 2.1.14. Datum ob odprtju nove izposoje (OnNewRecord) nastavite na kartici v Koraku 2.2.4, DODATNO ročne številke pa v Koraku 2.2.7, ker potrebujeta kartico izposoje.')

    # -- 2.1.1
    g.h3('2.1.1', 'Ustvarite tabelo Rental Setup')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Tables/BikeRental/RentalSetup.Table.al` s tabelo nastavitev izposoje in proceduro `GetSetup`.')
    g.lead('Zakaj:', 'številka izposoje se dodeljuje iz številske serije, ki jo uporabnik nastavi v Rental Setup. Tabela nastavitev ima vedno en sam zapis s prazno vrednostjo primarnega ključa.')
    k.code(g, P_SETUP_T, E[P_SETUP_T])
    g.lead('Razlaga:', '')
    g.bullets([
        '**Tabela nastavitev** (setup) je v Business Central običajen vzorec: tabela ima en sam zapis, primarni ključ `"Primary Key"` je prazen. Podobne so standardne tabele, npr. Sales & Receivables Setup.',
        '`TableRelation = "No. Series"` – povezava na standardno tabelo številskih serij Business Central. Ker ima tabela No. Series en sam primarni ključ (Code), polja ni treba navesti.',
        '`procedure GetSetup()` – **procedura** je poimenovan del kode, ki ga pokličete od drugod (npr. `RentalSetup.GetSetup()`). Procedura brez besede `local` je javna: kličejo jo lahko tudi drugi objekti.',
        '`Get()` brez parametrov prebere zapis s praznim primarnim ključem. Ker koda teče v tabeli, se `Get()` nanaša na trenutni zapis (Rec), zato po klicu `GetSetup()` spremenljivka vsebuje nastavitve.',
        '`if not Get() then Error(…)` – če zapisa ni, uporabnik dobi razumljivo napako namesto standardne napake »zapis ne obstaja«.',
        'Polje 3 Default Rental Item No. boste dodali v FAZI 6 (Naloga 6.2).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt (Ctrl+Shift+B). V oknu Problems ni napak.')

    # -- 2.1.2
    g.h3('2.1.2', 'Ustvarite stran Rental Setup')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalSetup.Page.al` s stranjo nastavitev.')
    g.lead('Zakaj:', 'stran mora biti dosegljiva preko iskalnika in vedno prikazovati en sam zapis. Zapis ustvari sama ob prvem odprtju (namig iz naloge).')
    k.code(g, P_SETUP_P, E[P_SETUP_P])
    g.lead('Razlaga:', '')
    g.bullets([
        '`UsageCategory = Administration` – stran se v iskalniku pojavi v skupini administracije (nastavitev).',
        '`InsertAllowed = false`, `DeleteAllowed = false` – uporabnik na strani ne more dodati novega zapisa niti izbrisati obstoječega. Tako ostane en sam zapis.',
        '`trigger OnOpenPage()` – trigger strani, ki se izvede ob odprtju strani, preden se prikažejo podatki.',
        '`Rec.Reset()` odstrani morebitne filtre. `Rec.Init()` pripravi prazen zapis s privzetimi vrednostmi, `Rec.Insert()` ga shrani. Če zapis že obstaja, ga `Rec.Get()` prebere in stran ga prikaže.',
        'Skupina Items s poljem Default Rental Item No. pride v FAZI 6.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.3
    g.h3('2.1.3', 'Ustvarite enum Rental Status')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Enums/BikeRental/RentalStatus.Enum.al` s štirimi statusi izposoje.')
    g.lead('Zakaj:', 'polje Status v glavi izposoje mora biti enum z vrednostmi Open, Active, Returned in Cancelled. Enum mora obstajati pred tabelo, ki ga uporablja.')
    k.code(g, P_RSTATUS, E[P_RSTATUS])
    g.p('Enum je enak po zgradbi kot Bicycle Status iz Koraka 1.2.1. Statusi si sledijo po procesu: nova izposoja je Open, z akcijo Start Rental postane Active, z akcijo Process Return Returned, s preklicem pa Cancelled.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.4
    g.h3('2.1.4', 'Ustvarite tabelo Rental Header s polji')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Tables/BikeRental/RentalHeader.Table.al` z glavo izposoje: polja No., Customer No., Rental Date, Expected Return Date, Actual Return Date, Status in No. Series ter primarni ključ.')
    g.lead('Zakaj:', 'glava izposoje pove, kdo si izposoja kolesa in kdaj. Polje Total Amount (7) dodate v Koraku 2.1.12, ko obstaja tabela vrstic, ki jo sešteva.')
    k.code(g, P_RH, H0)
    g.lead('Razlaga:', '')
    g.bullets([
        '`TableRelation = Customer."No."` – povezava na standardno tabelo strank Customer. Business Central ponudi izbiro stranke in ne dovoli vnosa neobstoječe stranke. `NotBlank = true` izpolni pravilo »številka kupca ne sme biti prazna«.',
        '`field(6; Status; Enum "Rental Status")` z `InitValue = Open` – nova izposoja ima status Open.',
        '`Editable = false` na polju v tabeli – polja No. Series uporabnik nikjer ne more urejati; nastavi ga koda (Korak 2.1.6).',
        'Številke polj si ne sledijo brez vrzeli: polje 7 (Total Amount) dodate v Koraku 2.1.12, polje 8 (Sales Order No.) v FAZI 6, polje 10 (Cancellation Reason) v Nalogi 2.6. Številka polja je stalna, zato jo ob kasnejšem dodajanju izberete tako, kot je v končni rešitvi.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.5
    g.h3('2.1.5', 'Dodajte kontrolo datumov')
    g.lead('Kaj naredite:', 'poljema Rental Date in Expected Return Date dodate trigger `OnValidate`, besedili napak pa zapišete v Label-a.')
    g.lead('Zakaj:', 'pravilo »Expected Return Date ne sme biti manjši od Rental Date (preverite ob vnosu obeh datumov)«. Ker lahko uporabnik najprej vnese katerikoli datum, kontrolo potrebujeta obe polji.')
    k.code(g, P_RH, H1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`0D` je prazen datum. Kontrola se izvede samo, ko sta izpolnjena oba datuma, sicer bi bil vnos prvega datuma vedno napačen.',
        'Pri Rental Date se preverja »datum izposoje je po predvidenem vračilu«, pri Expected Return Date pa »predvideno vračilo je pred datumom izposoje«. Gre za isto pravilo, napaki pa uporabniku povesta, katero polje je spremenil.',
        'Enak datum izposoje in vračila je dovoljen (izposoja v istem dnevu).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.6
    g.h3('2.1.6', 'Dodelite številko izposoje iz številske serije')
    g.lead('Kaj naredite:', 'tabeli dodate trigger `OnInsert`, ki novi izposoji dodeli številko iz serije v Rental Setup in nastavi datum izposoje.')
    g.lead('Zakaj:', 'pravili »številka izposoje naj se ob vnosu nove izposoje samodejno dodeli iz številske serije v Rental Setup« in »Rental Date naj ima ob vnosu nove izposoje privzeto vrednost delovnega datuma«. Če serija ni nastavljena, mora koda javiti napako (Naloga 2.4).')
    k.code(g, P_RH, H2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`NoSeries: Codeunit "No. Series"` – spremenljivka tipa **codeunit**. Codeunit je objekt s kodo (procedurami); "No. Series" je standardni codeunit Business Central za delo s številskimi serijami.',
        '`NoSeries.GetNextNo("No. Series")` vrne naslednjo prosto številko iz serije in jo v seriji označi kot porabljeno.',
        '`RentalSetup.GetSetup()` prebere nastavitve (Korak 2.1.1), `RentalSetup.TestField("Rental Nos.")` pa javi napako, če serija v nastavitvah ni izbrana.',
        '`if "No." = \'\' then` – številka se dodeli samo, če je uporabnik ni vnesel sam (DODATNO v Koraku 2.2.7).',
        '`WorkDate()` vrne **delovni datum** Business Central. Uporabnik ga nastavi v My Settings (zobnik → My Settings → Work Date) in je lahko drugačen od današnjega datuma.',
        'Kontrola datumov je ponovljena v OnInsert, ker se zapis lahko vstavi tudi iz kode, brez vnosa polj na strani. Datum na kartici nastavite že ob odprtju nove izposoje (Korak 2.2.4).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.7
    g.h3('2.1.7', 'Ustvarite tabelo Rental Line s polji')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Tables/BikeRental/RentalLine.Table.al` z vrsticami izposoje: sedem polj in primarni ključ.')
    g.lead('Zakaj:', 'vrstice povedo, katera kolesa so na izposoji, po kakšni ceni in koliko dni. Kontrole in izračune dodate v naslednjih korakih.')
    k.code(g, P_RL, L0)
    g.lead('Razlaga:', '')
    g.bullets([
        '`TableRelation = "Rental Header"."No."` – vrstica je povezana z glavo izposoje.',
        '`TableRelation = Bicycle."No." where(Status = const(Available))` – **relacija s pogojem**: izbira kolesa ponudi samo kolesa s statusom Available (zahteva »seznam za izbiro kolesa naj prikazuje samo razpoložljiva kolesa«). `const(Available)` je stalna vrednost, s katero se primerja polje Status tabele Bicycle.',
        'Primarni ključ je sestavljen iz dveh polj: `key(PK; "Rental No.", "Line No.")`. Vrstico enolično določata številka izposoje in številka vrstice. Številko vrstice dodeli podstran (lastnost AutoSplitKey, Korak 2.2.1), zato je v tabeli ne nastavljate.',
        '`MinValue = 1` in `InitValue = 1` na Rental Days izpolnita pravilo »Rental Days mora biti večji od 0, privzeta vrednost 1«.',
        'Line Amount je izračunan podatek: `Editable = false`, vrednost nastavi koda (Korak 2.1.8).',
        'Kot v tabeli Bicycle med lastnostmi tabele in `fields` ni prazne vrstice. ToolTip-i že omenjajo cenik, prodajne cenike in korekcije iz kasnejših faz.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.8
    g.h3('2.1.8', 'Izračunajte znesek vrstice')
    g.lead('Kaj naredite:', 'poljema Daily Rate in Rental Days dodate trigger `OnValidate`, ki izračuna Line Amount, tabeli pa lokalno proceduro `CalculateLineAmount` in Label za negativno ceno.')
    g.lead('Zakaj:', 'pravili »Line Amount = Daily Rate × Rental Days« in »Daily Rate na vrstici izposoje ne sme biti negativen«. Izračun potrebujeta dve polji, zato je v skupni proceduri.')
    k.code(g, P_RL, L1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`local procedure CalculateLineAmount()` – **lokalna procedura** je vidna samo znotraj objekta (tabele Rental Line). Tako druga koda ne more poklicati izračuna mimo pravil tabele.',
        '`Round(…)` zaokroži znesek na natančnost zneskov (privzeto 0,01).',
        'Negativna cena ni preprečena z `MinValue`, ampak s kodo, ker bodo vrstice korekcij v Nalogi 6.4 imele negativno ceno. Kontrolo boste tam dopolnili.',
        'Med lastnostjo ToolTip in triggerjem polja Daily Rate ni prazne vrstice (kot v referenčni rešitvi).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.9
    g.h3('2.1.9', 'Preverite kolo in prenesite opis in ceno')
    g.lead('Kaj naredite:', 'polju Bicycle No. dodate trigger `OnValidate` s kontrolami kolesa, prenosom opisa in dnevne cene ter proceduro `SetDailyRate`.')
    g.lead('Zakaj:', 'pravila »kolo mora imeti status Available«, »ob izbiri kolesa naj se opis samodejno prenese«, »isto kolo ne sme biti na isti izposoji večkrat«. Dnevna cena se v tej fazi prenese iz vrste kolesa (Rental Type).')
    k.code(g, P_RL, L2)
    g.lead('Razlaga:', '')
    g.bullets([
        'Spremenljivki `Bicycle` in `ExistingRentalLine` sta lokalni spremenljivki triggerja. `ExistingRentalLine` je druga spremenljivka iste tabele (Rental Line): z njo iščete po ostalih vrsticah, ne da bi spremenili trenutno vrstico (Rec).',
        '`SetFilter("Line No.", \'<>%1\', "Line No.")` – **filter z izrazom**: `<>%1` pomeni »različno od«, `%1` pa se zamenja z vrednostjo za vejico. Tako trenutne vrstice ne primerjate same s sabo.',
        '`IsEmpty()` vrne true, če filtru ne ustreza noben zapis. Je hitrejši od `FindFirst`, kadar zapisa ne potrebujete, ampak samo preverjate, ali obstaja.',
        'Čeprav TableRelation ponudi samo razpoložljiva kolesa, uporabnik lahko številko vpiše ročno ali jo nastavi koda. Zato je kontrola statusa tudi v triggerju. V napaki se status izpiše z imenom vrednosti enuma (npr. Rented).',
        '`SetDailyRate(Bicycle: Record Bicycle)` – procedura s **parametrom**: ob klicu `SetDailyRate(Bicycle)` dobi prebrano kolo. Parameter je kopija zapisa; sprememba parametra ne vpliva na klicatelja (razen pri parametrih z `var`, ki jih spoznate v Nalogi 2.3).',
        '`Validate("Daily Rate", RentalType."Daily Rate")` nastavi ceno in sproži OnValidate polja Daily Rate, ta pa izračuna Line Amount. Če bi ceno nastavili z `:=`, se znesek ne bi izračunal.',
        'V FAZI 4 boste SetDailyRate dopolnili tako, da bo ceno najprej iskala v ceniku.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.10
    g.h3('2.1.10', 'Predlagajte število dni iz datumov glave (DODATNO)')
    g.lead('Kaj naredite:', 'ob izbiri kolesa na novi vrstici se število dni predlaga iz razlike med Expected Return Date in Rental Date na glavi.')
    g.lead('Zakaj:', 'DODATNO pravilo iz naloge. Po nalogi je neobvezno, vodnik pa ga izvede, ker ga referenčna rešitev vsebuje.')
    k.code(g, P_RL, L3)
    g.lead('Razlaga:', '')
    g.bullets([
        '`if xRec."Bicycle No." = \'\' then` – xRec je vrstica pred spremembo. Če prej ni imela kolesa, gre za novo vrstico in dni predlagate. Če uporabnik na obstoječi vrstici zamenja kolo, ostane število dni, ki ga je morda vnesel sam.',
        'Razlika dveh datumov (`"Expected Return Date" - "Rental Date"`) je celo število dni.',
        'Predlog dni je pred `SetDailyRate`, ker izračun zneska v SetDailyRate že uporabi pravo število dni.',
        'Če glave ni ali datuma nista izpolnjena, procedura z `exit` konča brez spremembe in ostane privzeta vrednost 1.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.11
    g.h3('2.1.11', 'Dovolite spremembe vrstic samo na odprti izposoji')
    g.lead('Kaj naredite:', 'tabeli Rental Line dodate triggerje `OnInsert`, `OnModify` in `OnDelete`, ki pokličejo proceduro `EnsureRentalIsOpen`.')
    g.lead('Zakaj:', 'pravilo »vrstice izposoje je mogoče dodajati, spreminjati in brisati samo, ko ima izposoja status Open«, s kontrolo v triggerjih tabele.')
    k.code(g, P_RL, L4)
    g.lead('Razlaga:', '')
    g.bullets([
        '`trigger OnModify()` se izvede pred shranjevanjem spremenjenega zapisa. Skupaj z OnInsert in OnDelete pokrije vse spremembe vrstic, ne glede na to, na kateri strani ali v kateri kodi nastanejo.',
        'Odgovor na namig naloge: triggerji tabele se izvedejo pri `Insert(true)`, `Modify(true)` in `Delete(true)` ter pri spremembah na strani. Pri `Insert(false)`, `Modify(false)` in `DeleteAll(false)` se ne izvedejo. Zato bo vračilo koles (Korak 2.3.3) število dni na vrsticah aktivne izposoje shranilo z `Modify(false)`, sicer bi ga ta kontrola ustavila.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.12
    g.h3('2.1.12', 'Dodajte skupni znesek izposoje (FlowField)')
    g.lead('Kaj naredite:', 'glavi izposoje dodate polje 7 Total Amount kot FlowField, ključu vrstic pa `SumIndexFields`.')
    g.lead('Zakaj:', 'pravili »Total Amount naj bo FlowField« in »sešteva vse vrednosti Line Amount iz tabele Rental Line, kjer je Rental Line.Rental No. = Rental Header.No.«.')
    k.code(g, P_RH, H3)
    k.code(g, P_RL, L5)
    g.lead('Razlaga:', '')
    g.bullets([
        '**FlowField** (`FieldClass = FlowField`) je polje, ki se ne shrani v bazo, ampak se izračuna ob prikazu. Na strani Business Central vrednost izračuna sam, v kodi pa jo morate izračunati z `CalcFields` (npr. `RentalHeader.CalcFields("Total Amount")`).',
        '`CalcFormula = Sum("Rental Line"."Line Amount" where("Rental No." = field("No.")))` – vsota polja Line Amount vseh vrstic, katerih Rental No. je enak polju No. trenutne glave. `field("No.")` pomeni vrednost polja v trenutnem zapisu.',
        '`Editable = false` – FlowField-a ni mogoče vnesti, zato ga uporabnik ne ureja.',
        '`SumIndexFields = "Line Amount"` na ključu vrstic – SQL Server vodi vnaprej izračunane vsote po tem ključu, zato je seštevek hiter tudi pri velikem številu vrstic. Prvi del ključa (Rental No.) se ujema s filtrom v CalcFormula.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.13
    g.h3('2.1.13', 'Omejite brisanje izposoje')
    g.lead('Kaj naredite:', 'glavi izposoje dodate trigger `OnDelete`, ki dovoli brisanje samo s statusom Open ali Cancelled in izbriše vrstice.')
    g.lead('Zakaj:', 'pravilo »izposojo je mogoče izbrisati samo s statusom Open ali Cancelled; ob brisanju glave se izbrišejo tudi vse pripadajoče vrstice«.')
    k.code(g, P_RH, H4)
    g.lead('Razlaga:', '')
    g.bullets([
        '`Status in [Status::Open, Status::Cancelled]` – operator `in` preveri, ali je vrednost v naštetem seznamu. `not (…)` pogoj obrne.',
        '`RentalLine.DeleteAll(false)` izbriše vse vrstice, ki ustrezajo filtru (SetRange na Rental No.). Parameter `false` pomeni brez triggerja OnDelete vrstic: preklicana izposoja nima več statusa Open, zato bi kontrola iz Koraka 2.1.11 brisanje sicer ustavila.',
        'Label `RentalDeleteNotAllowedErr` izpiše številko in status izposoje.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.1.14
    g.h3('2.1.14', 'Preprečite brisanje kolesa na izposoji')
    g.lead('Kaj naredite:', 'tabeli Bicycle dodate trigger `OnDelete` in Label `BicycleIsOnRentalErr`.')
    g.lead('Zakaj:', 'pravilo iz Naloge 1.2 »kolesa ni mogoče izbrisati, če je na izposoji s statusom Open ali Active«. Zdaj, ko obstajata tabeli izposoje, ga lahko izvedete.')
    k.code(g, P_B, E[P_B])
    g.lead('Razlaga:', '')
    g.bullets([
        '`RentalLine.FindSet()` poišče prvi zapis, ki ustreza filtru, in pripravi branje vseh naslednjih. Vrne false, če zapisa ni.',
        '`repeat … until RentalLine.Next() = 0;` – **zanka** čez vse najdene vrstice. `Next()` se premakne na naslednji zapis in vrne 0, ko zapisov ni več.',
        'Za vsako vrstico se prebere glava (`RentalHeader.Get`). Napaka se javi samo, če je izposoja Open ali Active; kolo na vrnjeni ali preklicani izposoji lahko izbrišete.',
        'Label je v razdelku `var` pred obstoječim `StatusManagedByRentalErr`, trigger pa za triggerjem OnInsert.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ================================================================== Naloga 2.2
    g.h2('Naloga 2.2:', 'Ustvarite naslednje strani (Pages)')
    g.zahteve([
        'Uporabniku omogočite delo z izposojo preko uporabniškega vmesnika. To storite tako, da ustvarite naslednje strani.',
        '- Rental List',
        '- Rental Card (stran tipa Document)',
        '- Rental Line Subpage (stran tipa ListPart)',
        'Pri implementaciji upoštevajte:',
        '- Rental List naj prikazuje ključne podatke iz glave izposoje.',
        '- Rental Card naj vsebuje vsa polja iz glave izposoje. Izjema je tehnično polje No. Series. Polja smiselno razporedite v skupine (npr. General, Dates, Totals).',
        '- Rental Line Subpage naj omogoča vnos in pregled vrstic.',
        '- Iz Rental List mora biti omogočeno odpiranje Rental Card.',
        '- Rental Line Subpage mora biti povezan z Rental Card preko polja Rental No. To pomeni, da se na kartici izposoje prikazujejo samo vrstice, kjer je Rental Line.Rental No. enak Rental Header.No..',
        '- Skupni znesek (Total Amount) naj se na kartici osveži takoj po spremembi vrstice.',
        '- Polja na Rental Card in vrstice izposoje naj bodo urejljiva samo, ko ima izposoja status Open. Akcije naj bodo omogočene glede na status izposoje. Polja Status, Actual Return Date in Total Amount naj ne bodo urejljiva nikoli.',
        '**Namig:** za osvežitev uporabite lastnost UpdatePropagation na podstrani in CurrPage.Update.',
    ])
    g.p('Strani ustvarite v vrstnem redu, v katerem se med seboj uporabljajo: podstran (kartica jo vsebuje), kartica (seznam jo odpira) in seznam. Akcije kartice dodate v Nalogi 2.3, ko obstaja codeunit, ki ga kličejo.')

    # -- 2.2.1
    g.h3('2.2.1', 'Ustvarite podstran Rental Line Subpage')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalLineSubpage.Page.al` s podstranjo vrstic izposoje.')
    g.lead('Zakaj:', 'podstran omogoča vnos in pregled vrstic na kartici izposoje. Številko vrstice dodeli sama (namig iz Naloge 2.1), po vsaki spremembi pa osveži kartico, da se Total Amount takoj posodobi.')
    k.code(g, P_SUB, E[P_SUB])
    g.lead('Razlaga:', '')
    g.bullets([
        '`PageType = ListPart` – del strani v obliki seznama, ki se prikaže znotraj druge strani (kartice). Samostojno se ne odpira, zato nima UsageCategory.',
        '`AutoSplitKey = true` – podstran nove vrstice sama oštevilči: zadnje polje primarnega ključa (Line No.) dobi vrednost med sosednjima vrsticama (običajno 10000, 20000 …).',
        '`DelayedInsert = true` – vrstica se shrani šele, ko jo uporabnik zapusti. Tako se triggerji tabele izvedejo nad izpolnjeno vrstico.',
        'Trigger `OnValidate` na polju strani se izvede po triggerju OnValidate polja v tabeli. Tu ga uporabite za `CurrPage.Update(true)`: vrstica se shrani in stran se osveži, zato se znesek vrstice in skupni znesek na kartici takoj prikažeta.',
        'Polja Line Type in Line Discount % podstran dobi v FAZAH 6 in 4.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.2.2
    g.h3('2.2.2', 'Ustvarite stran Rental Card')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalCard.Page.al` s kartico izposoje in skupinama General in Dates.')
    g.lead('Zakaj:', 'kartica izposoje prikaže vsa polja glave razen tehničnega polja No. Series. Status in Actual Return Date uporabnik ne ureja.')
    k.code(g, P_CARD, C0)
    g.lead('Razlaga:', '')
    g.bullets([
        '`PageType = Document` – stran za dokument z glavo in vrsticami (kot prodajno naročilo). Glava je v skupinah, vrstice pa bodo v podstrani (naslednji korak).',
        '`Editable = false` na polju strani – polje na tej strani ni urejljivo, čeprav ga tabela dovoljuje spreminjati (Status in Actual Return Date nastavlja koda).',
        'Kartica nima UsageCategory: uporabnik jo odpre iz seznama Rental List (Korak 2.2.5).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.2.3
    g.h3('2.2.3', 'Na kartico dodajte vrstice in skupni znesek')
    g.lead('Kaj naredite:', 'kartici dodate podstran vrstic (`part`) in skupino Totals s poljem Total Amount.')
    g.lead('Zakaj:', 'pravili »Rental Line Subpage mora biti povezan z Rental Card preko polja Rental No.« in »skupni znesek naj se na kartici osveži takoj po spremembi vrstice«.')
    k.code(g, P_CARD, C1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`part(RentalLines; "Rental Line Subpage")` – vstavi podstran v kartico. RentalLines je ime dela strani.',
        '`SubPageLink = "Rental No." = field("No.")` – podstran prikaže samo vrstice, katerih Rental No. je enak polju No. glave, in novim vrsticam to vrednost nastavi sama.',
        '`UpdatePropagation = Both` – ko se podstran osveži (CurrPage.Update v Koraku 2.2.1), se osveži tudi kartica. Tako se Total Amount takoj posodobi.',
        'Total Amount je FlowField z `Editable = false`, zato ni urejljiv.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.2.4
    g.h3('2.2.4', 'Omejite urejanje kartice in nastavite datum nove izposoje')
    g.lead('Kaj naredite:', 'kartici dodate spremenljivko `RentalEditable`, ki določa urejljivost skupin in vrstic, ter triggerja `OnNewRecord` in `OnAfterGetCurrRecord`.')
    g.lead('Zakaj:', 'pravili »polja na Rental Card in vrstice izposoje naj bodo urejljiva samo, ko ima izposoja status Open« in »datum nastavite že ob odprtju nove izposoje (trigger OnNewRecord na strani Rental Card)« iz Naloge 2.1.')
    k.code(g, P_CARD, C2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`var RentalEditable: Boolean;` – globalna spremenljivka strani. Lastnost `Editable = RentalEditable` skupine ali dela strani ne vsebuje stalne vrednosti, ampak spremenljivko: urejljivost se spreminja glede na zapis.',
        '`trigger OnAfterGetCurrRecord()` se izvede vsakič, ko stran prikaže (drug) zapis. Tu se izračuna `RentalEditable := Rec.Status = Rec.Status::Open;`.',
        'Parameter `BelowxRec` triggerja OnNewRecord pove, ali uporabnik nov zapis vstavlja pod trenutnega. Tu ga ne uporabljate.',
        '`trigger OnNewRecord(BelowxRec: Boolean)` se izvede, ko uporabnik začne nov zapis (akcija New), preden vnese karkoli. Datum izposoje je zato nastavljen že pred vnosom Expected Return Date in kontrola iz Koraka 2.1.5 deluje že pri prvem vnosu.',
        'Polja Status, Actual Return Date in Total Amount so needitabilna že sama (`Editable = false`), zato ostanejo needitabilna tudi na odprti izposoji.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.2.5
    g.h3('2.2.5', 'Ustvarite stran Rental List')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/RentalList.Page.al` s seznamom izposoj.')
    g.lead('Zakaj:', 'seznam prikazuje ključne podatke glave izposoje in odpira kartico Rental Card.')
    k.code(g, P_LIST, E[P_LIST])
    g.lead('Razlaga:', '')
    g.bullets([
        '`RefreshOnActivate = true` – seznam se osveži, ko se uporabnik vrne nanj s kartice. Tako so status in znesek na seznamu vedno pravi.',
        'Ostale lastnosti poznate iz seznamov FAZE 1. Akcijo za poročilo boste seznamu dodali v FAZI 3.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.2.6
    g.h3('2.2.6', 'Povežite tabelo Rental Header s seznamom')
    g.lead('Kaj naredite:', 'tabeli Rental Header dodate lastnosti `LookupPageId` in `DrillDownPageId`.')
    g.lead('Zakaj:', 'izbira izposoje v drugih poljih (npr. Rental No.) in pregled podrobnosti bosta uporabljala seznam Rental List, kot v Korakih 1.3.3 in 1.3.6.')
    k.code(g, P_RH, H_LOOKUP)
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.2.7
    g.h3('2.2.7', 'Omogočite ročno številko in izbiro serije (DODATNO)')
    g.lead('Kaj naredite:', 'polju No. v glavi izposoje dodate trigger `OnValidate`, tabeli proceduro `AssistEdit`, kartici pa trigger `OnAssistEdit` na polju No.')
    g.lead('Zakaj:', 'DODATNO pravilo iz Naloge 2.1: če serija dovoljuje ročne številke, jo uporabnik vnese sam, z gumbom ob polju (AssistEdit) pa izbere drugo povezano serijo. Po nalogi je neobvezno, vodnik pa ga izvede, ker ga referenčna rešitev vsebuje.')
    k.code(g, P_RH, H_ASSIST)
    k.code(g, P_CARD, CARD_ASSIST)
    g.lead('Razlaga:', '')
    g.bullets([
        '`NoSeries.TestManual(RentalSetup."Rental Nos.")` javi napako, če serija ne dovoljuje ročnih številk (polje Manual Nos. v seriji). Če jih dovoljuje, se polje No. Series izprazni, ker številka ni iz serije.',
        '`procedure AssistEdit(OldRentalHeader: Record "Rental Header"): Boolean` – procedura z **vrnjeno vrednostjo** tipa Boolean. `exit(true)` konča proceduro in vrne true. Če se procedura konča brez `exit`, vrne privzeto vrednost (false).',
        '`NoSeries.LookupRelatedNoSeries(…)` odpre seznam serije in z njo povezanih serij (Relationships v No. Series). Če uporabnik izbere serijo, procedura iz nje dodeli novo številko.',
        '`trigger OnAssistEdit()` na polju strani prikaže gumb »…« ob polju. Ob kliku pokliče proceduro tabele; `CurrPage.Update()` prikaže novo številko.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # ================================================================== Naloga 2.3
    g.h2('Naloga 2.3:', 'Proces izposoje')
    g.zahteve([
        'V tej nalogi boste implementirali logiko, ki omogoča začetek izposoje in vračilo koles. Uporabnik mora imeti možnost:',
        '- začeti izposojo (ko stranka prevzame kolesa)',
        '- zaključiti izposojo (ko stranka vrne kolesa)',
        'V ta namen morate v obstoječo stran Rental Card dodati še akciji Start Rental in Process Return. Logiko za delovanje gumbov implementirajte v Codeunit-u Rental Management. Akcija na strani naj samo pokliče ustrezno proceduro codeunita in nato osveži stran.',
        'Ko uporabnik klikne akcijo Start Rental, mora sistem najprej preveriti:',
        '- ali je status izposoje Open',
        '- ali izposoja vsebuje vsaj eno vrstico',
        '- ali so vsa izbrana kolesa na voljo (Status = Available)',
        '- ali sta na izposoji izpolnjena stranka (Customer No.) in datum izposoje (Rental Date)',
        '- ali datum izposoje (Rental Date) ni kasnejši od delovnega datuma (izposoje ni mogoče začeti vnaprej)',
        '- ali število dni izposoje (Rental Days) na nobeni vrstici ne presega največjega dovoljenega števila dni (Max Rental Days) za vrsto kolesa',
        '- ali imajo vse vrstice izpolnjeni polji Bicycle No. in Rental Days ter ali vsa kolesa z vrstic obstajajo v sistemu',
        '- ali stranka še ni dosegla največjega dovoljenega števila aktivnih izposoj (kontrolo dodate v Nalogi 5.3)',
        'Če kateri od zgornjih pogojev ni izpolnjen, naj sistem prikaže ustrezno napako. Nato je potrebno izvesti spremembe:',
        '- vsem kolesom na vrsticah nastavite status → Rented',
        '- status izposoje spremenite v → Active',
        'Ko uporabnik klikne akcijo Process Return, mora sistem najprej preveriti:',
        '- ali je status izposoje Active',
        '- ali izposoja vsebuje vsaj eno vrstico',
        '- ali vsa kolesa iz vrstic obstajajo v sistemu',
        '- ali datum vračila ni manjši od datuma izposoje (datum izposoje mora biti izpolnjen)',
        'Če kateri od zgornjih pogojev ni izpolnjen, naj sistem prikaže ustrezno napako.',
        'Nato je potrebno izvesti spremembe:',
        '- vsem kolesom nastavite status → Available',
        '- nastavite datum vračila na delovni datum → Actual Return Date = WorkDate',
        '- status izposoje spremenite v → Returned',
        '- na vseh vrsticah ponovno izračunajte Rental Days glede na dejansko trajanje izposoje (Actual Return Date – Rental Date, najmanj 1 dan) in s tem tudi Line Amount',
        'Ker lahko z izposojami hkrati dela več uporabnikov, naj akcija Start Rental kolesa pred preverjanjem statusa prebere z zaklepanjem (LockTable). Sicer bi lahko dva uporabnika hkrati izposodila isto kolo.',
        'Uporabni nasveti:',
        '- uporabite SetRange za filtriranje vrstic',
        '- uporabite IsEmpty() za preverjanje, ali obstajajo vrstice',
        '- uporabite repeat ... until za zanko',
        '- uporabite Get() za branje kolesa',
        '- uporabite Modify() za shranjevanje sprememb',
        '- uporabite LockTable() pred branjem zapisov, ki jih boste spreminjali (zaklep velja do konca transakcije)',
    ])
    g.p('Kontrolo največjega števila aktivnih izposoj stranke dodate v FAZI 5 (Naloga 5.3). Procedura StartRental je dolga, zato jo zgradite v dveh korakih: najprej kontrole glave izposoje, nato kontrole vrstic in spremembo statusa koles. Na koncu naloge dopolnite permission set in aplikacijo objavite.')

    # -- 2.3.1
    g.h3('2.3.1', 'Ustvarite codeunit Rental Management s kontrolami glave')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Codeunits/RentalManagement.Codeunit.al` s codeunitom in proceduro `StartRental`, ki zaklene in preveri glavo izposoje ter ji nastavi status Active.')
    g.lead('Zakaj:', 'logika akcij je v codeunitu, ne na strani (zahteva naloge). Tako jo lahko kličejo tudi drugi objekti, akcija pa ostane kratka.')
    k.code(g, P_MGMT, M0)
    g.lead('Razlaga:', '')
    g.bullets([
        '`codeunit 50100 "Rental Management"` – **codeunit** je objekt, ki vsebuje samo kodo: procedure in globalne spremenljivke. Nima polj ali postavitve.',
        '`procedure StartRental(var RentalHeader: Record "Rental Header")` – parameter z besedo `var` se prenese po sklicu: procedura dela z istim zapisom kot klicatelj, zato kartica po klicu vidi nov status. Brez `var` bi procedura dobila kopijo.',
        '`RentalHeader.LockTable()` – **zaklepanje**: od tega trenutka do konca transakcije Business Central zapise te tabele bere z zaklepanjem (drugi uporabnik jih ne more hkrati spremeniti). `RentalHeader.Get(RentalHeader."No.")` nato prebere zadnje stanje glave iz baze, ne stanje, ki je bilo na kartici ob odprtju.',
        '`TestField("Customer No.")`, `TestField("Rental Date")` – stranka in datum izposoje morata biti izpolnjena.',
        '`if RentalHeader."Rental Date" > WorkDate() then Error(…)` – izposoje ni mogoče začeti pred datumom izposoje.',
        '`RentalHeader.Status := RentalHeader.Status::Active;` in `RentalHeader.Modify(true)` – nov status se shrani; `true` pomeni, da se izvede trigger OnModify tabele (glava ga trenutno nima, zato je to dobra navada za prihodnje dopolnitve).',
        'Labele codeunita so v razdelku `var` na koncu objekta, za procedurami.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.3.2
    g.h3('2.3.2', 'Preverite vrstice in izposodite kolesa')
    g.lead('Kaj naredite:', 'proceduri `StartRental` dodate kontrolo vseh vrstic in zanko, ki kolesom nastavi status Rented.')
    g.lead('Zakaj:', 'pravila »vsa kolesa na voljo«, »Rental Days ne presega Max Rental Days«, »vse vrstice imajo Bicycle No. in Rental Days, kolesa obstajajo« in zaklepanje koles pred preverjanjem statusa.')
    k.code(g, P_MGMT, M1)
    g.lead('Razlaga:', '')
    g.bullets([
        '`Bicycle.LockTable()` – kolesa se berejo z zaklepanjem, preden se preveri njihov status. Če dva uporabnika hkrati začneta izposojo z istim kolesom, drugi počaka, da prvi konča, nato pa vidi status Rented in dobi napako.',
        'Dve zanki: prva samo preverja, druga spreminja. Če bi se ob tretji vrstici javila napaka, se sicer vse spremembe ob napaki razveljavijo, a ločeni zanki naredita kodo preglednejšo in ne spreminjata koles, dokler ni preverjeno vse.',
        '`RentalLine.FindSet()` pred drugo zanko začne branje znova od prvega zapisa.',
        '`Bicycle.Status := Bicycle.Status::Rented;` – status se nastavi z neposredno dodelitvijo. Kontrola iz Koraka 1.2.3 (OnValidate polja Status) se zato ne izvede (odgovor na namig v Nalogi 1.2). `Bicycle.Modify(true)` izvede trigger OnModify tabele Bicycle, ki ga nima, zato je sprememba dovoljena.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.3.3
    g.h3('2.3.3', 'Dodajte proceduro ProcessReturn')
    g.lead('Kaj naredite:', 'codeunitu dodate proceduro `ProcessReturn` z dvema Label-oma.')
    g.lead('Zakaj:', 'vračilo koles: kontrole iz naloge, kolesa postanejo Available, Actual Return Date je delovni datum, status je Returned, število dni na vrsticah se izračuna po dejanskem trajanju.')
    k.code(g, P_MGMT, M2)
    g.lead('Razlaga:', '')
    g.bullets([
        '`ActualRentalDays: Integer` – lokalna spremenljivka za dejansko število dni (najmanj 1).',
        '`RentalLine.Validate("Rental Days", ActualRentalDays)` sproži izračun zneska (Korak 2.1.8). `RentalLine.Modify(false)` vrstico shrani **brez** triggerja OnModify: glava je ta trenutek še Active, zato bi kontrola iz Koraka 2.1.11 spremembo ustavila (namig iz Naloge 2.1).',
        'Status glave se spremeni šele na koncu, ko so vse vrstice obdelane.',
        'Label `ReturnBeforeRentalDateErr` ima v codeunitu drugačno besedilo kot istoimenski Label v tabeli Rental Header. Label-i so lokalni za objekt, zato se imeni ne motita.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.3.4
    g.h3('2.3.4', 'Dodajte akciji Start Rental in Process Return')
    g.lead('Kaj naredite:', 'kartici izposoje dodate razdelek `actions` z akcijama StartRental in ProcessReturn ter ju promovirate.')
    g.lead('Zakaj:', 'akcija na strani naj samo pokliče proceduro codeunita in osveži stran. Akcije so omogočene glede na status (Naloga 2.2).')
    k.code(g, P_CARD, CARD_ACTIONS)
    g.lead('Razlaga:', '')
    g.bullets([
        '`actions` → `area(Processing)` – razdelek akcij strani. `action(StartRental)` je akcija, ki jo uporabnik vidi v meniju strani.',
        '`Enabled = Rec.Status = Rec.Status::Open;` – akcija je omogočena samo, ko je izraz resničen. Izraz se izračuna za vsak prikazan zapis.',
        '`Image = Start` – ikona akcije iz nabora standardnih ikon Business Central.',
        '`trigger OnAction()` – koda, ki se izvede ob kliku. `RentalManagement: Codeunit "Rental Management"` je lokalna spremenljivka, s katero pokličete proceduro codeunita.',
        '`CurrPage.Update(false)` osveži stran brez ponovnega shranjevanja zapisa (zapis je shranil codeunit).',
        '`area(Promoted)` → `group(Category_Process)` → `actionref(…)` – **promovirane akcije** se prikažejo v vrstici akcij na vrhu strani (skupina Process). `actionref` se sklicuje na obstoječo akcijo.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    # -- 2.3.5
    g.h3('2.3.5', 'Dopolnite permission set in objavite aplikacijo')
    g.lead('Kaj naredite:', 'permission set dopolnite z novimi tabelami, stranmi in codeunitom FAZE 2 ter aplikacijo objavite.')
    g.lead('Zakaj:', 'permission set mora pokrivati vse objekte rešitve (zahteva iz uvoda). Naloga 2.4 potrebuje objavljene strani.')
    k.code(g, P_PERM, PERM_23)
    g.lead('Postopek:', '')
    g.numbered([
        'Prevedite projekt in ga objavite s Ctrl+F5.',
        'V iskalniku (Alt+Q) poiščite `Rental List` in `Rental Setup` in preverite, da se odpreta. Nove izposoje še ne ustvarjajte: brez številske serije bi javila napako (Naloga 2.4).',
    ])
    g.p('Vnosi so razvrščeni po vrsti objekta (tabledata, table, codeunit, page) in po abecedi. Stran Rental Cancel Dialog dodate v Nalogi 2.6.')
    g.slika('2.3-a', 'Prazna stran Rental Setup s poljem Rental Nos. v skupini Numbering')
    g.lead('Preverjanje:', 'objava uspe brez napak, strani Rental List in Rental Setup sta v iskalniku.')

    # ================================================================== Naloga 2.4
    g.h2('Naloga 2.4:', 'Nastavitev številske serije in Rental Setup')
    g.zahteve([
        'Preden vnesete prvo izposojo, morate v Business Central pripraviti številsko serijo, iz katere se dodeljujejo številke izposoj, in jo nastaviti na strani Rental Setup. Brez nje vnos nove izposoje ne bo deloval: koda iz Naloge 2.1 mora v tem primeru javiti napako, da serija ni nastavljena.',
        'Koraki:',
        '- V iskalniku odprite stran No. Series in z akcijo New dodajte novo serijo, npr. Code: RENT, Description: Izposoje koles. Označite Default Nos., da se številke dodeljujejo samodejno. Manual Nos. označite, če želite dovoliti tudi ročni vnos številk.',
        '- Za novo serijo odprite vrstice (akcija Lines) in vnesite vrstico z začetno številko (Starting No.), npr. RENT00001. Starting Date pustite prazen ali vnesite datum, ki ni poznejši od delovnega datuma, sicer serija na delovni datum ne bo veljavna.',
        '- Preko iskalnika odprite stran Rental Setup. Ob prvem odprtju stran sama ustvari zapis nastavitev. V polje Rental Nos. izberite serijo RENT.',
        '- Na Rental List z akcijo New ustvarite izposojo in preverite, ali je dobila številko RENT00001, datum izposoje enak delovnemu datumu in status Open.',
        '- DODATNO: če ste označili Manual Nos., preverite še ročni vnos številke in izbiro serije z gumbom ob polju No. (AssistEdit).',
        'Polje Default Rental Item No. dodate na Rental Setup in ga izpolnite v Fazi 6.',
    ])

    g.h3('2.4.1', 'Preverite napako brez nastavitev')
    g.lead('Kaj naredite:', 'preverite, da nova izposoja brez nastavljene serije javi napako.')
    g.numbered([
        'Odprite Rental List in izberite **New**. Odpre se kartica Rental Card z delovnim datumom v Rental Date.',
        'V Customer No. izberite poljubno stranko (npr. 10000) in zapustite polje. Business Central poskusi zapis shraniti (OnInsert).',
        'Prikaže se standardna napaka, da mora imeti Rental Nos. v Rental Setup vrednost (zapis nastavitev je nastal, ko ste v Koraku 2.3.5 odprli stran Rental Setup). Če strani Rental Setup še ne bi bilo, bi koda javila napako »The rental setup has not been created yet. Open the Rental Setup page and fill in the setup fields.« Kartico zaprite brez shranjevanja.',
    ])
    g.lead('Pričakovan rezultat:', 'izposoje brez številske serije ni mogoče shraniti.')

    g.h3('2.4.2', 'Ustvarite številsko serijo RENT')
    g.lead('Postopek:', '')
    g.numbered([
        'V iskalniku odprite **No. Series** in izberite **New**.',
        'Vnesite Code `RENT` in Description `Izposoje koles`. Označite **Default Nos.** in **Manual Nos.** (Manual Nos. potrebujete za preizkus DODATNO v Koraku 2.4.5).',
        'Za vrstico RENT izberite akcijo **Lines**. V novo vrstico vnesite Starting No. `RENT00001`. Starting Date pustite prazen. Stran zaprite.',
    ])
    g.slika('2.4-a', 'Stran No. Series z vrstico RENT in stran No. Series Lines z začetno številko RENT00001')
    g.lead('Preverjanje:', 'v seznamu No. Series je serija RENT, polje Starting No. kaže RENT00001.')

    g.h3('2.4.3', 'Nastavite Rental Setup')
    g.numbered([
        'V iskalniku odprite **Rental Setup**.',
        'V polju Rental Nos. izberite serijo `RENT`. Stran zaprite.',
    ])
    g.slika('2.4-b', 'Stran Rental Setup z izbrano serijo RENT')
    g.lead('Preverjanje:', 'ob ponovnem odprtju strani je v Rental Nos. serija RENT. Akcij New in Delete na strani ni.')

    g.h3('2.4.4', 'Ustvarite prvo izposojo')
    g.numbered([
        'Odprite **Rental List** in izberite **New**.',
        'V Customer No. izberite stranko (npr. 10000) in zapustite polje.',
    ])
    g.slika('2.4-c', 'Kartica Rental Card nove izposoje RENT00001 s statusom Open')
    g.lead('Pričakovan rezultat:', 'izposoja dobi številko RENT00001, Rental Date je delovni datum, Status je Open. Izposojo pustite odprto, v Nalogi 2.5 ji dodate vrstice.')

    g.h3('2.4.5', 'Preizkusite ročno številko in izbiro serije (DODATNO)')
    g.numbered([
        'Na Rental List izberite **New** in v polje No. vpišite `TEST-001`. Ker ima serija RENT označen Manual Nos., Business Central številko sprejme. Kartico zaprite in izposojo TEST-001 izbrišite (akcija Delete na seznamu).',
        'Na Rental List izberite **New** in kliknite gumb **…** ob polju No. Odpre se seznam serij, ki vsebuje serijo RENT (in z njo povezane serije, če ste jih nastavili v Relationships). Izberite RENT in potrdite: polje No. dobi naslednjo številko iz serije. Izposojo zaprite brez stranke in jo izbrišite.',
    ])
    g.lead('Pričakovan rezultat:', 'ročna številka je dovoljena, ker serija dovoljuje ročne številke, z gumbom ob polju pa izberete serijo. Če Manual Nos. odznačite, ročni vnos številke javi napako.')
    g.p('Izbrisane številke iz serije se ne vrnejo: naslednja izposoja dobi naslednjo številko. Številke izposoj v nadaljevanju vodnika so zato lahko drugačne od vaših.')

    # ================================================================== Naloga 2.5
    g.h2('Naloga 2.5:', 'Inicializacija podatkov in testiranje')
    g.zahteve([
        'Za nadaljnje delo pripravite testne podatke za izposoje in preverite pravilno delovanje sistema. Vnesite:',
        '- vsaj 1 zapis v Rental Header',
        '- vsaj 2 vrstici v Rental Line',
        'Nato preverite delovanje akcij:',
        '- Start Rental',
        '- Process Return',
        'Pri testiranju preverite:',
        '- ali se status izposoje pravilno spremeni,',
        '- ali se status koles pravilno spremeni,',
        '- ali se nastavi datum vračila,',
        '- ali sistem pravilno javi napako v neveljavnih primerih.',
    ])
    g.p('V nadaljevanju je delovni datum označen z D (npr. D+3 pomeni tri dni za delovnim datumom). Datume vnesite v obliki, ki jo uporablja vaš Business Central.')

    g.h3('2.5.1', 'Vnesite izposojo z dvema vrsticama')
    g.numbered([
        'Odprite izposojo RENT00001 iz Koraka 2.4.4 (Rental List → klik na številko).',
        'V Expected Return Date vnesite D+3.',
        'V podstrani vrstic v prvo vrstico v Bicycle No. izberite `BIKE-001` (seznam ponudi samo kolesa s statusom Available). Description se prenese iz kolesa, Rental Days je 3, Daily Rate 15, Line Amount 45.',
        'V drugo vrstico izberite `BIKE-003`: Daily Rate 25, Rental Days 3, Line Amount 75.',
    ])
    g.slika('2.5-a', 'Kartica izposoje z dvema vrsticama in Total Amount 120')
    g.lead('Pričakovan rezultat:', 'Total Amount v skupini Totals se po vsaki vrstici takoj posodobi in je na koncu 120.')

    g.h3('2.5.2', 'Začnite izposojo')
    g.numbered([
        'Na kartici izberite akcijo **Start Rental** (vrstica akcij, skupina Process).',
        'Odprite Bicycle List in preverite status koles BIKE-001 in BIKE-003.',
    ])
    g.slika('2.5-b', 'Kartica izposoje s statusom Active: polja in vrstice niso urejljivi, Start Rental ni omogočena')
    g.lead('Pričakovan rezultat:', 'izposoja ima status Active, kolesi BIKE-001 in BIKE-003 imata status Rented. Polja kartice in vrstice niso več urejljivi, akcija Start Rental ni več omogočena, Process Return pa je.')

    g.h3('2.5.3', 'Vrnite kolesa')
    g.numbered([
        'Delovni datum nastavite na D+2 (zobnik → **My Settings** → **Work Date**).',
        'Odprite izposojo in izberite akcijo **Process Return**.',
        'Delovni datum nastavite nazaj na prvotni datum D.',
    ])
    g.slika('2.5-c', 'Vrnjena izposoja: Actual Return Date, Rental Days 2 in Total Amount 80')
    g.lead('Pričakovan rezultat:', 'status je Returned, Actual Return Date je D+2, na obeh vrsticah je Rental Days 2 (Line Amount 30 in 50, Total Amount 80), kolesi imata status Available.')

    g.h3('2.5.4', 'Neveljavni primeri')
    g.numbered([
        'Ustvarite novo izposojo za isto stranko brez vrstic in izberite Start Rental. Prikaže se napaka »Rental RENT00002 has no rental lines.« (s številko vaše izposoje).',
        'Na isti izposoji izberite Process Return: akcija ni omogočena, ker izposoja ni Active.',
        'Izposojo pustite odprto za Nalogo 2.6.',
    ])
    g.lead('Pričakovan rezultat:', 'izposoje brez vrstic ni mogoče začeti, vračilo je mogoče samo za aktivno izposojo. Status izposoje se ob napaki ne spremeni.')

    # ================================================================== Naloga 2.6
    g.h2('Naloga 2.6:', 'Preklic izposoje')
    g.zahteve([
        'Izposojo, ki je ne bo mogoče izvesti, mora biti mogoče preklicati. Na strani Rental Card dodajte akcijo Cancel Rental. Logiko implementirajte v Codeunit-u Rental Management. Akcija naj bo omogočena samo, kadar je preklic dovoljen (glejte pogoje spodaj).',
        'Na tabelo Rental Header dodajte polje:',
        '- Cancellation Reason - Razlog preklica izposoje. Polje naj ne bo urejljivo, prikažite pa ga na Rental Card.',
        'Ob kliku na akcijo naj se odpre dialog, v katerega uporabnik vnese razlog preklica (dialog naj prikaže tudi številko izposoje; preklica ni mogoče razveljaviti). Sistem mora nato preveriti:',
        '- ali je razlog preklica vnesen',
        '- ali ima izposoja status Open ali Active',
        '- DODATNO: preklic dovolite tudi za vrnjeno izposojo (Returned), če zanjo še ni bilo ustvarjeno prodajno naročilo (Faza 6)',
        'Če kateri od zgornjih pogojev ni izpolnjen, naj sistem prikaže ustrezno napako. Nato je potrebno izvesti spremembe:',
        '- če ima izposoja status Active, vsem kolesom na vrsticah nastavite status → Available (kolesa pred spremembo preberite z zaklepanjem, kot pri Start Rental)',
        '- na glavo izposoje zapišite razlog preklica',
        '- status izposoje spremenite v → Cancelled',
        '**Namig:** za dialog uporabite stran tipa StandardDialog in jo odprite z RunModal. Razlog preberite samo, če uporabnik dialog potrdi (Action::OK).',
    ])
    g.p('DODATNO preklic vrnjene izposoje potrebuje polje Sales Order No., ki ga dodate v FAZI 6, zato ga izvedete tam (Naloga 6.2). V tej nalogi je preklic dovoljen za izposoje Open in Active.')

    g.h3('2.6.1', 'Dodajte polje Cancellation Reason')
    g.lead('Kaj naredite:', 'glavi izposoje dodate polje 10 Cancellation Reason, kartici pa ga dodate v skupino General.')
    g.lead('Zakaj:', 'razlog preklica se shrani na glavo, uporabnik ga vidi na kartici, a ga ne more urejati.')
    k.code(g, P_RH, E[P_RH])
    k.code(g, P_CARD, CARD_CANCEL_FIELD)
    g.p('Ker ima polje v tabeli `Editable = false`, ga na kartici ni mogoče urejati.')
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('2.6.2', 'Ustvarite dialog Rental Cancel Dialog')
    g.lead('Kaj naredite:', 'ustvarite datoteko `src/Pages/BikeRental/Dialogs/RentalCancelDialog.Page.al` z dialogom za vnos razloga.')
    g.lead('Zakaj:', 'dialog prikaže številko izposoje in polje za razlog. Brez razloga ga ni mogoče potrditi (namig iz naloge).')
    k.code(g, P_CANCEL, E[P_CANCEL])
    g.lead('Razlaga:', '')
    g.bullets([
        '`PageType = StandardDialog` – dialog z gumboma OK in Cancel. Nima izvorne tabele (SourceTable): polja so globalne spremenljivke strani (`RentalNo`, `CancellationReason`).',
        '`field("Rental No."; RentalNo)` – polje strani, ki prikazuje spremenljivko. Ker ni polja v tabeli, napis in ToolTip zapišete na strani.',
        '`ShowCaption = false` – skupina nima naslova.',
        '`trigger OnQueryClosePage(CloseAction: Action): Boolean` se izvede ob zapiranju strani. `CloseAction` pove, s katerim gumbom jo uporabnik zapira. Ob OK brez razloga se javi napaka in dialog ostane odprt; ob Cancel se zapre brez preverjanja.',
        '`DelChr(CancellationReason, \'=\', \' \')` odstrani vse presledke. Tako razlog iz samih presledkov velja za prazen.',
        'Proceduri `SetRentalNo` in `GetCancellationReason` sta javni: z njima kartica dialogu preda številko izposoje in po potrditvi prebere razlog.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('2.6.3', 'Dodajte proceduro CancelRental')
    g.lead('Kaj naredite:', 'codeunitu dodate proceduro `CancelRental` (med StartRental in ProcessReturn) in Label-a za preklic.')
    g.lead('Zakaj:', 'preklic preveri razlog in status, aktivni izposoji vrne kolesa in zapiše razlog in status Cancelled.')
    k.code(g, P_MGMT, E[P_MGMT])
    g.lead('Razlaga:', '')
    g.bullets([
        '`case RentalHeader.Status of … end;` – **stavek case** izvede vejo, ki ustreza vrednosti. Veja `else` se izvede za vse ostale vrednosti (Returned, Cancelled) in javi napako.',
        'Veja `RentalHeader.Status::Open:` vsebuje samo podpičje (prazen stavek): odprta izposoja nima izposojenih koles. Komentar pove, zakaj.',
        'Razlog se preveri že v codeunitu (in ne samo v dialogu), ker lahko CancelRental kliče tudi druga koda.',
        'V FAZI 6 dobi stavek case še vejo za vrnjeno izposojo (DODATNO).',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('2.6.4', 'Dodajte akcijo Cancel Rental')
    g.lead('Kaj naredite:', 'kartici dodate akcijo CancelRental, njen actionref in spremenljivko `CanCancel`, ki določa, kdaj je akcija omogočena.')
    g.lead('Zakaj:', 'akcija odpre dialog, ob potrditvi pokliče CancelRental in je omogočena samo, kadar je preklic dovoljen.')
    k.code(g, P_CARD, E[P_CARD])
    g.lead('Razlaga:', '')
    g.bullets([
        '`CancelDialog: Page "Rental Cancel Dialog"` – spremenljivka tipa stran. Z njo stran odprete in kličete njene procedure.',
        '`CancelDialog.RunModal()` odpre dialog in počaka, da ga uporabnik zapre. Vrne gumb, s katerim ga je zaprl. `<> Action::OK` pomeni, da uporabnik ni potrdil: akcija se konča brez preklica.',
        '`CanCancel := Rec.Status in [Rec.Status::Open, Rec.Status::Active];` – izraz je v triggerju OnAfterGetCurrRecord in ne neposredno v lastnosti Enabled, ker ga bo FAZA 6 razširila.',
    ])
    g.lead('Preverjanje:', 'prevedite projekt. V oknu Problems ni napak.')

    g.h3('2.6.5', 'Dopolnite permission set in objavite')
    g.lead('Kaj naredite:', 'v permission set dodate stran Rental Cancel Dialog in aplikacijo objavite (Ctrl+F5).')
    k.code(g, P_PERM, E[P_PERM])
    g.numbered([
        'Odprite odprto izposojo iz Koraka 2.5.4 in izberite **Cancel Rental**. Odpre se dialog s številko izposoje.',
        'Izberite OK brez razloga: prikaže se napaka »Enter a reason for the cancellation.« Dialog ostane odprt.',
        'Vnesite razlog `Stranka je odpovedala` in izberite OK.',
    ])
    g.slika('2.6-a', 'Dialog Cancel Rental s številko izposoje in razlogom preklica')
    g.lead('Pričakovan rezultat:', 'izposoja ima status Cancelled in razlog v polju Cancellation Reason. Akcije Start Rental, Process Return in Cancel Rental niso omogočene.')

    # ================================================================== Naloga 2.7
    g.h2('Naloga 2.7:', 'Preizkus faze 2')
    g.zahteve([
        'Poleg osnovnega testiranja iz Naloge 2.5 preverite še naslednje primere. Ob vsaki pričakovani napaki preverite tudi, da se status izposoje in koles ni spremenil.',
        '- Na kartici izposoje vnesite Expected Return Date pred Rental Date in obratno Rental Date po Expected Return Date – v obeh primerih mora sistem javiti napako. Napako mora sistem javiti tudi, če na novi izposoji najprej vnesete Expected Return Date pred delovnim datumom.',
        '- Lookup za kolo na vrstici ponudi samo kolesa s statusom Available. Če isto kolo dodate na isto izposojo drugič, mora sistem javiti napako. Vrstice z Rental Days 0 ali z negativno dnevno ceno ni mogoče shraniti.',
        '- Po vsaki spremembi vrstice se Line Amount in Total Amount na kartici takoj osvežita.',
        '- Start Rental na izposoji brez vrstic, brez stranke ali z vrstico, na kateri Rental Days presega Max Rental Days vrste kolesa, mora javiti napako. Enako velja za izposojo z datumom izposoje, ki je kasnejši od delovnega datuma.',
        '- Pripravite dve odprti izposoji z istim kolesom in začnite prvo. Start Rental druge izposoje mora javiti, da kolo ni na voljo.',
        '- Po uspešnem začetku je status izposoje Active, kolesa so Rented, polja in vrstice na kartici niso več urejljivi, akcija Start Rental pa ni več omogočena. Kolesa na aktivni izposoji ni mogoče izbrisati.',
        '- Pred vračilom nastavite delovni datum nekaj dni za datum izposoje. Po Process Return so Actual Return Date enak delovnemu datumu, Rental Days in Line Amount ponovno izračunani glede na dejanske dni (najmanj 1), status Returned in kolesa Available. Vračilo z delovnim datumom pred datumom izposoje mora javiti napako.',
        '- Prekličite odprto izposojo (statusi koles se ne spremenijo) in aktivno izposojo (kolesa postanejo Available). Preklic brez razloga mora javiti napako. Preklicano izposojo lahko izbrišete, aktivne ali vrnjene pa ne.',
    ])
    g.p('Aplikacija je objavljena (Korak 2.6.5). D je delovni datum na začetku preizkusa. Izposoje, ki jih ustvarite, označite s črkami (A, B …); njihove številke dodeli serija RENT.')

    g.h3('2.7.1', 'Kontrola datumov')
    g.numbered([
        'Ustvarite novo izposojo A (Rental List → New). Rental Date je D.',
        'V Expected Return Date vnesite D-1: napaka »' + ERR_RET_BEFORE + '« Vrednost se ne shrani.',
        'V Expected Return Date vnesite D+2, nato v Rental Date D+5: napaka »' + ERR_DATE_AFTER + '«',
        'V Customer No. izberite stranko (npr. 10000).',
    ])
    g.lead('Pričakovan rezultat:', 'predvideni datum vračila ne more biti pred datumom izposoje, tudi pri prvem vnosu na novi izposoji.')

    g.h3('2.7.2', 'Vrstice izposoje')
    g.numbered([
        'Na izposoji A v prvi vrstici odprite izbiro v Bicycle No.: seznam vsebuje samo kolesa s statusom Available. Izberite `BIKE-002`.',
        'V drugi vrstici izberite `BIKE-002` še enkrat (vpišite ga ročno): napaka »Bicycle BIKE-002 is already present on rental …« s številko izposoje A. Vrstici namesto tega izberite `BIKE-004`.',
        'Na prvi vrstici v Rental Days vnesite `0`: Business Central javi napako, da vrednost ne sme biti manjša od 1.',
        'Na prvi vrstici v Daily Rate vnesite `-5`: napaka »The daily rate on a rental line cannot be negative.«',
        'Na prvi vrstici v Rental Days vnesite `4`: Line Amount (60) in Total Amount se takoj osvežita.',
    ])
    g.slika('2.7-a', 'Napaka ob drugem dodajanju istega kolesa na izposojo')
    g.lead('Pričakovan rezultat:', 'izbira ponudi samo razpoložljiva kolesa, podvojenega kolesa, 0 dni in negativne cene ni mogoče shraniti, zneski se osvežijo po vsaki spremembi.')

    g.h3('2.7.3', 'Napake ob začetku izposoje')
    g.numbered([
        'Ustvarite izposojo B brez stranke in brez vrstic in izberite Start Rental: Business Central javi standardno napako, da mora imeti Customer No. vrednost. Izberite stranko (npr. 10000) in ponovno izberite Start Rental: napaka »Rental … has no rental lines.«',
        'Na izposoji A na vrstici z BIKE-004 (MTB, Max Rental Days 7) nastavite Rental Days `8` in izberite Start Rental: napaka »Bicycle BIKE-004 cannot be rented for more than 7 days.« Rental Days nastavite nazaj na `2`.',
        'Na izposoji B dodajte vrstico s kolesom `BIKE-005`, Rental Date nastavite na D+1 in izberite Start Rental: napaka »Rental … cannot be started before its rental date …«. Rental Date nastavite nazaj na D.',
    ])
    g.lead('Pričakovan rezultat:', 'izposoje brez vrstic, brez stranke, s predolgo izposojo ali z datumom v prihodnosti ni mogoče začeti; status izposoje ostane Open, status koles Available.')

    g.h3('2.7.4', 'Isto kolo na dveh izposojah')
    g.numbered([
        'Na izposoji B dodajte še vrstico z `BIKE-002` (kolo je tudi na izposoji A, obe sta odprti).',
        'Začnite izposojo A (Start Rental): status A je Active, kolesi BIKE-002 in BIKE-004 sta Rented, polja in vrstice kartice niso urejljivi, Start Rental ni omogočena.',
        'Na izposoji B izberite Start Rental: napaka »Bicycle BIKE-002 is not available for rental. Current status: Rented.«',
        'Na Bicycle List poskusite izbrisati kolo BIKE-002: napaka »The bicycle BIKE-002 cannot be deleted because it is currently on rental … with status Active.« (izpiše se prva izposoja z Open ali Active, na kateri je kolo).',
    ])
    g.lead('Pričakovan rezultat:', 'izposojenega kolesa ni mogoče izposoditi na drugi izposoji niti ga izbrisati. Izposoja B ostane Open, BIKE-005 ostane Available.')

    g.h3('2.7.5', 'Vračilo')
    g.numbered([
        'Delovni datum nastavite na D-1 in na izposoji A izberite Process Return: napaka »Actual Return Date cannot be before Rental Date.« Status ostane Active.',
        'Delovni datum nastavite na D+3 in izberite Process Return.',
        'Delovni datum nastavite nazaj na D.',
    ])
    g.lead('Pričakovan rezultat:', 'Actual Return Date je D+3, Rental Days na obeh vrsticah je 3 (Line Amount 45 in 75), status je Returned, kolesi BIKE-002 in BIKE-004 sta Available.')

    g.h3('2.7.6', 'Preklic in brisanje')
    g.numbered([
        'Odprto izposojo B prekličite (Cancel Rental, razlog `Preizkus`): status je Cancelled, kolesi BIKE-002 in BIKE-005 ostaneta Available.',
        'Ustvarite izposojo C s stranko in kolesom `BIKE-001` ter jo začnite (BIKE-001 je Rented). Izberite Cancel Rental in v dialogu OK brez razloga: napaka »Enter a reason for the cancellation.« Vnesite razlog in potrdite: status je Cancelled, BIKE-001 je Available.',
        'Na Rental List izbrišite izposojo B: izbriše se skupaj z vrsticami.',
        'Poskusite izbrisati vrnjeno izposojo A: napaka »Rental … in status Returned cannot be deleted.«',
    ])
    g.lead('Pričakovan rezultat:', 'preklic odprte izposoje ne spremeni koles, preklic aktivne izposoje kolesa sprosti, preklic brez razloga ni mogoč. Preklicano izposojo lahko izbrišete, vrnjene ali aktivne pa ne.')

    g.h3plain('Povzetek faze 2')
    g.p('Ob koncu FAZE 2 se mora vsebina projekta ujemati z mapo `koda_po_fazah/faza2`. Novi objekti FAZE 2:', keep_next=True)
    g.tree('''src/
├─ Codeunits/RentalManagement.Codeunit.al
├─ Enums/BikeRental/RentalStatus.Enum.al
├─ Pages/BikeRental/
│  ├─ Dialogs/RentalCancelDialog.Page.al
│  ├─ RentalCard.Page.al
│  ├─ RentalLineSubpage.Page.al
│  ├─ RentalList.Page.al
│  └─ RentalSetup.Page.al
└─ Tables/BikeRental/
   ├─ RentalHeader.Table.al
   ├─ RentalLine.Table.al
   └─ RentalSetup.Table.al''')
    g.p('Spremenila sta se še `Bicycle.Table.al` (OnDelete) in permission set. V naslednjih fazah boste objekte FAZE 2 dopolnili:', keep_next=True)
    g.bullets([
        'FAZA 3: seznam Rental List dobi akcijo za poročilo Rental Report.',
        'FAZA 4: Rental Line določa ceno iz cenika in prodajnih cenikov (polje Line Discount %), Rental Header ob spremembi datuma in stranke ponovno izračuna cene, kartica in podstran dobita osvežitev in polje popusta.',
        'FAZA 5: Rental Header preverja največje število aktivnih izposoj stranke, StartRental pokliče to kontrolo.',
        'FAZA 6: Rental Setup dobi privzeti artikel, Rental Header polje Sales Order No., Rental Line polje Line Type; Rental Management dobi ustvarjanje prodajnega naročila in korekcije; kartica dobi skupino Invoicing in akciji Create Sales Order in Add Adjustment; preklic vrnjene izposoje (DODATNO).',
        'Vsaka faza: permission set dobi nove objekte.',
    ])
    k.konec()
