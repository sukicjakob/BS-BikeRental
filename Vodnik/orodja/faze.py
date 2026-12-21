# -*- coding: utf-8 -*-
"""Stanja vseh datotek ob koncu vsake faze (1–7).

Stanje FAZE 7 je referenčna koda src/ (normalizirana: brez praznih vrstic na začetku in koncu, LF).
Stanje FAZE N-1 nastane iz stanja FAZE N tako, da odstranimo (ali poenostavimo) vse, kar doda FAZA N.
Vsak odstranjeni del se mora v datoteki pojaviti natanko enkrat. Stanje FAZE 1 mora biti enako
koda_po_fazah/faza1 (preveri ga  python -X utf8 faze.py).

Uporaba v modulih faz:  from faze import STANJE;  STANJE[n][pot] -> besedilo.
Binarni datoteki postavitve poročila (src/Layouts) nista v STANJE, ampak v BINARNE (pot -> izvorna datoteka).
"""
import os, re, json

ORODJA = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(ORODJA, '..', '..'))
KODA = os.path.join(REPO, 'Vodnik', 'koda_po_fazah')

LAYOUTS = ['src/Layouts/RentalReport.docx', 'src/Layouts/RentalReport.rdl']


def norm(t):
    t = t.replace('\r\n', '\n')
    return t.strip('\n').rstrip() if t.strip() else ''


def beri_src():
    out = {}
    for r, ds, fs in os.walk(os.path.join(REPO, 'src')):
        for f in fs:
            if f.endswith('.al'):
                p = os.path.relpath(os.path.join(r, f), REPO).replace('\\', '/')
                out[p] = norm(open(os.path.join(r, f), encoding='utf-8-sig').read())
    for p in ('app.json', '.gitignore'):
        out[p] = None  # ostaneta iz FAZE 1
    return out


# ------------------------------------------------------------------ pomočniki
def rm(t, s, new=''):
    n = t.count(s)
    assert n == 1, f'{n}x: {s[:90]!r}'
    return t.replace(s, new, 1)


def rm_block(t, marker):
    """Odstrani blok, ki se začne z enolično vrstico z `marker` in konča z vrstico na istem zamiku,
    ki je '}' ali 'end;'. Odstrani tudi prazno vrstico pred blokom (sicer za njim)."""
    L = t.split('\n')
    idx = [i for i, l in enumerate(L) if marker in l]
    assert len(idx) == 1, f'{len(idx)}x marker {marker!r}'
    i = idx[0]
    ind = L[i][:len(L[i]) - len(L[i].lstrip())]
    j = i + 1
    while L[j] not in (ind + '}', ind + 'end;'):
        j += 1
    if i > 0 and L[i - 1].strip() == '':
        del L[i - 1:j + 1]
    else:
        if j + 1 < len(L) and L[j + 1].strip() == '':
            j += 1
        del L[i:j + 1]
    return '\n'.join(L)


def rm_lines(t, *lines):
    """Odstrani posamezne vrstice (primerja se besedilo brez zamika); vsaka mora biti enolična."""
    L = t.split('\n')
    for s in lines:
        idx = [i for i, l in enumerate(L) if l.strip() == s.strip()]
        assert len(idx) == 1, f'{len(idx)}x vrstica {s!r}'
        del L[idx[0]]
    return '\n'.join(L)


def rm_actions(t):
    """Odstrani razdelek actions na koncu strani (od prazne vrstice pred 'actions' do zaključka)."""
    return rm(t, t[t.index('\n\n    actions\n'):t.rindex('\n}')])


def permset(t, *names):
    """Odstrani vnose iz permission seta; zadnji vnos ima podpičje."""
    for n in names:
        L = t.split('\n')
        idx = [i for i, l in enumerate(L) if l.strip().rstrip(',;') == n]
        assert len(idx) == 1, n
        i = idx[0]
        if L[i].rstrip().endswith(';'):
            L[i - 1] = L[i - 1].rstrip().rstrip(',') + ';'
        del L[i]
        t = '\n'.join(L)
    return t


