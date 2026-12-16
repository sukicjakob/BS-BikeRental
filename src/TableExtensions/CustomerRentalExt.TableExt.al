

tableextension 50100 "Customer Rental Ext." extends Customer
{
    fields
    {
        field(50100; "Preferred Rental Type"; Code[20])
        {
            Caption = 'Preferred Rental Type';
            ToolTip = 'Specifies the rental type the customer prefers.';
            DataClassification = CustomerContent;
            TableRelation = "Rental Type".Code;
        }

        field(50101; "VIP Customer"; Boolean)
        {
            Caption = 'VIP Customer';
            ToolTip = 'Specifies whether the customer is a VIP customer.';
            DataClassification = CustomerContent;
        }

        field(50102; "Max Active Rentals"; Integer)
        {
            Caption = 'Max Active Rentals';
            ToolTip = 'Specifies the maximum number of active rentals the customer can have at the same time. The value 0 means the customer cannot rent bicycles.';
            DataClassification = CustomerContent;
            MinValue = 0;
        }
    }
}