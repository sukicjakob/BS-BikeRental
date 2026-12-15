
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
                    RentalTypeRecord: Record "Rental Type";
                    ExistingBicycle: Record "Bicycle";
                begin
                    if BicycleRecord."No." = '' then begin
                        SkippedCount += 1;
                        currXMLport.Skip();
                        exit;
                    end;

                    if ExistingBicycle.Get(BicycleRecord."No.") then begin
                        SkippedCount += 1;
                        currXMLport.Skip();
                        exit;
                    end;

                    if not RentalTypeRecord.Get(BicycleRecord."Rental Type Code") then begin
                        SkippedCount += 1;
                        currXMLport.Skip();
                        exit;
                    end;

                    if BicycleRecord.Description = '' then
                        BicycleRecord.Description := RentalTypeRecord.Description;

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

    var
        ImportedCount: Integer;
        SkippedCount: Integer;
        ImportSummaryMsg: Label 'Import completed. Imported bicycles: %1. Skipped records: %2.', Comment = '%1 = Number of imported bicycles, %2 = Number of skipped records';
}