# ------------------------------------------------------------------ prehodi nazaj po fazah
P_RH = 'src/Tables/BikeRental/RentalHeader.Table.al'
P_RL = 'src/Tables/BikeRental/RentalLine.Table.al'
P_RT = 'src/Tables/BikeRental/RentalType.Table.al'
P_RS = 'src/Tables/BikeRental/RentalSetup.Table.al'
P_RSP = 'src/Pages/BikeRental/RentalSetup.Page.al'
P_MG = 'src/Codeunits/RentalManagement.Codeunit.al'
P_CARD = 'src/Pages/BikeRental/RentalCard.Page.al'
P_SUB = 'src/Pages/BikeRental/RentalLineSubpage.Page.al'
P_LIST = 'src/Pages/BikeRental/RentalList.Page.al'
P_RTC = 'src/Pages/BikeRental/RentalType/RentalTypeCard.Page.al'
P_BL = 'src/Pages/Bicycle/BicycleList.Page.al'
P_B = 'src/Tables/BikeRental/Bicycle.Table.al'
P_Q = 'src/Queries/RentalAnalysis.Query.al'
P_PS = 'src/PermissionSets/BSBikeRental.PermissionSet.al'


def nazaj7(s):
    s = dict(s)
    for p in ('src/APIs/BicycleAPI.Page.al', 'src/APIs/RentalAPI.Page.al', 'src/XMLports/BicycleImport.XmlPort.al'):
        del s[p]
    s[P_BL] = rm_actions(s[P_BL])
    s[P_PS] = permset(s[P_PS], 'xmlport "Bicycle Import" = X', 'page "Bicycle API" = X', 'page "Rental API" = X')
    return s


