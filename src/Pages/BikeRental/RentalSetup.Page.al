
page 50112 "Rental Setup"
{
    Caption = 'Rental Setup';
    PageType = Card;
    SourceTable = "Rental Setup";
    UsageCategory = Administration;
    ApplicationArea = All;
    InsertAllowed = false;
    DeleteAllowed = false;

    layout
    {
        area(Content)
        {
            group(Numbering)
            {
                Caption = 'Numbering';

                field("Rental Nos."; Rec."Rental Nos.")
                {
                    ApplicationArea = All;
                }

                field("Service Nos."; Rec."Service Nos.")
                {
                    ApplicationArea = All;
                }
            }

            group(Items)
            {
                Caption = 'Items';

                field("Default Rental Item No."; Rec."Default Rental Item No.")
                {
                    ApplicationArea = All;
                }
            }
        }
    }

    trigger OnOpenPage()
    begin
        Rec.Reset();
        if not Rec.Get() then begin
            Rec.Init();
            Rec.Insert();
        end;
    end;
}