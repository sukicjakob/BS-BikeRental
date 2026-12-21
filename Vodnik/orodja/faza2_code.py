# -*- coding: utf-8 -*-
# Stanja datotek za FAZO 2 vodnika. Za vsak objekt je zapisana oblika ob koncu FAZE 2 (KONČNA),
# vmesna stanja po korakih pa nastanejo tako, da iz končne oblike odstranimo dele, ki jih dodajo
# kasnejši koraki (funkcija brez). Vsak odstranjeni del se mora v besedilu pojaviti natanko enkrat.
from faza1_code import B_3, PERMSET as PERMSET_1


def brez(text, *deli):
    for d in deli:
        assert text.count(d) == 1, (text.count(d), d[:80])
        text = text.replace(d, '', 1)
    return text


def zamenjaj(text, old, new):
    assert text.count(old) == 1, (text.count(old), old[:80])
    return text.replace(old, new, 1)


# poti
P_SETUP_T = 'src/Tables/BikeRental/RentalSetup.Table.al'
P_SETUP_P = 'src/Pages/BikeRental/RentalSetup.Page.al'
P_RSTATUS = 'src/Enums/BikeRental/RentalStatus.Enum.al'
P_RH = 'src/Tables/BikeRental/RentalHeader.Table.al'
P_RL = 'src/Tables/BikeRental/RentalLine.Table.al'
P_B = 'src/Tables/BikeRental/Bicycle.Table.al'
P_SUB = 'src/Pages/BikeRental/RentalLineSubpage.Page.al'
P_CARD = 'src/Pages/BikeRental/RentalCard.Page.al'
P_LIST = 'src/Pages/BikeRental/RentalList.Page.al'
P_CANCEL = 'src/Pages/BikeRental/Dialogs/RentalCancelDialog.Page.al'
P_MGMT = 'src/Codeunits/RentalManagement.Codeunit.al'
P_PERM = 'src/PermissionSets/BSBikeRental.PermissionSet.al'

# ---------------------------------------------------------------- Rental Setup
SETUP_T = '''table 50105 "Rental Setup"
{
    Caption = 'Rental Setup';
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Primary Key"; Code[10])
        {
            Caption = 'Primary Key';
        }

        field(2; "Rental Nos."; Code[20])
        {
            Caption = 'Rental Nos.';
            ToolTip = 'Specifies the number series used for rentals.';
            TableRelation = "No. Series";
        }
    }

    keys
    {
        key(PK; "Primary Key")
        {
            Clustered = true;
        }
    }

    var
        RentalSetupMissingErr: Label 'The rental setup has not been created yet. Open the Rental Setup page and fill in the setup fields.';

    procedure GetSetup()
    begin
        if not Get() then
            Error(RentalSetupMissingErr);
    end;
}'''

SETUP_P = '''page 50112 "Rental Setup"
{
    Caption = 'Rental Setup';
    PageType = Card;
    SourceTable = "Rental Setup";
    UsageCategory = Administration;
    ApplicationArea = All;
    InsertAllowed = false;
    DeleteAllowed = false;

    layout
    {
        area(Content)
        {
            group(Numbering)
            {
                Caption = 'Numbering';

                field("Rental Nos."; Rec."Rental Nos.")
                {
                    ApplicationArea = All;
                }
            }
        }
    }

    trigger OnOpenPage()
    begin
        Rec.Reset();
        if not Rec.Get() then begin
            Rec.Init();
            Rec.Insert();
        end;
    end;
}'''

# ---------------------------------------------------------------- Rental Status
RSTATUS = '''enum 50101 "Rental Status"
{
    Caption = 'Rental Status';

    value(0; "Open")
    {
        Caption = 'Open';
    }

    value(1; "Active")
    {
        Caption = 'Active';
    }

    value(2; "Returned")
    {
        Caption = 'Returned';
    }

    value(3; "Cancelled")
    {
        Caption = 'Cancelled';
    }
}'''

