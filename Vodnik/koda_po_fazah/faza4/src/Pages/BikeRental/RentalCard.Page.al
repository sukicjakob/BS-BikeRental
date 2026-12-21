page 50105 "Rental Card"
{
    PageType = Document;
    SourceTable = "Rental Header";
    Caption = 'Rental Card';
    ApplicationArea = All;

    layout
    {
        area(Content)
        {
            group(General)
            {
                Caption = 'General';
                Editable = RentalEditable;

                field("No."; Rec."No.")
                {
                    ApplicationArea = All;

                    trigger OnAssistEdit()
                    begin
                        if Rec.AssistEdit(xRec) then
                            CurrPage.Update();
                    end;
                }

                field("Customer No."; Rec."Customer No.")
                {
                    ApplicationArea = All;

                    trigger OnValidate()
                    begin
                        CurrPage.Update();
                    end;
                }

                field(Status; Rec.Status)
                {
                    ApplicationArea = All;
                    Editable = false;
                }

                field("Cancellation Reason"; Rec."Cancellation Reason")
                {
                    ApplicationArea = All;
                }
            }

            group(Dates)
            {
                Caption = 'Dates';
                Editable = RentalEditable;

                field("Rental Date"; Rec."Rental Date")
                {
                    ApplicationArea = All;

                    trigger OnValidate()
                    begin
                        CurrPage.Update();
                    end;
                }

                field("Expected Return Date"; Rec."Expected Return Date")
                {
                    ApplicationArea = All;
                }

                field("Actual Return Date"; Rec."Actual Return Date")
                {
                    ApplicationArea = All;
                    Editable = false;
                }
            }

            part(RentalLines; "Rental Line Subpage")
            {
                ApplicationArea = All;
                SubPageLink = "Rental No." = field("No.");
                UpdatePropagation = Both;
                Editable = RentalEditable;
            }

            group(Totals)
            {
                Caption = 'Totals';

                field("Total Amount"; Rec."Total Amount")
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
            action(StartRental)
            {
                Caption = 'Start Rental';
                ApplicationArea = All;
                Enabled = Rec.Status = Rec.Status::Open;
                ToolTip = 'Starts the rental. The bicycles on the rental become rented.';
                Image = Start;

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.StartRental(Rec);
                    CurrPage.Update(false);
                end;
            }

            action(ProcessReturn)
            {
                Caption = 'Process Return';
                ApplicationArea = All;
                Enabled = Rec.Status = Rec.Status::Active;
                ToolTip = 'Processes the return of the bicycles and calculates the actual rental days.';
                Image = ReturnOrder;

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.ProcessReturn(Rec);
                    CurrPage.Update(false);
                end;
            }

            action(CancelRental)
            {
                Caption = 'Cancel Rental';
                ApplicationArea = All;
                Image = Cancel;
                Enabled = CanCancel;
                ToolTip = 'Cancels the rental. Rented bicycles become available again.';

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                    CancelDialog: Page "Rental Cancel Dialog";
                begin
                    CancelDialog.SetRentalNo(Rec."No.");

                    if CancelDialog.RunModal() <> Action::OK then
                        exit;

                    RentalManagement.CancelRental(Rec, CancelDialog.GetCancellationReason());
                    CurrPage.Update(false);
                end;
            }
        }

        area(Promoted)
        {
            group(Category_Process)
            {
                Caption = 'Process';

                actionref(StartRental_Promoted; StartRental)
                {
                }
                actionref(ProcessReturn_Promoted; ProcessReturn)
                {
                }
                actionref(CancelRental_Promoted; CancelRental)
                {
                }
            }
        }
    }

    var
        RentalEditable: Boolean;
        CanCancel: Boolean;

    trigger OnNewRecord(BelowxRec: Boolean)
    begin
        // Datum izposoje nastavimo že ob novem zapisu, da kontrola datumov velja od prvega vnosa
        Rec."Rental Date" := WorkDate();
    end;

    trigger OnAfterGetCurrRecord()
    begin
        RentalEditable := Rec.Status = Rec.Status::Open;
        CanCancel := Rec.Status in [Rec.Status::Open, Rec.Status::Active];
    end;
}