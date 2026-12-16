

report 50100 "Rental Report"
{
    Caption = 'Rental Report';
    ApplicationArea = All;
    UsageCategory = ReportsAndAnalysis;
    DefaultLayout = Word;
    WordLayout = 'src/Layouts/RentalReport.docx';
    RDLCLayout = 'src/Layouts/RentalReport.rdl';

    dataset
    {
        dataitem(CustomerData; "Customer")
        {
            PrintOnlyIfDetail = true;
            RequestFilterFields = "No.";

            column(ReportCompanyName; CompanyName())
            {
            }

            column(PrintDate; Format(Today(), 0, '<Day,2>.<Month,2>.<Year4>'))
            {
            }

            column(CustomerNo; "No.")
            {
            }

            column(CustomerName; Name)
            {
            }

            column(CustomerTotalAmount; CustomerTotal)
            {
            }

            dataitem(RentalHeader; "Rental Header")
            {
                DataItemLink = "Customer No." = field("No.");
                DataItemTableView = sorting("No.") where(Status = filter(Active | Returned));
                RequestFilterFields = "No.", Status, "Rental Date";
                PrintOnlyIfDetail = true;

                column(RentalNo; "No.")
                {
                    Caption = 'Rental No.';
                }

                column(RentalStatus; Status)
                {
                }

                column(RentalDate; Format("Rental Date", 0, '<Day,2>.<Month,2>.<Year4>'))
                {
                }

                column(ExpectedReturnDate; Format("Expected Return Date", 0, '<Day,2>.<Month,2>.<Year4>'))
                {
                }

                column(ActualReturnDate; Format("Actual Return Date", 0, '<Day,2>.<Month,2>.<Year4>'))
                {
                }

                dataitem(RentalLine; "Rental Line")
                {
                    DataItemLink = "Rental No." = field("No.");

                    column(BicycleNo; "Bicycle No.")
                    {
                    }

                    column(BicycleDescription; "Description")
                    {
                    }

                    column(RentalDays; "Rental Days")
                    {
                    }

                    column(DailyRate; "Daily Rate")
                    {
                    }

                    column(LineAmount; "Line Amount")
                    {
                    }
                }
            }

            trigger OnPreDataItem()
            begin
                // Filtre z request page (zavihek Rental Header) prepišemo samo enkrat, preden se dodajo povezave.
                // Statusni filter (enak kot v DataItemTableView) nastavimo v ločeni skupini filtrov, da ne prepiše
                // uporabnikovega filtra na statusu. Tako skupni znesek ustreza izpisanim izposojam.
                RentalHeaderForTotal.CopyFilters(RentalHeader);
                RentalHeaderForTotal.FilterGroup(10);
                RentalHeaderForTotal.SetFilter(Status, '%1|%2', RentalHeaderForTotal.Status::Active, RentalHeaderForTotal.Status::Returned);
                RentalHeaderForTotal.FilterGroup(0);
                RentalHeaderForTotal.SetAutoCalcFields("Total Amount");
            end;

            trigger OnAfterGetRecord()
            begin
                Clear(CustomerTotal);

                RentalHeaderForTotal.SetRange("Customer No.", "No.");
                if RentalHeaderForTotal.FindSet() then
                    repeat
                        CustomerTotal += RentalHeaderForTotal."Total Amount";
                    until RentalHeaderForTotal.Next() = 0;
            end;
        }
    }
    var
        RentalHeaderForTotal: Record "Rental Header";
        CustomerTotal: Decimal;
}