def nazaj6(s):
    s = dict(s)
    for p in ('src/Codeunits/RentalEventSubscribers.Codeunit.al', 'src/Enums/BikeRental/RentalLineType.Enum.al',
              'src/Pages/BikeRental/Dialogs/RentalAdjustmentDialog.Page.al',
              'src/Pages/BikeRental/RentalAdjustment/RentalBicycleLookup.Page.al'):
        del s[p]
    # Rental Setup: privzeti artikel (6.2)
    s[P_RS] = rm_block(s[P_RS], 'field(3; "Default Rental Item No."')
    s[P_RSP] = rm_block(s[P_RSP], 'group(Items)')
    # Rental Header: Sales Order No. (6.2), filter Line Type (6.4)
    h = s[P_RH]
    h = rm_block(h, 'field(8; "Sales Order No."')
    h = rm_block(h, 'key(SalesOrder;')
    h = rm_lines(h, '        RentalLine.SetRange("Line Type", RentalLine."Line Type"::Rental);')
    s[P_RH] = h
    # Rental Line: Line Type (6.4)
    l = s[P_RL]
    l = rm_block(l, 'field(8; "Line Type"')
    l = rm_block(l, 'key(RentalLineType;')
    l = rm_lines(l, 'ExistingRentalLine.SetRange("Line Type", "Line Type"::Rental);',
                 '// Negativna cena je dovoljena samo na vrsticah korekcij (Adjustment)')
    l = rm(l, 'if ("Line Type" = "Line Type"::Rental) and ("Daily Rate" < 0) then', 'if "Daily Rate" < 0 then')
    l = rm(l, '''    begin
        if "Line Type" <> "Line Type"::Rental then
            exit;

        if not Bicycle.Get("Bicycle No.") then
            exit;

        SetDailyRate(Bicycle, RentalHeader);''', '''    begin
        if not Bicycle.Get("Bicycle No.") then
            exit;

        SetDailyRate(Bicycle, RentalHeader);''')
    l = rm(l, '''    begin
        if "Line Type" <> "Line Type"::Rental then
            exit;

        if not Bicycle.Get("Bicycle No.") then
            exit;

        if not RentalType.Get''', '''    begin
        if not Bicycle.Get("Bicycle No.") then
            exit;

        if not RentalType.Get''')
    s[P_RL] = l
    # Rental Management: prodajno naročilo (6.2), korekcija in Line Type (6.4), preklic vrnjene (6.2 DODATNO)
    m = s[P_MG]
    for pr in ('procedure CreateSalesOrder(', 'procedure AddRentalAdjustment(', 'procedure InsertSalesLine(',
               'procedure GetSalesItemNo('):
        m = rm_block(m, pr)
    m = '\n'.join(l for l in m.split('\n') if l.strip() != 'RentalLine.SetRange("Line Type", RentalLine."Line Type"::Rental);')  # 3x
    m = rm(m, '''            RentalHeader.Status::Returned:
                if RentalHeader."Sales Order No." <> '' then
                    Error(CancelSalesOrderExistsErr, RentalHeader."No.", RentalHeader."Sales Order No.");
''')
    for lb in ('RentalNotReturnedErr', 'BicycleNotOnRentalErr', 'CancelSalesOrderExistsErr', 'AdjustmentDaysErr',
               'AdjustmentReasonMissingErr', 'SalesOrderNotFoundErr', 'DailyRateZeroErr', 'TooManyAdjustmentDaysErr'):
        m = rm_label(m, lb)
    s[P_MG] = m
    # Rental Card
    c = s[P_CARD]
    c = rm_block(c, 'group(Invoicing)')
    c = rm_block(c, 'action(CreateSalesOrder)')
    c = rm_block(c, 'action(AddAdjustment)')
    c = rm(c, '''                actionref(CreateSalesOrder_Promoted; CreateSalesOrder)
                {
                }
                actionref(AddAdjustment_Promoted; AddAdjustment)
                {
                }
''')
    c = rm(c, "CanCancel := (Rec.Status in [Rec.Status::Open, Rec.Status::Active]) or ((Rec.Status = Rec.Status::Returned) and (Rec.\"Sales Order No.\" = ''));",
           'CanCancel := Rec.Status in [Rec.Status::Open, Rec.Status::Active];')
    s[P_CARD] = c
    s[P_SUB] = rm_block(s[P_SUB], 'field("Line Type"')
    s[P_Q] = rm_lines(s[P_Q], 'DataItemTableFilter = "Line Type" = const(Rental);')
    s[P_PS] = permset(s[P_PS], 'codeunit "Rental Event Subscribers" = X', 'page "Rental Adjustment Dialog" = X',
                      'page "Rental Bicycle Lookup" = X')
    return s


def rm_label(t, name):
    L = t.split('\n')
    idx = [i for i, l in enumerate(L) if l.strip().startswith(name + ': Label')]
    assert len(idx) == 1, name
    del L[idx[0]]
    return '\n'.join(L)


def nazaj5(s):
    s = dict(s)
    del s['src/TableExtensions/CustomerRentalExt.TableExt.al']
    del s['src/PageExtensions/CustomerCardRentalExt.PageExt.al']
    h = s[P_RH]
    h = rm(h, '''                CheckActiveRentalLimit();

                if "Customer No."''', '''                if "Customer No."''')
    h = rm_block(h, 'key(CustomerStatus;')
    for lb in ('CustomerNotFoundErr', 'MaxActiveRentalsErr', 'RentalsNotAllowedErr'):
        h = rm_label(h, lb)
    h = rm_block(h, 'procedure CheckActiveRentalLimit()')
    s[P_RH] = h
    m = s[P_MG]
    m = rm(m, '''        RentalHeader.CheckActiveRentalLimit();

''')
    s[P_MG] = m
    return s


