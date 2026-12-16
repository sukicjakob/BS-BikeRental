codeunit 50101 "Rental Event Subscribers"
{
    // Naročniki se sprožijo pri knjiženju in brisanju vsakega prodajnega naročila, tudi pri uporabnikih
    // brez permission seta izposoje. Zato imata naročnika inherentne pravice za branje in spreminjanje
    // Rental Header (InherentPermissions), ki veljajo ne glede na pravice uporabnika.
    Permissions = tabledata "Rental Header" = rm;

    [InherentPermissions(PermissionObjectType::TableData, Database::"Rental Header", 'rm')]
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", 'OnBeforePostSalesDoc', '', false, false)]
    local procedure CheckRentalStatusOnBeforePostSalesDoc(var SalesHeader: Record "Sales Header"; CommitIsSuppressed: Boolean; PreviewMode: Boolean; var HideProgressWindow: Boolean; var IsHandled: Boolean; var CalledBy: Integer)
    var
        RentalHeader: Record "Rental Header";
    begin
        if SalesHeader."Document Type" <> SalesHeader."Document Type"::Order then
            exit;

        RentalHeader.SetRange("Sales Order No.", SalesHeader."No.");
        if not RentalHeader.FindFirst() then
            exit;

        if RentalHeader.Status <> RentalHeader.Status::Returned then
            Error(RentalNotReturnedErr, SalesHeader."No.", RentalHeader."No.", RentalHeader.Status);
    end;

    [InherentPermissions(PermissionObjectType::TableData, Database::"Rental Header", 'rm')]
    [EventSubscriber(ObjectType::Table, Database::"Sales Header", 'OnAfterDeleteEvent', '', false, false)]
    local procedure ClearSalesOrderNoOnAfterDeleteSalesHeader(var Rec: Record "Sales Header"; RunTrigger: Boolean)
    var
        RentalHeader: Record "Rental Header";
        SalesInvoiceHeader: Record "Sales Invoice Header";
    begin
        if Rec.IsTemporary() then
            exit;

        if Rec."Document Type" <> Rec."Document Type"::Order then
            exit;

        RentalHeader.SetRange("Sales Order No.", Rec."No.");
        if not RentalHeader.FindFirst() then
            exit;

        // Naročilo je bilo knjiženo: povezava ostane kot zgodovinski podatek
        SalesInvoiceHeader.SetRange("Order No.", Rec."No.");
        if not SalesInvoiceHeader.IsEmpty() then
            exit;

        RentalHeader."Sales Order No." := '';
        RentalHeader.Modify();
    end;

    var
        RentalNotReturnedErr: Label 'Sales order %1 cannot be posted because rental %2 has status "%3". The rental must have status "Returned".', Comment = '%1 = Sales Order No., %2 = Rental No., %3 = Rental status';
}