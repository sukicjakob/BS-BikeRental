permissionset 50100 "BS Bike Rental"
{
    Caption = 'Bike Rental - Full Access';
    Assignable = true;
    Permissions = tabledata Bicycle = RIMD,
        tabledata "Rental Type" = RIMD,
        table Bicycle = X,
        table "Rental Type" = X,
        page "Bicycle Card" = X,
        page "Bicycle List" = X,
        page "Rental Type Card" = X,
        page "Rental Type List" = X;
}