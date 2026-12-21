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
                RentalType: Record "Rental Type";
            begin
                if RentalType.Get("Rental Type Code") then
                    Description := RentalType.Description;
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
        StatusManagedByRentalErr: Label 'The status Rented of bicycle %1 is managed by the rental process and cannot be changed manually.', Comment = '%1 = Bicycle No.';

    trigger OnInsert()
    begin
        TestField("Rental Type Code");
    end;
}