

table 50105 "Rental Setup"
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

        field(3; "Default Rental Item No."; Code[20])
        {
            Caption = 'Default Rental Item No.';
            ToolTip = 'Specifies the item used on sales orders for rental types that don''t have their own rental item.';
            TableRelation = Item."No." where(Type = filter(Service | "Non-Inventory"));
        }

        field(4; "Service Nos."; Code[20])
        {
            Caption = 'Service Nos.';
            ToolTip = 'Specifies the number series used for bike service orders.';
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
}