# ---------------------------------------------------------------- Rental Header (oblika ob koncu FAZE 2)
RH_KONCNA = '''table 50102 "Rental Header"
{
    Caption = 'Rental Header';
    DataClassification = CustomerContent;
    LookupPageId = "Rental List";
    DrillDownPageId = "Rental List";

    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';
            ToolTip = 'Specifies the number of the rental.';

            trigger OnValidate()
            var
                RentalSetup: Record "Rental Setup";
                NoSeries: Codeunit "No. Series";
            begin
                if "No." <> xRec."No." then begin
                    RentalSetup.GetSetup();
                    NoSeries.TestManual(RentalSetup."Rental Nos.");
                    "No. Series" := '';
                end;
            end;
        }

        field(2; "Customer No."; Code[20])
        {
            Caption = 'Customer No.';
            ToolTip = 'Specifies the customer who rents the bicycles.';
            NotBlank = true;
            TableRelation = Customer."No.";
        }

        field(3; "Rental Date"; Date)
        {
            Caption = 'Rental Date';
            ToolTip = 'Specifies the date when the rental starts.';

            trigger OnValidate()
            begin
                if ("Expected Return Date" <> 0D) and ("Rental Date" > "Expected Return Date") then
                    Error(RentalDateAfterReturnErr);
            end;
        }

        field(4; "Expected Return Date"; Date)
        {
            Caption = 'Expected Return Date';
            ToolTip = 'Specifies the date when the bicycles are expected to be returned.';

            trigger OnValidate()
            begin
                if ("Rental Date" <> 0D) and ("Expected Return Date" <> 0D) and ("Expected Return Date" < "Rental Date") then
                    Error(ReturnBeforeRentalDateErr);
            end;
        }

        field(5; "Actual Return Date"; Date)
        {
            Caption = 'Actual Return Date';
            ToolTip = 'Specifies the date when the bicycles were returned. It is set by the Process Return action.';
        }

        field(6; Status; Enum "Rental Status")
        {
            Caption = 'Status';
            ToolTip = 'Specifies the status of the rental.';
            InitValue = Open;
        }

        field(7; "Total Amount"; Decimal)
        {
            Caption = 'Total Amount';
            ToolTip = 'Specifies the total amount of all rental lines, including adjustments.';
            FieldClass = FlowField;
            CalcFormula = Sum("Rental Line"."Line Amount" where("Rental No." = field("No.")));
            Editable = false;
        }

        field(9; "No. Series"; Code[20])
        {
            Caption = 'No. Series';
            Editable = false;
            TableRelation = "No. Series";
        }

        field(10; "Cancellation Reason"; Text[100])
        {
            Caption = 'Cancellation Reason';
            ToolTip = 'Specifies why the rental was cancelled.';
            Editable = false;
        }
    }

    keys
    {
        key(PK; "No.")
        {
            Clustered = true;
        }
    }

    var
        RentalDateAfterReturnErr: Label 'Rental Date cannot be after the Expected Return Date.';
        ReturnBeforeRentalDateErr: Label 'Expected Return Date cannot be before the Rental Date.';
        RentalDeleteNotAllowedErr: Label 'Rental %1 in status %2 cannot be deleted.', Comment = '%1 = Rental No., %2 = Rental Status Code';

    trigger OnInsert()
    var
        RentalSetup: Record "Rental Setup";
        NoSeries: Codeunit "No. Series";
    begin
        if "No." = '' then begin
            RentalSetup.GetSetup();
            RentalSetup.TestField("Rental Nos.");
            "No. Series" := RentalSetup."Rental Nos.";
            "No." := NoSeries.GetNextNo("No. Series");
        end;

        if "Rental Date" = 0D then
            "Rental Date" := WorkDate();

        if ("Expected Return Date" <> 0D) and ("Expected Return Date" < "Rental Date") then
            Error(ReturnBeforeRentalDateErr);
    end;

    trigger OnDelete()
    var
        RentalLine: Record "Rental Line";
    begin
        if not (Status in [Status::Open, Status::Cancelled]) then
            Error(RentalDeleteNotAllowedErr, "No.", Status);

        RentalLine.SetRange("Rental No.", "No.");
        RentalLine.DeleteAll(false);
    end;

    procedure AssistEdit(OldRentalHeader: Record "Rental Header"): Boolean
    var
        RentalSetup: Record "Rental Setup";
        NoSeries: Codeunit "No. Series";
    begin
        RentalSetup.GetSetup();
        RentalSetup.TestField("Rental Nos.");
        if NoSeries.LookupRelatedNoSeries(RentalSetup."Rental Nos.", OldRentalHeader."No. Series", "No. Series") then begin
            "No." := NoSeries.GetNextNo("No. Series");
            exit(true);
        end;
    end;
}'''

# deli glave, ki jih dodajo posamezni koraki
_RH_LOOKUP = '''
    LookupPageId = "Rental List";
    DrillDownPageId = "Rental List";'''
_RH_NO_VALIDATE = '''

            trigger OnValidate()
            var
                RentalSetup: Record "Rental Setup";
                NoSeries: Codeunit "No. Series";
            begin
                if "No." <> xRec."No." then begin
                    RentalSetup.GetSetup();
                    NoSeries.TestManual(RentalSetup."Rental Nos.");
                    "No. Series" := '';
                end;
            end;'''
_RH_DATE_VALIDATE = '''

            trigger OnValidate()
            begin
                if ("Expected Return Date" <> 0D) and ("Rental Date" > "Expected Return Date") then
                    Error(RentalDateAfterReturnErr);
            end;'''
_RH_RETURN_VALIDATE = '''

            trigger OnValidate()
            begin
                if ("Rental Date" <> 0D) and ("Expected Return Date" <> 0D) and ("Expected Return Date" < "Rental Date") then
                    Error(ReturnBeforeRentalDateErr);
            end;'''
_RH_TOTAL = '''
        field(7; "Total Amount"; Decimal)
        {
            Caption = 'Total Amount';
            ToolTip = 'Specifies the total amount of all rental lines, including adjustments.';
            FieldClass = FlowField;
            CalcFormula = Sum("Rental Line"."Line Amount" where("Rental No." = field("No.")));
            Editable = false;
        }
'''
_RH_CANCEL_FIELD = '''

        field(10; "Cancellation Reason"; Text[100])
        {
            Caption = 'Cancellation Reason';
            ToolTip = 'Specifies why the rental was cancelled.';
            Editable = false;
        }'''