def nazaj4(s):
    s = dict(s)
    for p in ('src/Tables/BikeRental/RentalPriceList.Table.al', 'src/Pages/BikeRental/RentalPrice/RentalPriceCard.Page.al',
              'src/Pages/BikeRental/RentalPrice/RentalPriceList.Page.al',
              'src/Codeunits/RentalPriceCalculation.Codeunit.al'):
        del s[p]
    # Rental Type: artikel (4.4) in kontrola cenika ob brisanju (4.1)
    t = s[P_RT]
    t = rm_block(t, 'field(7; "Rental Item No."')
    t = rm(t, '''
        RentalPriceList: Record "Rental Price List";''')
    t = rm(t, '''

        RentalPriceList.SetRange("Rental Type Code", Code);
        if RentalPriceList.FindFirst() then
            Error(RentalTypeUsedOnPriceListErr, Code, RentalPriceList.Code);''')
    t = rm_label(t, 'RentalTypeUsedOnPriceListErr')
    s[P_RT] = t
    s[P_RTC] = rm_block(s[P_RTC], 'field("Rental Item No."')
    # Rental Line: cene iz cenika (4.3) in prodajnih cenikov (4.4)
    l = s[P_RL]
    l = rm_block(l, 'field(9; "Line Discount %"')
    l = rm_lines(l, 'UpdateDailyRateForRentalDays();')
    l = rm_label(l, 'NoSalesPriceErr')
    l = rm_label(l, 'NoDailyRateErr')
    l = rm(l, '''    local procedure CalculateLineAmount()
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
    a = l.index('    local procedure SetDailyRate(Bicycle: Record Bicycle)\n')
    b = l.index('    local procedure SuggestRentalDays()')
    l = l[:a] + '''    local procedure SetDailyRate(Bicycle: Record Bicycle)
    var
        RentalType: Record "Rental Type";
    begin
        if not RentalType.Get(Bicycle."Rental Type Code") then
            Error(RentalTypeNotFoundErr, Bicycle."Rental Type Code");

        Validate("Daily Rate", RentalType."Daily Rate");
    end;

''' + l[b:]
    s[P_RL] = l
    # Rental Header: ponoven izračun cen (4.3 datum, 4.4 stranka)
    h = s[P_RH]
    h = rm(h, '''

            trigger OnValidate()
            begin
                if "Customer No." <> xRec."Customer No." then
                    RecalculateRentalLinePrices();
            end;''')
    h = rm(h, '''

                if "Rental Date" <> xRec."Rental Date" then
                    RecalculateRentalLinePrices();''')
    h = rm_block(h, 'procedure RecalculateRentalLinePrices()')
    s[P_RH] = h
    c = s[P_CARD]
    for f in ('"Customer No."', '"Rental Date"'):
        c = rm(c, f'''                field({f}; Rec.{f})
                {{
                    ApplicationArea = All;

                    trigger OnValidate()
                    begin
                        CurrPage.Update();
                    end;
                }}''', f'''                field({f}; Rec.{f})
                {{
                    ApplicationArea = All;
                }}''')
    s[P_CARD] = c
    s[P_SUB] = rm_block(s[P_SUB], 'field("Line Discount %"')
    s[P_PS] = permset(s[P_PS], 'tabledata "Rental Price List" = RIMD', 'table "Rental Price List" = X',
                      'codeunit "Rental Price Calculation" = X', 'page "Rental Price Card" = X',
                      'page "Rental Price List" = X')
    return s


def nazaj3(s):
    s = dict(s)
    del s[P_Q]
    del s['src/Reports/RentalReport.Report.al']
    s[P_LIST] = rm_actions(s[P_LIST])
    s[P_PS] = permset(s[P_PS], 'report "Rental Report" = X', 'query "Rental Analysis" = X')
    return s


def nazaj2(s):
    s = dict(s)
    for p in ('src/Enums/BikeRental/RentalStatus.Enum.al', P_RH, P_RL, P_RS, P_RSP, P_CARD, P_SUB, P_LIST,
              'src/Pages/BikeRental/Dialogs/RentalCancelDialog.Page.al', P_MG):
        del s[p]
    b = s[P_B]
    b = rm_block(b, 'trigger OnDelete()')
    b = rm_label(b, 'BicycleIsOnRentalErr')
    s[P_B] = b
    s[P_PS] = permset(s[P_PS], 'tabledata "Rental Header" = RIMD', 'tabledata "Rental Line" = RIMD',
                      'tabledata "Rental Setup" = RIMD', 'table "Rental Header" = X', 'table "Rental Line" = X',
                      'table "Rental Setup" = X', 'codeunit "Rental Management" = X',
                      'page "Rental Cancel Dialog" = X', 'page "Rental Card" = X', 'page "Rental Line Subpage" = X',
                      'page "Rental List" = X', 'page "Rental Setup" = X')
    return s


def _faza1():
    out = {}
    root = os.path.join(KODA, 'faza1')
    for r, ds, fs in os.walk(root):
        for f in fs:
            p = os.path.relpath(os.path.join(r, f), root).replace('\\', '/')
            out[p] = open(os.path.join(r, f), encoding='utf8', newline='').read().replace('\r\n', '\n')
    return out


def izracunaj():
    st = {7: beri_src()}
    for n, f in ((6, nazaj7), (5, nazaj6), (4, nazaj5), (3, nazaj4), (2, nazaj3), (1, nazaj2)):
        st[n] = f(st[n + 1])
    f1 = _faza1()
    for n in st:
        for p in ('app.json', '.gitignore'):
            st[n][p] = f1[p]
    return st


STANJE = izracunaj()
BINARNE = {p: os.path.join(REPO, p.replace('/', os.sep)) for p in LAYOUTS}  # od FAZE 3 naprej


def razlike_faza1():
    f1 = _faza1()
    s1 = STANJE[1]
    bad = sorted(set(f1) ^ set(s1)) + [p for p in sorted(set(f1) & set(s1)) if f1[p] != s1[p]]
    return bad


def zapisi_fazo(n, root):
    """Zapiše stanje ob koncu FAZE n v mapo (CRLF, brez zaključnega preloma kot faza1)."""
    for p, t in STANJE[n].items():
        fp = os.path.join(root, p.replace('/', os.sep))
        os.makedirs(os.path.dirname(fp) or root, exist_ok=True)
        with open(fp, 'w', encoding='utf8', newline='\r\n') as f:
            f.write(t)
    if n >= 3:
        import shutil
        for p, src in BINARNE.items():
            fp = os.path.join(root, p.replace('/', os.sep))
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            shutil.copyfile(src, fp)


if __name__ == '__main__':
    print('razlike FAZA 1 (izračun nazaj iz src) proti koda_po_fazah/faza1:', razlike_faza1() or 'jih ni')
    for n in range(1, 8):
        print(n, len(STANJE[n]), 'datotek')


class Koda:
    """Sledi stanju datotek med koraki ene faze.
    k = Koda(n)  začne iz STANJE[n-1];  k.code(g, pot, nova_vsebina) izpiše blok (nova datoteka ali dopolnitev
    s sidrom glede na trenutno stanje) in posodobi stanje;  k.konec() preveri, da je stanje enako STANJE[n]."""

    def __init__(self, n):
        self.n = n
        self.cur = dict(STANJE[n - 1])

    def __getitem__(self, path):
        return self.cur[path]

    def code(self, g, path, new, mode=None):
        prev = self.cur.get(path)
        assert prev != new, f'{path}: ni spremembe'
        g.code(path, new, prev=prev, mode=mode)
        self.cur[path] = new

    def konec(self):
        end = STANJE[self.n]
        bad = sorted(set(end) ^ set(self.cur)) + [p for p in sorted(set(end) & set(self.cur)) if end[p] != self.cur[p]]
        assert not bad, f'FAZA {self.n}: stanje ob koncu ni enako STANJE[{self.n}]: {bad}'
