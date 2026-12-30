# -*- coding: utf-8 -*-
"""Krog 4 (#31): preoblikovanje stanj datotek Rental Type in Rental Type Card na novo delovanje varščine."""
import pickle, sys
T = 'src/Tables/BikeRental/RentalType.Table.al'
C = 'src/Pages/BikeRental/RentalType/RentalTypeCard.Page.al'

def rep(s, a, b, must=False):
    if must: assert a in s, a[:60]
    return s.replace(a, b)

def tab(s):
    s = rep(s, "ToolTip = 'Specifies whether a deposit is required for this rental type.';",
            "ToolTip = 'Specifies whether a deposit is required for this rental type. Select it before you enter the Deposit Amount.';", True)
    s = rep(s, "ToolTip = 'Specifies the deposit amount. Enter the amount before you select Requires Deposit.';",
            "ToolTip = 'Specifies the deposit amount. You can enter it only when Requires Deposit is selected.';", True)
    s = rep(s, '''                if "Requires Deposit" then
                    Validate("Deposit Amount")
                else
                    "Deposit Amount" := 0;''', '''                if not "Requires Deposit" then
                    "Deposit Amount" := 0;''')
    s = rep(s, " Enter the Deposit Amount before you select Requires Deposit.';", "';")
    return s

def card(s):
    a = '''                field(DepositAmount; Rec."Deposit Amount")
                {
                    ApplicationArea = All;
                }

                field(RequiresDeposit; Rec."Requires Deposit")
                {
                    ApplicationArea = All;
                }'''
    b = '''                field(RequiresDeposit; Rec."Requires Deposit")
                {
                    ApplicationArea = All;
                }

                field(DepositAmount; Rec."Deposit Amount")
                {
                    ApplicationArea = All;
                    Editable = Rec."Requires Deposit";
                }'''
    s = rep(s, a, b, True)
    tail = '''    }
}'''
    assert s.rstrip().endswith(tail)
    s = s.rstrip()[:-len(tail)] + '''    }

    trigger OnQueryClosePage(CloseAction: Action): Boolean
    begin
        if Rec."Requires Deposit" and (Rec."Deposit Amount" = 0) then
            Error(DepositAmountMissingErr, Rec.Code);
        exit(true);
    end;

    var
        DepositAmountMissingErr: Label 'Rental type %1 requires a deposit. Enter a Deposit Amount greater than 0, or clear Requires Deposit.', Comment = '%1 = Rental Type Code';
}'''
    return s

def transform(path, s):
    if s is None or s == '<binary>': return s
    if path == T: return tab(s)
    if path == C: return card(s)
    return s

if __name__ == '__main__':
    blocks, st, files = pickle.load(open(sys.argv[1], 'rb'))
    for b in blocks:
        b['prev'] = transform(b['path'], b['prev']); b['new'] = transform(b['path'], b['new'])
    files = {p: transform(p, c) for p, c in files.items()}
    pickle.dump((blocks, st, files), open(sys.argv[2], 'wb'))
    import os
    R = r'C:\Users\jakob.sukic\OneDrive - Business Solutions d.o.o\Desktop\bikrental\BS-BikeRental'
    for p, c in files.items():
        if c == '<binary>' or not p.startswith('src'): continue
        s = open(os.path.join(R, p), encoding='utf-8-sig').read().replace('\r\n', '\n')
        if s.strip() != c.strip(): print('RAZLIKA S src', p)
    print('ok')