_RH_VAR_DATES = '''
    var
        RentalDateAfterReturnErr: Label 'Rental Date cannot be after the Expected Return Date.';
        ReturnBeforeRentalDateErr: Label 'Expected Return Date cannot be before the Rental Date.';
'''
_RH_VAR_DELETE = '''        RentalDeleteNotAllowedErr: Label 'Rental %1 in status %2 cannot be deleted.', Comment = '%1 = Rental No., %2 = Rental Status Code';
'''
_RH_ONINSERT = '''
    trigger OnInsert()
    var
        RentalSetup: Record "Rental Setup";
        NoSeries: Codeunit "No. Series";
    begin
        if "No." = '' then begin
            RentalSetup.GetSetup();
            RentalSetup.TestField("Rental Nos.");
            "No. Series" := RentalSetup."Rental Nos.";
            "No." := NoSeries.GetNextNo("No. Series");
        end;

        if "Rental Date" = 0D then
            "Rental Date" := WorkDate();

        if ("Expected Return Date" <> 0D) and ("Expected Return Date" < "Rental Date") then
            Error(ReturnBeforeRentalDateErr);
    end;
'''
_RH_ONDELETE = '''
    trigger OnDelete()
    var
        RentalLine: Record "Rental Line";
    begin
        if not (Status in [Status::Open, Status::Cancelled]) then
            Error(RentalDeleteNotAllowedErr, "No.", Status);

        RentalLine.SetRange("Rental No.", "No.");
        RentalLine.DeleteAll(false);
    end;
'''
_RH_ASSIST = '''
    procedure AssistEdit(OldRentalHeader: Record "Rental Header"): Boolean
    var
        RentalSetup: Record "Rental Setup";
        NoSeries: Codeunit "No. Series";
    begin
        RentalSetup.GetSetup();
        RentalSetup.TestField("Rental Nos.");
        if NoSeries.LookupRelatedNoSeries(RentalSetup."Rental Nos.", OldRentalHeader."No. Series", "No. Series") then begin
            "No." := NoSeries.GetNextNo("No. Series");
            exit(true);
        end;
    end;
'''
# 2.6.1: Cancellation Reason; 2.2.4: lookup; 2.1.10: AssistEdit; 2.1.8: OnDelete; 2.1.7: Total Amount
RH_7 = brez(RH_KONCNA, _RH_CANCEL_FIELD)                       # stanje pred 2.6.1
RH_6 = brez(RH_7, _RH_LOOKUP)                                  # pred 2.2.4
RH_5 = brez(RH_6, _RH_NO_VALIDATE, _RH_ASSIST)                 # pred 2.1.10 (DODATNO: ročne številke)
RH_4 = brez(RH_5, _RH_ONDELETE, _RH_VAR_DELETE)                # pred 2.1.8
RH_3 = brez(RH_4, _RH_TOTAL)                                   # pred 2.1.7
RH_2 = brez(RH_3, _RH_ONINSERT)                                # pred 2.1.5
RH_1 = brez(RH_2, _RH_DATE_VALIDATE, _RH_RETURN_VALIDATE)      # 2.1.3: osnovna tabela
RH_1 = zamenjaj(RH_1, _RH_VAR_DATES, '')

# ---------------------------------------------------------------- Rental Line (oblika ob koncu FAZE 2)
RL_KONCNA = '''table 50103 "Rental Line"
{
    Caption = 'Rental Line';
    DataClassification = CustomerContent;
    fields
    {
        field(1; "Rental No."; Code[20])
        {
            Caption = 'Rental No.';
            NotBlank = true;
            TableRelation = "Rental Header"."No.";
        }

        field(2; "Line No."; Integer)
        {
            Caption = 'Line No.';
        }

        field(3; "Bicycle No."; Code[20])
        {
            Caption = 'Bicycle No.';
            ToolTip = 'Specifies the rented bicycle. Only available bicycles can be selected.';
            NotBlank = true;
            TableRelation = Bicycle."No." where(Status = const(Available));

            trigger OnValidate()
            var
                Bicycle: Record Bicycle;
                ExistingRentalLine: Record "Rental Line";
            begin
                if not Bicycle.Get("Bicycle No.") then
                    Error(BicycleNotFoundErr, "Bicycle No.");

                if Bicycle."Rental Type Code" = '' then
                    Error(NoRentalTypeErr, Bicycle."No.");

                ExistingRentalLine.SetRange("Rental No.", "Rental No.");
                ExistingRentalLine.SetRange("Bicycle No.", "Bicycle No.");
                ExistingRentalLine.SetFilter("Line No.", '<>%1', "Line No.");

                if not ExistingRentalLine.IsEmpty() then
                    Error(BicycleAlreadyOnRentalErr, "Bicycle No.", "Rental No.");

                if Bicycle.Status <> Bicycle.Status::Available then
                    Error(BicycleNotAvailableErr, Bicycle."No.", Bicycle.Status);

                Description := Bicycle.Description;

                // Na novi vrstici predlagamo število dni iz datumov na glavi izposoje
                if xRec."Bicycle No." = '' then
                    SuggestRentalDays();

                SetDailyRate(Bicycle);
            end;
        }

        field(4; "Description"; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the bicycle or the reason for the adjustment.';
        }

        field(5; "Daily Rate"; Decimal)
        {
            Caption = 'Daily Rate';
            ToolTip = 'Specifies the daily rate from the price list, rental type or sales price list.';
            trigger OnValidate()
            begin
                if "Daily Rate" < 0 then
                    Error(NegativeDailyRateErr);

                CalculateLineAmount();
            end;
        }

        field(6; "Rental Days"; Integer)
        {
            Caption = 'Rental Days';
            ToolTip = 'Specifies the number of rental days. It is recalculated from the actual return date when the bicycles are returned.';
            MinValue = 1;
            InitValue = 1;

            trigger OnValidate()
            begin
                CalculateLineAmount();
            end;
        }

        field(7; "Line Amount"; Decimal)
        {
            Caption = 'Line Amount';
            ToolTip = 'Specifies the line amount: Daily Rate × Rental Days, reduced by the line discount.';
            Editable = false;
        }
    }

    keys
    {
        key(PK; "Rental No.", "Line No.")
        {
            Clustered = true;
            SumIndexFields = "Line Amount";
        }
    }

    var
        BicycleNotFoundErr: Label 'Bicycle %1 does not exist.', Comment = '%1 = Bicycle No.';
        NoRentalTypeErr: Label 'Bicycle %1 does not have a rental type.', Comment = '%1 = Bicycle No.';
        BicycleAlreadyOnRentalErr: Label 'Bicycle %1 is already present on rental %2.', Comment = '%1 = Bicycle No., %2 = Rental No.';
        BicycleNotAvailableErr: Label 'Bicycle %1 is not available for rental. Current status: %2.', Comment = '%1 = Bicycle No., %2 = Bicycle status';
        RentalHeaderNotFoundErr: Label 'Rental header %1 does not exist.', Comment = '%1 = Rental No.';
        RentalTypeNotFoundErr: Label 'Rental type %1 does not exist.', Comment = '%1 = Rental Type Code';
        RentalNotOpenErr: Label 'Rental lines cannot be changed because rental %1 has status %2.', Comment = '%1 = Rental No., %2 = Rental status';
        NegativeDailyRateErr: Label 'The daily rate on a rental line cannot be negative.';

    trigger OnInsert()
    begin
        EnsureRentalIsOpen();
    end;

    trigger OnModify()
    begin
        EnsureRentalIsOpen();
    end;

    trigger OnDelete()
    begin
        EnsureRentalIsOpen();
    end;

    local procedure CalculateLineAmount()
    begin
        "Line Amount" := Round("Daily Rate" * "Rental Days");
    end;

    local procedure SetDailyRate(Bicycle: Record Bicycle)
    var
        RentalType: Record "Rental Type";
    begin
        if not RentalType.Get(Bicycle."Rental Type Code") then
            Error(RentalTypeNotFoundErr, Bicycle."Rental Type Code");

        Validate("Daily Rate", RentalType."Daily Rate");
    end;

    local procedure SuggestRentalDays()
    var
        RentalHeader: Record "Rental Header";
    begin
        if not RentalHeader.Get("Rental No.") then
            exit;

        if (RentalHeader."Rental Date" = 0D) or (RentalHeader."Expected Return Date" = 0D) then
            exit;

        "Rental Days" := RentalHeader."Expected Return Date" - RentalHeader."Rental Date";
        if "Rental Days" < 1 then
            "Rental Days" := 1;
    end;

    local procedure EnsureRentalIsOpen()
    var
        RentalHeader: Record "Rental Header";
    begin
        if not RentalHeader.Get("Rental No.") then
            Error(RentalHeaderNotFoundErr, "Rental No.");

        if RentalHeader.Status <> RentalHeader.Status::Open then
            Error(RentalNotOpenErr, "Rental No.", RentalHeader.Status);
    end;
}'''

