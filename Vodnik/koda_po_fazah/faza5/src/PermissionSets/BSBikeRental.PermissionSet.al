permissionset 50100 "BS Bike Rental"
{
    Caption = 'Bike Rental - Full Access';
    Assignable = true;
    Permissions = tabledata Bicycle = RIMD,
        tabledata "Rental Header" = RIMD,
        tabledata "Rental Line" = RIMD,
        tabledata "Rental Price List" = RIMD,
        tabledata "Rental Setup" = RIMD,
        tabledata "Rental Type" = RIMD,
        table Bicycle = X,
        table "Rental Header" = X,
        table "Rental Line" = X,
        table "Rental Price List" = X,
        table "Rental Setup" = X,
        table "Rental Type" = X,
        report "Rental Report" = X,
        codeunit "Rental Management" = X,
        codeunit "Rental Price Calculation" = X,
        page "Bicycle Card" = X,
        page "Bicycle List" = X,
        page "Rental Cancel Dialog" = X,
        page "Rental Card" = X,
        page "Rental Line Subpage" = X,
        page "Rental List" = X,
        page "Rental Price Card" = X,
        page "Rental Price List" = X,
        page "Rental Setup" = X,
        page "Rental Type Card" = X,
        page "Rental Type List" = X,
        query "Rental Analysis" = X;
}