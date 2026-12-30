
page 50101 "Rental Type Card"
{
    PageType = Card;
    SourceTable = "Rental Type";
    Caption = 'Rental Type Card';
    ApplicationArea = All;

    layout
    {
        area(Content)
        {
            group(GeneralInfo)
            {
                Caption = 'General Info';

                field(Code; Rec."Code")
                {
                    ApplicationArea = All;
                }

                field(Description; Rec."Description")
                {
                    ApplicationArea = All;
                }
            }

            group(RentalInfo)
            {
                Caption = 'Rental Info';

                field(DailyRate; Rec."Daily Rate")
                {
                    ApplicationArea = All;
                }

                field("Rental Item No."; Rec."Rental Item No.")
                {
                    ApplicationArea = All;
                }

                field(MaxRentalDays; Rec."Max Rental Days")
                {
                    ApplicationArea = All;
                }
            }

            group(DepositInfo)
            {
                Caption = 'Deposit Info';

                field(RequiresDeposit; Rec."Requires Deposit")
                {
                    ApplicationArea = All;
                }

                field(DepositAmount; Rec."Deposit Amount")
                {
                    ApplicationArea = All;
                    Editable = Rec."Requires Deposit";
                }
            }
        }
    }

    trigger OnQueryClosePage(CloseAction: Action): Boolean
    begin
        if Rec."Requires Deposit" and (Rec."Deposit Amount" = 0) then
            Error(DepositAmountMissingErr, Rec.Code);
        exit(true);
    end;

    var
        DepositAmountMissingErr: Label 'Rental type %1 requires a deposit. Enter a Deposit Amount greater than 0, or clear Requires Deposit.', Comment = '%1 = Rental Type Code';
}