_RL_SUMINDEX = '''
            SumIndexFields = "Line Amount";'''
_RL_SUGGEST_CALL = '''

                // Na novi vrstici predlagamo število dni iz datumov na glavi izposoje
                if xRec."Bicycle No." = '' then
                    SuggestRentalDays();'''
_RL_SUGGEST_PROC = '''
    local procedure SuggestRentalDays()
    var
        RentalHeader: Record "Rental Header";
    begin
        if not RentalHeader.Get("Rental No.") then
            exit;

        if (RentalHeader."Rental Date" = 0D) or (RentalHeader."Expected Return Date" = 0D) then
            exit;

        "Rental Days" := RentalHeader."Expected Return Date" - RentalHeader."Rental Date";
        if "Rental Days" < 1 then
            "Rental Days" := 1;
    end;
'''
_RL_TRIGGERS = '''
    trigger OnInsert()
    begin
        EnsureRentalIsOpen();
    end;

    trigger OnModify()
    begin
        EnsureRentalIsOpen();
    end;

    trigger OnDelete()
    begin
        EnsureRentalIsOpen();
    end;
'''
_RL_ENSURE = '''

    local procedure EnsureRentalIsOpen()
    var
        RentalHeader: Record "Rental Header";
    begin
        if not RentalHeader.Get("Rental No.") then
            Error(RentalHeaderNotFoundErr, "Rental No.");

        if RentalHeader.Status <> RentalHeader.Status::Open then
            Error(RentalNotOpenErr, "Rental No.", RentalHeader.Status);
    end;'''
_RL_LBL_HEADER = '''        RentalHeaderNotFoundErr: Label 'Rental header %1 does not exist.', Comment = '%1 = Rental No.';
'''
_RL_LBL_NOTOPEN = '''        RentalNotOpenErr: Label 'Rental lines cannot be changed because rental %1 has status %2.', Comment = '%1 = Rental No., %2 = Rental status';
'''
RL_3 = brez(RL_KONCNA, _RL_SUGGEST_CALL, _RL_SUGGEST_PROC)          # pred 2.1.9 (DODATNO: predlog dni)
RL_2 = brez(RL_3, _RL_TRIGGERS, _RL_LBL_HEADER, _RL_LBL_NOTOPEN)    # pred 2.1.6 (kontrola statusa)
RL_2 = brez(RL_2, _RL_ENSURE)
RL_1 = brez(RL_2, _RL_SUMINDEX)                                     # 2.1.4: tabela vrstic

# ---------------------------------------------------------------- Bicycle (OnDelete iz Naloge 1.2)
B_KONCNA = zamenjaj(B_3, '''    var
        StatusManagedByRentalErr''', '''    var
        BicycleIsOnRentalErr: Label 'The bicycle %1 cannot be deleted because it is currently on rental %2 with status %3.', Comment = '%1 = Bicycle No., %2 = Rental No., %3 = Rental Status';
        StatusManagedByRentalErr''')
B_KONCNA = zamenjaj(B_KONCNA, '''        TestField("Rental Type Code");
    end;
}''', '''        TestField("Rental Type Code");
    end;

    trigger OnDelete()
    var
        RentalHeader: Record "Rental Header";
        RentalLine: Record "Rental Line";
    begin
        RentalLine.SetRange("Bicycle No.", "No.");
        if RentalLine.FindSet() then
            repeat
                if RentalHeader.Get(RentalLine."Rental No.") then
                    if RentalHeader.Status in [RentalHeader.Status::Open, RentalHeader.Status::Active] then
                        Error(BicycleIsOnRentalErr, "No.", RentalHeader."No.", RentalHeader.Status);
            until RentalLine.Next() = 0;
    end;
}''')

