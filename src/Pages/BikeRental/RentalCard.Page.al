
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

            group(Invoicing)
            {
                Caption = 'Invoicing';

                field("Sales Order No."; Rec."Sales Order No.")
                {
                    ApplicationArea = All;

                    trigger OnDrillDown()
                    var
                        SalesHeader: Record "Sales Header";
                    begin
                        if SalesHeader.Get(SalesHeader."Document Type"::Order, Rec."Sales Order No.") then
                            Page.Run(Page::"Sales Order", SalesHeader);
                    end;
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

            action(CreateSalesOrder)
            {
                Caption = 'Create Sales Order';
                Enabled = (Rec.Status = Rec.Status::Returned) and (Rec."Sales Order No." = '');
                ApplicationArea = All;
                Image = Order;
                ToolTip = 'Create a sales order for the returned rental.';

                trigger OnAction()
                var
                    SalesHeader: Record "Sales Header";
                    RentalManagement: Codeunit "Rental Management";
                begin
                    RentalManagement.CreateSalesOrder(Rec, SalesHeader);
                    CurrPage.Update(false);
                    Page.Run(Page::"Sales Order", SalesHeader);
                end;
            }

            action(AddAdjustment)
            {
                Caption = 'Add Adjustment';
                ApplicationArea = All;
                Image = EditAdjustments;
                Enabled = Rec.Status = Rec.Status::Returned;
                ToolTip = 'Adds a negative rental adjustment and updates an existing open sales order.';

                trigger OnAction()
                var
                    RentalManagement: Codeunit "Rental Management";
                    AdjustmentDialog: Page "Rental Adjustment Dialog";
                begin
                    AdjustmentDialog.SetRentalNo(Rec."No.");

                    if AdjustmentDialog.RunModal() = Action::OK then begin
                        RentalManagement.AddRentalAdjustment(Rec, AdjustmentDialog.GetBicycleNo(), AdjustmentDialog.GetAdjustmentDays(), AdjustmentDialog.GetReason());
                        CurrPage.Update(false);
                    end;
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
                actionref(CreateSalesOrder_Promoted; CreateSalesOrder)
                {
                }
                actionref(AddAdjustment_Promoted; AddAdjustment)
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
        CanCancel := (Rec.Status in [Rec.Status::Open, Rec.Status::Active]) or ((Rec.Status = Rec.Status::Returned) and (Rec."Sales Order No." = ''));
    end;
}
