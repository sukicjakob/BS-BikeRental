codeunit 50100 "Rental Management"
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

        RentalHeader.CheckActiveRentalLimit();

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
}