# ---------------------------------------------------------------- strani
SUB = '''page 50106 "Rental Line Subpage"
{
    PageType = ListPart;
    SourceTable = "Rental Line";
    Caption = 'Rental Lines';
    ApplicationArea = All;
    AutoSplitKey = true;
    DelayedInsert = true;

    layout
    {
        area(Content)
        {
            repeater(Lines)
            {
                field("Bicycle No."; Rec."Bicycle No.")
                {
                    ApplicationArea = All;
                    trigger OnValidate()
                    begin
                        CurrPage.Update(true);
                    end;
                }

                field(Description; Rec.Description)
                {
                    ApplicationArea = All;
                }

                field("Daily Rate"; Rec."Daily Rate")
                {
                    ApplicationArea = All;
                    trigger OnValidate()
                    begin
                        CurrPage.Update(true);
                    end;
                }

                field("Rental Days"; Rec."Rental Days")
                {
                    ApplicationArea = All;
                    trigger OnValidate()
                    begin
                        CurrPage.Update(true);
                    end;
                }

                field("Line Amount"; Rec."Line Amount")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}'''

CARD_KONCNA = '''page 50105 "Rental Card"
{
    PageType = Document;
    SourceTable = "Rental Header";
    Caption = 'Rental Card';
    ApplicationArea = All;

    layout
    {
        area(Content)
        {
            group(General)
            {
                Caption = 'General';
                Editable = RentalEditable;

                field("No."; Rec."No.")
                {
                    ApplicationArea = All;

                    trigger OnAssistEdit()
                    begin
                        if Rec.AssistEdit(xRec) then
                            CurrPage.Update();
                    end;
                }

                field("Customer No."; Rec."Customer No.")
                {
                    ApplicationArea = All;
                }

                field(Status; Rec.Status)
                {
                    ApplicationArea = All;
                    Editable = false;
                }

                field("Cancellation Reason"; Rec."Cancellation Reason")
                {
                    ApplicationArea = All;
                }
            }

            group(Dates)
            {
                Caption = 'Dates';
                Editable = RentalEditable;

                field("Rental Date"; Rec."Rental Date")
                {
                    ApplicationArea = All;
                }

                field("Expected Return Date"; Rec."Expected Return Date")
                {
                    ApplicationArea = All;
                }

                field("Actual Return Date"; Rec."Actual Return Date")
                {
                    ApplicationArea = All;
                    Editable = false;
                }
            }

            part(RentalLines; "Rental Line Subpage")
            {
                ApplicationArea = All;
                SubPageLink = "Rental No." = field("No.");
                UpdatePropagation = Both;
                Editable = RentalEditable;
            }

            group(Totals)
            {
                Caption = 'Totals';

                field("Total Amount"; Rec."Total Amount")
                {
                    ApplicationArea = All;
                }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(StartRental)
            {
                Caption = 'Start Rental';
                ApplicationArea = All;
                Enabled = Rec.Status = Rec.Status::Open;
                ToolTip = 'Starts the rental. The bicycles on the rental become rented.';
                Image = Start;

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.StartRental(Rec);
                    CurrPage.Update(false);
                end;
            }

            action(ProcessReturn)
            {
                Caption = 'Process Return';
                ApplicationArea = All;
                Enabled = Rec.Status = Rec.Status::Active;
                ToolTip = 'Processes the return of the bicycles and calculates the actual rental days.';
                Image = ReturnOrder;

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.ProcessReturn(Rec);
                    CurrPage.Update(false);
                end;
            }

            action(CancelRental)
            {
                Caption = 'Cancel Rental';
                ApplicationArea = All;
                Image = Cancel;
                Enabled = CanCancel;
                ToolTip = 'Cancels the rental. Rented bicycles become available again.';

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                    CancelDialog: Page "Rental Cancel Dialog";
                begin
                    CancelDialog.SetRentalNo(Rec."No.");

                    if CancelDialog.RunModal() <> Action::OK then
                        exit;

                    RentalManagement.CancelRental(Rec, CancelDialog.GetCancellationReason());
                    CurrPage.Update(false);
                end;
            }
        }

        area(Promoted)
        {
            group(Category_Process)
            {
                Caption = 'Process';

                actionref(StartRental_Promoted; StartRental)
                {
                }
                actionref(ProcessReturn_Promoted; ProcessReturn)
                {
                }
                actionref(CancelRental_Promoted; CancelRental)
                {
                }
            }
        }
    }

    var
        RentalEditable: Boolean;
        CanCancel: Boolean;

    trigger OnNewRecord(BelowxRec: Boolean)
    begin
        // Datum izposoje nastavimo že ob novem zapisu, da kontrola datumov velja od prvega vnosa
        Rec."Rental Date" := WorkDate();
    end;

    trigger OnAfterGetCurrRecord()
    begin
        RentalEditable := Rec.Status = Rec.Status::Open;
        CanCancel := Rec.Status in [Rec.Status::Open, Rec.Status::Active];
    end;
}'''

_CARD_CANCEL_FIELD = '''

                field("Cancellation Reason"; Rec."Cancellation Reason")
                {
                    ApplicationArea = All;
                }'''
