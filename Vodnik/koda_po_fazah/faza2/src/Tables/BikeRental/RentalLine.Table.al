table 50103 "Rental Line"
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
}