page 50117 "Rental API"
{
    PageType = API;
    APIPublisher = 'bsbikerental';
    APIGroup = 'rental';
    APIVersion = 'v1.0';
    EntityName = 'rental';
    EntitySetName = 'rentals';
    EntityCaption = 'Rental';
    EntitySetCaption = 'Rentals';
    SourceTable = "Rental Header";
    ODataKeyFields = SystemId;
    DataAccessIntent = ReadOnly;
    Editable = false;
    InsertAllowed = false;
    ModifyAllowed = false;
    DeleteAllowed = false;

    layout
    {
        area(Content)
        {
            repeater(Group)
            {
                field(id; Rec.SystemId)
                {
                    Caption = 'Id';
                }
                field(no; Rec."No.")
                {
                    Caption = 'No.';
                }
                field(customerNo; Rec."Customer No.")
                {
                    Caption = 'Customer No.';
                }
                field(rentalDate; Rec."Rental Date")
                {
                    Caption = 'Rental Date';
                }
                field(expectedReturnDate; Rec."Expected Return Date")
                {
                    Caption = 'Expected Return Date';
                }
                field(actualReturnDate; Rec."Actual Return Date")
                {
                    Caption = 'Actual Return Date';
                }
                field(status; Rec.Status)
                {
                    Caption = 'Status';
                }
                field(totalAmount; Rec."Total Amount")
                {
                    Caption = 'Total Amount';
                }
            }
        }
    }
    trigger OnAfterGetRecord()
    begin
        Rec.CalcFields("Total Amount");
    end;
}