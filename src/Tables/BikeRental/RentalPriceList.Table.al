
table 50104 "Rental Price List"
{
    Caption = 'Rental Price List';
    DataClassification = CustomerContent;
    LookupPageId = "Rental Price List";
    DrillDownPageId = "Rental Price List";

    fields
    {
        field(1; "Code"; Code[20])
        {
            Caption = 'Code';
            ToolTip = 'Specifies the code of the price list.';
            NotBlank = true;
        }

        field(2; "Description"; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the price list, for example the season.';
        }

        field(3; "Rental Type Code"; Code[20])
        {
            Caption = 'Rental Type Code';
            ToolTip = 'Specifies the rental type the price list applies to.';
            NotBlank = true;
            TableRelation = "Rental Type".Code;
        }

        field(4; "Starting Date"; Date)
        {
            Caption = 'Starting Date';
            ToolTip = 'Specifies the first date the price list is valid.';

            trigger OnValidate()
            begin
                if ("Ending Date" <> 0D) and ("Starting Date" > "Ending Date")
                then
                    Error(StartingAfterEndingErr);
            end;
        }

        field(5; "Ending Date"; Date)
        {
            Caption = 'Ending Date';
            ToolTip = 'Specifies the last date the price list is valid.';

            trigger OnValidate()
            begin
                if ("Starting Date" <> 0D) and ("Ending Date" < "Starting Date")
                then
                    Error(EndingBeforeStartingErr);
            end;
        }

        field(6; "Daily Rate"; Decimal)
        {
            Caption = 'Daily Rate';
            ToolTip = 'Specifies the daily rate in this period.';
            MinValue = 0;
        }
    }

    keys
    {
        key(PK; "Code")
        {
            Clustered = true;
        }

        key(RentalTypeDate; "Rental Type Code", "Starting Date", "Ending Date")
        {
        }
    }

    var
        StartingAfterEndingErr: Label 'Starting Date cannot be after Ending Date.';
        EndingBeforeStartingErr: Label 'Ending Date cannot be before Starting Date.';
        OverlappingPeriodErr: Label 'A price list with an overlapping period already exists for %1.', Comment = '%1 = Rental Type Code';

    trigger OnInsert()
    begin
        CheckMandatoryFields();
        CheckForOverlappingPeriod();
    end;

    trigger OnModify()
    begin
        CheckMandatoryFields();
        CheckForOverlappingPeriod();
    end;

    local procedure CheckForOverlappingPeriod()
    var
        ExistingPriceList: Record "Rental Price List";
    begin
        if ("Rental Type Code" = '') or ("Starting Date" = 0D) or ("Ending Date" = 0D) then
            exit;

        ExistingPriceList.SetRange("Rental Type Code", "Rental Type Code");
        ExistingPriceList.SetFilter(Code, '<>%1', Code);
        ExistingPriceList.SetFilter("Starting Date", '<=%1', "Ending Date");
        ExistingPriceList.SetFilter("Ending Date", '>=%1', "Starting Date");

        if not ExistingPriceList.IsEmpty() then
            Error(OverlappingPeriodErr, "Rental Type Code");
    end;

    local procedure CheckMandatoryFields()
    begin
        TestField("Rental Type Code");
        TestField("Starting Date");
        TestField("Ending Date");
    end;
}
