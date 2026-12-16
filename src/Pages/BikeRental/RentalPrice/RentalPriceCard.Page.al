
page 50108 "Rental Price Card"
{
    PageType = Card;
    SourceTable = "Rental Price List";
    Caption = 'Rental Price Card';
    ApplicationArea = All;
    DelayedInsert = true;

    layout
    {
        area(Content)
        {
            group(General)
            {
                Caption = 'General';

                field("Code"; Rec."Code")
                {
                    ApplicationArea = All;
                    ShowMandatory = true;
                }

                field("Description"; Rec."Description")
                {
                    ApplicationArea = All;
                }

                field("Rental Type Code"; Rec."Rental Type Code")
                {
                    ApplicationArea = All;
                    ShowMandatory = true;
                }

                field("Starting Date"; Rec."Starting Date")
                {
                    ApplicationArea = All;
                    ShowMandatory = true;
                }

                field("Ending Date"; Rec."Ending Date")
                {
                    ApplicationArea = All;
                    ShowMandatory = true;
                }

                field("Daily Rate"; Rec."Daily Rate")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}