_CARD_CANCEL_ACTION = '''

            action(CancelRental)
            {
                Caption = 'Cancel Rental';
                ApplicationArea = All;
                Image = Cancel;
                Enabled = CanCancel;
                ToolTip = 'Cancels the rental. Rented bicycles become available again.';

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                    CancelDialog: Page "Rental Cancel Dialog";
                begin
                    CancelDialog.SetRentalNo(Rec."No.");

                    if CancelDialog.RunModal() <> Action::OK then
                        exit;

                    RentalManagement.CancelRental(Rec, CancelDialog.GetCancellationReason());
                    CurrPage.Update(false);
                end;
            }'''
_CARD_CANCEL_REF = '''
                actionref(CancelRental_Promoted; CancelRental)
                {
                }'''
_CARD_CANCAN_VAR = '''
        CanCancel: Boolean;'''
_CARD_CANCAN = '''
        CanCancel := Rec.Status in [Rec.Status::Open, Rec.Status::Active];'''
_CARD_ACTIONS = '''
    actions
    {
        area(Processing)
        {
            action(StartRental)
            {
                Caption = 'Start Rental';
                ApplicationArea = All;
                Enabled = Rec.Status = Rec.Status::Open;
                ToolTip = 'Starts the rental. The bicycles on the rental become rented.';
                Image = Start;

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.StartRental(Rec);
                    CurrPage.Update(false);
                end;
            }

            action(ProcessReturn)
            {
                Caption = 'Process Return';
                ApplicationArea = All;
                Enabled = Rec.Status = Rec.Status::Active;
                ToolTip = 'Processes the return of the bicycles and calculates the actual rental days.';
                Image = ReturnOrder;

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.ProcessReturn(Rec);
                    CurrPage.Update(false);
                end;
            }
        }

        area(Promoted)
        {
            group(Category_Process)
            {
                Caption = 'Process';

                actionref(StartRental_Promoted; StartRental)
                {
                }
                actionref(ProcessReturn_Promoted; ProcessReturn)
                {
                }
            }
        }
    }
'''
CARD_3 = brez(CARD_KONCNA, _CARD_CANCEL_FIELD, _CARD_CANCEL_ACTION, _CARD_CANCEL_REF, _CARD_CANCAN_VAR, _CARD_CANCAN)  # pred 2.6.x
CARD_2 = brez(CARD_3, _CARD_ACTIONS)                                # 2.2.2: kartica brez akcij

LIST = '''page 50104 "Rental List"
{
    PageType = List;
    SourceTable = "Rental Header";
    CardPageId = "Rental Card";
    Caption = 'Rental List';
    ApplicationArea = All;
    UsageCategory = Lists;
    Editable = false;
    RefreshOnActivate = true;

    layout
    {
        area(Content)
        {
            repeater(Rentals)
            {
                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                }

                field("Customer No."; Rec."Customer No.")
                {
                    ApplicationArea = All;
                }

                field("Rental Date"; Rec."Rental Date")
                {
                    ApplicationArea = All;
                }

                field("Expected Return Date"; Rec."Expected Return Date")
                {
                    ApplicationArea = All;
                }

                field(Status; Rec.Status)
                {
                    ApplicationArea = All;
                }

                field("Total Amount"; Rec."Total Amount")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}'''

CANCEL = '''page 50113 "Rental Cancel Dialog"
{
    PageType = StandardDialog;
    Caption = 'Cancel Rental';

    layout
    {
        area(Content)
        {
            group(General)
            {
                ShowCaption = false;

                field("Rental No."; RentalNo)
                {
                    ApplicationArea = All;
                    Caption = 'Rental No.';
                    Editable = false;
                    ToolTip = 'Specifies the rental that will be cancelled.';
                }

                field("Cancellation Reason"; CancellationReason)
                {
                    ApplicationArea = All;
                    Caption = 'Cancellation Reason';
                    ToolTip = 'Specifies why the rental is being cancelled. The cancellation cannot be undone.';
                }
            }
        }
    }

    var
        RentalNo: Code[20];
        CancellationReason: Text[100];
        CancellationReasonMissingErr: Label 'Enter a reason for the cancellation.';

    trigger OnQueryClosePage(CloseAction: Action): Boolean
    begin
        if CloseAction = Action::OK then
            if DelChr(CancellationReason, '=', ' ') = '' then
                Error(CancellationReasonMissingErr);

        exit(true);
    end;

    procedure SetRentalNo(NewRentalNo: Code[20])
    begin
        RentalNo := NewRentalNo;
    end;

    procedure GetCancellationReason(): Text[100]
    begin
        exit(CancellationReason);
    end;
}'''

