
table 50101 "Bicycle"
{
    Caption = 'Bicycle';
    DataClassification = CustomerContent;
    LookupPageId = "Bicycle List";
    DrillDownPageId = "Bicycle List";
    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';
            ToolTip = 'Specifies the number of the bicycle.';
            NotBlank = true;
        }

        field(2; "Rental Type Code"; Code[20])
        {
            Caption = 'Rental Type Code';
            ToolTip = 'Specifies the rental type of the bicycle.';
            NotBlank = true;
            TableRelation = "Rental Type".Code;

            trigger OnValidate()
            var
                RentalTypeRecord: Record "Rental Type";
            begin
                if RentalTypeRecord.Get("Rental Type Code") then
                    Description := RentalTypeRecord.Description;
            end;
        }

        field(3; "Description"; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the bicycle.';
        }

        field(4; "Status"; Enum "Bicycle Status")
        {
            Caption = 'Status';
            ToolTip = 'Specifies the status of the bicycle. The status Rented is set by the rental process and cannot be changed manually.';
            InitValue = Available;

            trigger OnValidate()
            begin
                // Status Rented upravlja izključno proces izposoje
                if Status = xRec.Status then
                    exit;

                if (Status = Status::Rented) or (xRec.Status = xRec.Status::Rented) then
                    Error(StatusManagedByRentalErr, "No.");
            end;
        }

        field(5; "Purchase Date"; Date)
        {
            Caption = 'Purchase Date';
            ToolTip = 'Specifies the date when the bicycle was purchased.';
        }

        field(6; "Purchase Price"; Decimal)
        {
            Caption = 'Purchase Price';
            ToolTip = 'Specifies the purchase price of the bicycle.';
            MinValue = 0;
        }

        field(7; "Current Location"; Text[100])
        {
            Caption = 'Current Location';
            ToolTip = 'Specifies where the bicycle is currently located.';
        }

        field(8; "Last Service Date"; Date)
        {
            Caption = 'Last Service Date';
            ToolTip = 'Specifies the date of the last service of the bicycle.';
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
        BicycleIsOnRentalErr: Label 'The bicycle %1 cannot be deleted because it is currently on rental %2 with status %3.', Comment = '%1 = Bicycle No., %2 = Rental No., %3 = Rental Status';
        StatusManagedByRentalErr: Label 'The status Rented of bicycle %1 is managed by the rental process and cannot be changed manually.', Comment = '%1 = Bicycle No.';

    trigger OnInsert()
    begin
        TestField("Rental Type Code");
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

            until RentalLine.Next() = 0
    end;
}