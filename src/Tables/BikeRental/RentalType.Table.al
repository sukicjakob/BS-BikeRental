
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
            ToolTip = 'Specifies the code of the rental type.';
            NotBlank = true;
        }

        field(2; "Description"; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the rental type.';
        }

        field(3; "Daily Rate"; Decimal)
        {
            Caption = 'Daily Rate';
            ToolTip = 'Specifies the basic daily rate. It is used when no valid rental price list exists for the rental date.';
            MinValue = 0;
        }

        field(4; "Max Rental Days"; Integer)
        {
            Caption = 'Max Rental Days';
            ToolTip = 'Specifies the maximum number of days a bicycle of this type can be rented.';
            MinValue = 1;
            InitValue = 1;
        }

        field(5; "Requires Deposit"; Boolean)
        {
            Caption = 'Requires Deposit';
            ToolTip = 'Specifies whether a deposit is required for this rental type.';

            trigger OnValidate()
            begin
                if "Requires Deposit" then
                    Validate("Deposit Amount")
                else
                    "Deposit Amount" := 0;
            end;
        }

        field(6; "Deposit Amount"; Decimal)
        {
            Caption = 'Deposit Amount';
            ToolTip = 'Specifies the deposit amount. Enter the amount before you select Requires Deposit.';
            MinValue = 0;

            trigger OnValidate()
            begin
                if "Requires Deposit" and ("Deposit Amount" <= 0) then
                    Error(DepositAmountErr);
            end;
        }

        field(7; "Rental Item No."; Code[20])
        {
            Caption = 'Rental Item No.';
            ToolTip = 'Specifies the service item that represents this rental type in sales price lists and on sales orders.';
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
        RentalPriceList: Record "Rental Price List";
    begin
        Bicycle.SetRange("Rental Type Code", Code);
        if Bicycle.FindFirst() then
            Error(RentalTypeDeleteNotAllowedErr, Code, Bicycle."No.");

        RentalPriceList.SetRange("Rental Type Code", Code);
        if RentalPriceList.FindFirst() then
            Error(RentalTypeUsedOnPriceListErr, Code, RentalPriceList.Code);
    end;

    var
        DepositAmountErr: Label 'Deposit Amount must be greater than 0 when a deposit is required. Enter the Deposit Amount before you select Requires Deposit.';
        RentalTypeDeleteNotAllowedErr: Label 'Rental type %1 cannot be deleted because it is currently used by bicycle %2.', Comment = '%1 = Rental Type Code, %2 = Bicycle No.';
        RentalTypeUsedOnPriceListErr: Label 'Rental type %1 cannot be deleted because it is used on price list %2.', Comment = '%1 = Rental Type Code, %2 = Price List Code';
}