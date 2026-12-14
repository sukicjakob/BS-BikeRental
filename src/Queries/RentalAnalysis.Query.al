query 50100 "Rental Analysis"
{
    Caption = 'Rental Analysis';
    QueryType = Normal;
    UsageCategory = ReportsAndAnalysis;
    OrderBy = descending(TotalAmount);

    elements
    {
        dataitem(CustomerData; Customer)
        {
            column(CustomerNo; "No.")
            {
                Caption = 'Customer No.';
            }
            column(CustomerName; Name)
            {
                Caption = 'Customer Name';
            }

            dataitem(RentalHeader; "Rental Header")
            {
                DataItemLink = "Customer No." = CustomerData."No.";
                DataItemTableFilter = Status = filter(Active | Returned);
                SqlJoinType = InnerJoin;

                dataitem(RentalLine; "Rental Line")
                {
                    DataItemLink = "Rental No." = RentalHeader."No.";
                    SqlJoinType = InnerJoin;

                    column(NoOfRentedBikes)
                    {
                        Caption = 'No. of Rented Bikes';
                        Method = Count;
                    }
                    column(TotalRentalDays; "Rental Days")
                    {
                        Caption = 'Total Rental Days';
                        Method = Sum;
                    }
                    column(TotalAmount; "Line Amount")
                    {
                        Caption = 'Total Amount';
                        Method = Sum;
                    }
                }
            }
        }
    }
}