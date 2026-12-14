table 50108 "Bike Service Header"
{
    Caption = 'Bike Service Header';
    DataClassification = CustomerContent;

    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';
            ToolTip = 'Specifies the number of the service order.';

            trigger OnValidate()
            var
                RentalSetup: Record "Rental Setup";
                NoSeries: Codeunit "No. Series";
            begin
                if "No." <> xRec."No." then begin
                    RentalSetup.Get();
                    NoSeries.TestManual(RentalSetup."Service Nos.");
                    "No. Series" := '';
                end;
            end;
        }

        field(2; "Bicycle No."; Code[20])
        {
            Caption = 'Bicycle No.';
            ToolTip = 'Specifies the bicycle that is being serviced.';
            TableRelation = Bicycle."No.";

            trigger OnValidate()
            var
                Bicycle: Record Bicycle;
            begin
                TestField(Status, Status::Open);

                if "Bicycle No." = '' then
                    exit;

                Bicycle.Get("Bicycle No.");
                if Bicycle.Status = Bicycle.Status::Retired then
                    Error(BicycleRetiredErr, "Bicycle No.");

                CheckOpenServiceExists();
            end;
        }

        field(3; "Bicycle Description"; Text[100])
        {
            Caption = 'Bicycle Description';
            ToolTip = 'Specifies the description of the bicycle.';
            FieldClass = FlowField;
            CalcFormula = lookup(Bicycle.Description where("No." = field("Bicycle No.")));
            Editable = false;
        }

        field(4; "Service Type Code"; Code[20])
        {
            Caption = 'Service Type Code';
            ToolTip = 'Specifies the type of service.';
            TableRelation = "Service Type".Code;

            trigger OnValidate()
            var
                ServiceType: Record "Service Type";
                Mechanic: Record Mechanic;
            begin
                TestField(Status, Status::Open);

                if not ServiceType.Get("Service Type Code") then
                    exit;

                Description := ServiceType.Description;
                "Estimated Hours" := ServiceType."Default Duration (Hours)";

                if ("Mechanic No." = '') and (ServiceType."Default Mechanic No." <> '') then
                    if Mechanic.Get(ServiceType."Default Mechanic No.") and not Mechanic.Blocked then
                        Validate("Mechanic No.", ServiceType."Default Mechanic No.");
            end;
        }

        field(5; Description; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the service.';
        }

        field(6; "Mechanic No."; Code[20])
        {
            Caption = 'Mechanic No.';
            ToolTip = 'Specifies the mechanic assigned to the service order.';
            TableRelation = Mechanic."No.";

            trigger OnValidate()
            var
                Mechanic: Record Mechanic;
            begin
                if Status = Status::Completed then
                    Error(ServiceCompletedErr, "No.");

                if Mechanic.Get("Mechanic No.") then
                    if Mechanic.Blocked then
                        Error(MechanicBlockedErr, "Mechanic No.");
            end;
        }

        field(7; "Customer No."; Code[20])
        {
            Caption = 'Customer No.';
            ToolTip = 'Specifies the customer who will be charged for the service, for example for damage caused during a rental. Leave empty for internal service.';
            TableRelation = Customer."No.";

            trigger OnValidate()
            begin
                TestField("Sales Order No.", '');
            end;
        }

        field(8; "Status"; Enum "Bike Service Status")
        {
            Caption = 'Status';
            ToolTip = 'Specifies the status of the service order.';
            InitValue = Open;
            Editable = false;
        }

        field(9; "Order Date"; Date)
        {
            Caption = 'Order Date';
            ToolTip = 'Specifies the date when the service order was created.';
        }

        field(10; "Starting Date"; Date)
        {
            Caption = 'Starting Date';
            ToolTip = 'Specifies the date when the service started.';
            Editable = false;
        }

        field(11; "Completion Date"; Date)
        {
            Caption = 'Completion Date';
            ToolTip = 'Specifies the date when the service was completed.';
            Editable = false;
        }

        field(12; "Estimated Hours"; Decimal)
        {
            Caption = 'Estimated Hours';
            ToolTip = 'Specifies the estimated duration of the service in hours.';
            MinValue = 0;
            DecimalPlaces = 0 : 2;
        }

        field(13; "Problem Description"; Text[250])
        {
            Caption = 'Problem Description';
            ToolTip = 'Specifies the reported problem or damage.';
        }

        field(14; "Sales Order No."; Code[20])
        {
            Caption = 'Saler Order No.';
            ToolTip = 'Specifies the sales order created for this service.';
            TableRelation = "Sales Header"."No." where("Document Type" = const(Order));
            Editable = false;
        }

        field(15; "No. Series"; Code[20])
        {
            Caption = 'No. Series';
            TableRelation = "No. Series";
            Editable = false;
        }
    }

    keys
    {
        key(PK; "No.")
        {
            Clustered = true;
        }

        key(Bicycle; "Bicycle No.", "Order Date")
        {
        }
    }

    fieldgroups
    {
        fieldgroup(Dropdown; "No.", "Bicycle No.", Description, Status)
        {
        }
    }

    trigger OnInsert()
    var
        RentalSetup: Record "Rental Setup";
        NoSeries: Codeunit "No. Series";
    begin
        if "No." = '' then begin
            RentalSetup.Get();
            RentalSetup.TestField("Service Nos.");
            "No. Series" := RentalSetup."Service Nos.";
            "No." := NoSeries.GetNextNo("No. Series");
        end;

        if "Order Date" = 0D then
            "Order Date" := WorkDate();
    end;

    trigger OnDelete()
    var
    begin
        if Status <> Status::Open then
            Error(ServiceDeleteNotAllowedErr, "No.", Status);
    end;

    local procedure CheckOpenServiceExists()
    var
        BikeServiceHeader: Record "Bike Service Header";
    begin
        BikeServiceHeader.SetRange("Bicycle No.", "Bicycle No.");
        BikeServiceHeader.SetFilter(Status, '<>%1', BikeServiceHeader.Status::Completed);
        BikeServiceHeader.SetFilter("No.", '<>%1', "No.");
        if BikeServiceHeader.FindFirst() then
            Error(OpenServiceExistsErr, "Bicycle No.", BikeServiceHeader."No.");
    end;

    var
        BicycleRetiredErr: Label 'Bicycle %1 is retired and cannot be serviced.', Comment = '%1 = Bicycle No.';
        OpenServiceExistsErr: Label 'Bicycle %1 already has an unfinished service order %2.', Comment = '%1 = Bicycle No., %2 = Service Order No.';
        MechanicBlockedErr: Label 'Mechanic %1 is currently blocked and cannot be selected.', Comment = '%1 = Mechanic No.';
        ServiceCompletedErr: Label 'Service order %1 is already completed and cannot be changed.', Comment = '%1 = Service Order No.';
        ServiceDeleteNotAllowedErr: Label 'Service order %1 cannot be deleted because its status is %2. Only open service orders can be deleted.', Comment = '%1 = Service Order No., %2 = Status';
}