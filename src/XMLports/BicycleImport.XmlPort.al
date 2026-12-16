
xmlport 50100 "Bicycle Import"
{
    Caption = 'Bicycle Import';
    Direction = Import;
    Format = Xml;

    schema
    {
        textelement(Bicycles)
        {
            tableelement(BicycleRecord; Bicycle)
            {
                XmlName = 'Bicycle';

                fieldelement(No; BicycleRecord."No.")
                {
                    FieldValidate = No;
                }

                fieldelement(RentalType; BicycleRecord."Rental Type Code")
                {
                    FieldValidate = No;
                }

                fieldelement(Description; BicycleRecord.Description)
                {
                    MinOccurs = Zero;
                }

                trigger OnBeforeInsertRecord()
                var
                    BicycleRentalType: Record "Rental Type";
                begin
                    if not CanImportBicycle(BicycleRentalType) then begin
                        SkippedCount += 1;
                        currXMLport.Skip();
                        exit;
                    end;

                    if BicycleRecord.Description = '' then
                        BicycleRecord.Description := BicycleRentalType.Description;

                    BicycleRecord.Status := BicycleRecord.Status::Available;
                    ImportedCount += 1;
                end;
            }
        }
    }

    trigger OnPostXmlPort()
    begin
        if GuiAllowed() then
            Message(ImportSummaryMsg, ImportedCount, SkippedCount);
    end;

    // Kolo uvozimo samo, če ima številko, še ne obstaja in ima obstoječo vrsto kolesa
    local procedure CanImportBicycle(var BicycleRentalType: Record "Rental Type"): Boolean
    var
        ExistingBicycle: Record Bicycle;
    begin
        if BicycleRecord."No." = '' then
            exit(false);

        if ExistingBicycle.Get(BicycleRecord."No.") then
            exit(false);

        exit(BicycleRentalType.Get(BicycleRecord."Rental Type Code"));
    end;

    var
        ImportedCount: Integer;
        SkippedCount: Integer;
        ImportSummaryMsg: Label 'Import completed. Imported bicycles: %1. Skipped records: %2.', Comment = '%1 = Number of imported bicycles, %2 = Number of skipped records';
}