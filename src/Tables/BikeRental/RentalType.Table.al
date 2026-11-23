
table 50100 "Rental Type"
{
    Caption = 'Rental Type';
    DataClassification = CustomerContent;
    LookupPageId = "Rental Type List";
    DrillDownPageId = "Rental Type List";

    fields
    {
        field(1; "Code"; Code[20])
        {
            Caption = 'Code';
            NotBlank = true;
        }

        field(2; "Description"; Text[100])
        {
            Caption = 'Description';
        }

        field(3; "Daily Rate"; Decimal)
        {
            Caption = 'Daily Rate';
            MinValue = 0;
        }

        field(4; "Max Rental Days"; Integer)
        {
            Caption = 'Max Rental Days';
            MinValue = 1;
        }

        field(5; "Requires Deposit"; Boolean)
        {
            Caption = 'Requires Deposit';
        }

        field(6; "Deposit Amount"; Decimal)
        {
            Caption = 'Deposit Amount';

            trigger OnValidate()
            begin
                if "Requires Deposit" and ("Deposit Amount" <= 0) then
                    Error(DepositAmountErr);
            end;
        }

        field(7; "Rental Item No."; Code[20])
        {
            Caption = 'Rental Item No.';
            TableRelation = Item."No." where(Type = filter(Service | "Non-Inventory"));
        }
    }

    keys
    {
        key(PK; "Code")
        {
            Clustered = true;
        }
    }

    trigger OnDelete()
    var
        Bicycle: Record Bicycle;
    begin
        Bicycle.SetRange("Rental Type Code", Code);
        if Bicycle.FindFirst() then
            Error(RentalTypeDeleteNotAllowedErr, Code, Bicycle."No.");
    end;

    var
        DepositAmountErr: Label 'Deposit Amount must be greater than 0 when a deposit is required.';
        RentalTypeDeleteNotAllowedErr: Label 'Rental type %1 cannot be deleted because it is currently used by bicycle %2.', Comment = '%1 = Rental Type Code, %2 = Bicycle No.';
}