# ---------------------------------------------------------------- Rental Management (oblika ob koncu FAZE 2)
MGMT_KONCNA = '''codeunit 50100 "Rental Management"
{
    procedure StartRental(var RentalHeader: Record "Rental Header")
    var
        RentalLine: Record "Rental Line";
        Bicycle: Record Bicycle;
        RentalType: Record "Rental Type";
    begin
        RentalHeader.LockTable();
        RentalHeader.Get(RentalHeader."No.");

        if RentalHeader.Status <> RentalHeader.Status::Open then
            Error(RentalNotOpenErr, RentalHeader."No.", RentalHeader.Status);

        Bicycle.LockTable();

        RentalHeader.TestField("Customer No.");
        RentalHeader.TestField("Rental Date");

        // Izposoje ni mogoče začeti pred datumom izposoje, saj je kasneje ne bi bilo mogoče vrniti
        if RentalHeader."Rental Date" > WorkDate() then
            Error(RentalDateInFutureErr, RentalHeader."No.", RentalHeader."Rental Date");

        // Najprej preverimo vse vrstice, šele nato spremenimo status koles
        RentalLine.SetRange("Rental No.", RentalHeader."No.");
        if RentalLine.IsEmpty() then
            Error(NoRentalLinesErr, RentalHeader."No.");

        RentalLine.FindSet();
        repeat
            RentalLine.TestField("Bicycle No.");
            RentalLine.TestField("Rental Days");

            if not Bicycle.Get(RentalLine."Bicycle No.") then
                Error(BicycleNotFoundErr, RentalLine."Bicycle No.");

            if Bicycle.Status <> Bicycle.Status::Available then
                Error(BicycleNotAvailableErr, RentalLine."Bicycle No.", Bicycle.Status);

            if not RentalType.Get(Bicycle."Rental Type Code") then
                Error(RentalTypeNotFoundErr, Bicycle."Rental Type Code");

            if RentalLine."Rental Days" > RentalType."Max Rental Days" then
                Error(MaxRentalDaysExceededErr, RentalLine."Bicycle No.", RentalType."Max Rental Days");
        until RentalLine.Next() = 0;

        RentalLine.FindSet();
        repeat
            Bicycle.Get(RentalLine."Bicycle No.");
            Bicycle.Status := Bicycle.Status::Rented;
            Bicycle.Modify(true);
        until RentalLine.Next() = 0;

        RentalHeader.Status := RentalHeader.Status::Active;
        RentalHeader.Modify(true);
    end;

    procedure CancelRental(var RentalHeader: Record "Rental Header"; CancellationReason: Text[100])
    var
        RentalLine: Record "Rental Line";
        Bicycle: Record Bicycle;
    begin
        if DelChr(CancellationReason, '=', ' ') = '' then
            Error(CancellationReasonMissingErr, RentalHeader."No.");

        RentalHeader.LockTable();
        RentalHeader.Get(RentalHeader."No.");

        case RentalHeader.Status of
            RentalHeader.Status::Open:
                ; // Kolesa še niso izposojena, zato ni treba ničesar urediti
            RentalHeader.Status::Active:
                begin
                    Bicycle.LockTable();
                    RentalLine.SetRange("Rental No.", RentalHeader."No.");
                    if RentalLine.FindSet() then
                        repeat
                            Bicycle.Get(RentalLine."Bicycle No.");
                            Bicycle.Status := Bicycle.Status::Available;
                            Bicycle.Modify(true);
                        until RentalLine.Next() = 0;
                end;
            else
                Error(CannotCancelErr, RentalHeader."No.", RentalHeader.Status);
        end;

        RentalHeader."Cancellation Reason" := CancellationReason;
        RentalHeader.Status := RentalHeader.Status::Cancelled;
        RentalHeader.Modify(true);
    end;

    procedure ProcessReturn(var RentalHeader: Record "Rental Header")
    var
        RentalLine: Record "Rental Line";
        Bicycle: Record Bicycle;
        ActualRentalDays: Integer;
    begin
        RentalHeader.LockTable();
        RentalHeader.Get(RentalHeader."No.");

        if RentalHeader.Status <> RentalHeader.Status::Active then
            Error(RentalNotActiveErr, RentalHeader."No.", RentalHeader.Status);

        Bicycle.LockTable();

        RentalHeader.TestField("Rental Date");
        RentalHeader."Actual Return Date" := WorkDate();

        if RentalHeader."Actual Return Date" < RentalHeader."Rental Date" then
            Error(ReturnBeforeRentalDateErr);

        ActualRentalDays := RentalHeader."Actual Return Date" - RentalHeader."Rental Date";
        if ActualRentalDays < 1 then
            ActualRentalDays := 1;

        // Najprej preverimo vse vrstice, šele nato jih spremenimo
        RentalLine.SetRange("Rental No.", RentalHeader."No.");
        if RentalLine.IsEmpty() then
            Error(NoRentalLinesErr, RentalHeader."No.");

        RentalLine.FindSet();
        repeat
            if not Bicycle.Get(RentalLine."Bicycle No.") then
                Error(BicycleNotFoundErr, RentalLine."Bicycle No.");
        until RentalLine.Next() = 0;

        RentalLine.FindSet();
        repeat
            Bicycle.Get(RentalLine."Bicycle No.");
            Bicycle.Status := Bicycle.Status::Available;
            Bicycle.Modify(true);

            RentalLine.Validate("Rental Days", ActualRentalDays);
            RentalLine.Modify(false);
        until RentalLine.Next() = 0;

        RentalHeader.Status := RentalHeader.Status::Returned;
        RentalHeader.Modify(true);
    end;

    var
        RentalNotOpenErr: Label 'Rental %1 must have status Open before it can be started. Current status: %2.', Comment = '%1 = Rental No., %2 = Rental status';
        RentalNotActiveErr: Label 'Rental %1 must have status Active before it can be returned. Current status: %2.', Comment = '%1 = Rental No., %2 = Rental status';
        NoRentalLinesErr: Label 'Rental %1 has no rental lines.', Comment = '%1 = Rental No.';
        BicycleNotFoundErr: Label 'Bicycle %1 does not exist.', Comment = '%1 = Bicycle No.';
        RentalTypeNotFoundErr: Label 'Rental type %1 does not exist.', Comment = '%1 = Rental Type Code';
        BicycleNotAvailableErr: Label 'Bicycle %1 is not available for rental. Current status: %2.', Comment = '%1 = Bicycle No., %2 = Bicycle status';
        CancellationReasonMissingErr: Label 'Enter a reason for the cancellation of rental %1.', Comment = '%1 = Rental No.';
        CannotCancelErr: Label 'Rental %1 cannot be cancelled. Current status: %2.', Comment = '%1 = Rental No., %2 = Rental status';
        ReturnBeforeRentalDateErr: Label 'Actual Return Date cannot be before Rental Date.';
        RentalDateInFutureErr: Label 'Rental %1 cannot be started before its rental date %2.', Comment = '%1 = Rental No., %2 = Rental Date';
        MaxRentalDaysExceededErr: Label 'Bicycle %1 cannot be rented for more than %2 days.', Comment = '%1 = Bicycle No., %2 = Max Rental Days';
}'''

