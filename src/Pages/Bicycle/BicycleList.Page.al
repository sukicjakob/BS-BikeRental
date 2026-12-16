
page 50102 "Bicycle List"
{
    PageType = List;
    SourceTable = "Bicycle";
    CardPageId = "Bicycle Card";
    Caption = 'Bicycle List';
    ApplicationArea = All;
    UsageCategory = Lists;
    Editable = false;

    layout
    {
        area(Content)
        {
            repeater(Bicycles)
            {
                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                }
                field(Description; Rec."Description")
                {
                    ApplicationArea = All;
                }

                field("Rental Type Code"; Rec."Rental Type Code")
                {
                    ApplicationArea = All;
                }

                field(Status; Rec."Status")
                {
                    ApplicationArea = All;
                }

                field("Current Location"; Rec."Current Location")
                {
                    ApplicationArea = All;
                }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(ImportBicycles)
            {
                Caption = 'Import Bicycles';
                ApplicationArea = All;
                Image = Import;
                ToolTip = 'Imports bicycles from an XML file. Existing and invalid records are skipped.';

                trigger OnAction()
                begin
                    Xmlport.Run(Xmlport::"Bicycle Import", true, true);
                    CurrPage.Update(false);
                end;
            }
        }

        area(Promoted)
        {
            group(Category_Process)
            {
                Caption = 'Process';

                actionref(ImportBicycles_Promoted; ImportBicycles)
                {
                }
            }
        }
    }
}