_M_CANCEL = '''
    procedure CancelRental(var RentalHeader: Record "Rental Header"; CancellationReason: Text[100])
    var
        RentalLine: Record "Rental Line";
        Bicycle: Record Bicycle;
    begin
        if DelChr(CancellationReason, '=', ' ') = '' then
            Error(CancellationReasonMissingErr, RentalHeader."No.");

        RentalHeader.LockTable();
        RentalHeader.Get(RentalHeader."No.");

        case RentalHeader.Status of
            RentalHeader.Status::Open:
                ; // Kolesa še niso izposojena, zato ni treba ničesar urediti
            RentalHeader.Status::Active:
                begin
                    Bicycle.LockTable();
                    RentalLine.SetRange("Rental No.", RentalHeader."No.");
                    if RentalLine.FindSet() then
                        repeat
                            Bicycle.Get(RentalLine."Bicycle No.");
                            Bicycle.Status := Bicycle.Status::Available;
                            Bicycle.Modify(true);
                        until RentalLine.Next() = 0;
                end;
            else
                Error(CannotCancelErr, RentalHeader."No.", RentalHeader.Status);
        end;

        RentalHeader."Cancellation Reason" := CancellationReason;
        RentalHeader.Status := RentalHeader.Status::Cancelled;
        RentalHeader.Modify(true);
    end;
'''
_M_CANCEL_LBL = '''        CancellationReasonMissingErr: Label 'Enter a reason for the cancellation of rental %1.', Comment = '%1 = Rental No.';
        CannotCancelErr: Label 'Rental %1 cannot be cancelled. Current status: %2.', Comment = '%1 = Rental No., %2 = Rental status';
'''
_M_RETURN = '''
    procedure ProcessReturn(var RentalHeader: Record "Rental Header")
    var
        RentalLine: Record "Rental Line";
        Bicycle: Record Bicycle;
        ActualRentalDays: Integer;
    begin
        RentalHeader.LockTable();
        RentalHeader.Get(RentalHeader."No.");

        if RentalHeader.Status <> RentalHeader.Status::Active then
            Error(RentalNotActiveErr, RentalHeader."No.", RentalHeader.Status);

        Bicycle.LockTable();

        RentalHeader.TestField("Rental Date");
        RentalHeader."Actual Return Date" := WorkDate();

        if RentalHeader."Actual Return Date" < RentalHeader."Rental Date" then
            Error(ReturnBeforeRentalDateErr);

        ActualRentalDays := RentalHeader."Actual Return Date" - RentalHeader."Rental Date";
        if ActualRentalDays < 1 then
            ActualRentalDays := 1;

        // Najprej preverimo vse vrstice, šele nato jih spremenimo
        RentalLine.SetRange("Rental No.", RentalHeader."No.");
        if RentalLine.IsEmpty() then
            Error(NoRentalLinesErr, RentalHeader."No.");

        RentalLine.FindSet();
        repeat
            if not Bicycle.Get(RentalLine."Bicycle No.") then
                Error(BicycleNotFoundErr, RentalLine."Bicycle No.");
        until RentalLine.Next() = 0;

        RentalLine.FindSet();
        repeat
            Bicycle.Get(RentalLine."Bicycle No.");
            Bicycle.Status := Bicycle.Status::Available;
            Bicycle.Modify(true);

            RentalLine.Validate("Rental Days", ActualRentalDays);
            RentalLine.Modify(false);
        until RentalLine.Next() = 0;

        RentalHeader.Status := RentalHeader.Status::Returned;
        RentalHeader.Modify(true);
    end;
'''
_M_RETURN_LBL1 = '''        RentalNotActiveErr: Label 'Rental %1 must have status Active before it can be returned. Current status: %2.', Comment = '%1 = Rental No., %2 = Rental status';
'''
_M_RETURN_LBL2 = '''        ReturnBeforeRentalDateErr: Label 'Actual Return Date cannot be before Rental Date.';
'''
MGMT_2 = brez(MGMT_KONCNA, _M_CANCEL, _M_CANCEL_LBL)                  # pred 2.6.3
MGMT_1 = brez(MGMT_2, _M_RETURN, _M_RETURN_LBL1, _M_RETURN_LBL2)     # 2.3.1: samo StartRental

# ---------------------------------------------------------------- permission set
PERMSET_KONCNA = '''permissionset 50100 "BS Bike Rental"
{
    Caption = 'Bike Rental - Full Access';
    Assignable = true;
    Permissions = tabledata Bicycle = RIMD,
        tabledata "Rental Header" = RIMD,
        tabledata "Rental Line" = RIMD,
        tabledata "Rental Setup" = RIMD,
        tabledata "Rental Type" = RIMD,
        table Bicycle = X,
        table "Rental Header" = X,
        table "Rental Line" = X,
        table "Rental Setup" = X,
        table "Rental Type" = X,
        codeunit "Rental Management" = X,
        page "Bicycle Card" = X,
        page "Bicycle List" = X,
        page "Rental Cancel Dialog" = X,
        page "Rental Card" = X,
        page "Rental Line Subpage" = X,
        page "Rental List" = X,
        page "Rental Setup" = X,
        page "Rental Type Card" = X,
        page "Rental Type List" = X;
}'''
PERMSET_2_3 = brez(PERMSET_KONCNA, '''        page "Rental Cancel Dialog" = X,
''')                                                                # 2.3.4 (brez dialoga za preklic)
