# -*- coding: utf-8 -*-
# Stanja datotek za FAZO 1 vodnika. Vsako stanje je celotna vsebina datoteke po koraku.

APP_JSON = '''{
  "id": "VSTAVITE-SVOJ-GUID",
  "name": "BSBikeRental",
  "publisher": "Default Publisher",
  "version": "1.0.0.0",
  "brief": "Bicycle rental management for Business Central.",
  "description": "Manages bicycles, rental types, seasonal price lists and rentals, including start, return, cancellation and adjustment of rentals, sales order creation, analysis, reports, a read-only API and XML import of bicycles.",
  "privacyStatement": "",
  "EULA": "",
  "help": "",
  "url": "",
  "logo": "",
  "dependencies": [],
  "screenshots": [],
  "platform": "1.0.0.0",
  "application": "28.0.0.0",
  "idRanges": [
    {
      "from": 50100,
      "to": 50149
    }
  ],
  "resourceExposurePolicy": {
    "allowDebugging": true,
    "allowDownloadingSource": true,
    "includeSourceInSymbolFile": true
  },
  "runtime": "17.0",
  "features": [
    "NoImplicitWith",
    "TranslationFile"
  ],
  "supportedLocales": [
    "en-US"
  ]
}'''

GITIGNORE = '''# AL compiler output and downloaded symbols
*.app
.alpackages/
.snapshots/

# Local development environment state
.vscode/
Azure/

# Local assignment and learning-reference documents
Docs/'''

# ---------------------------------------------------------------- Rental Type
_RT_FIELDS = '''    fields
    {
        field(1; "Code"; Code[20])
        {
            Caption = 'Code';
            ToolTip = 'Specifies the code of the rental type.';
            NotBlank = true;
        }

        field(2; "Description"; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the rental type.';
        }

        field(3; "Daily Rate"; Decimal)
        {
            Caption = 'Daily Rate';
            ToolTip = 'Specifies the basic daily rate. It is used when no valid rental price list exists for the rental date.';
            MinValue = 0;
        }

        field(4; "Max Rental Days"; Integer)
        {
            Caption = 'Max Rental Days';
            ToolTip = 'Specifies the maximum number of days a bicycle of this type can be rented.';
            MinValue = 1;
            InitValue = 1;
        }
'''

_RT_DEPOSIT_PLAIN = '''
        field(5; "Requires Deposit"; Boolean)
        {
            Caption = 'Requires Deposit';
            ToolTip = 'Specifies whether a deposit is required for this rental type.';
        }

        field(6; "Deposit Amount"; Decimal)
        {
            Caption = 'Deposit Amount';
            ToolTip = 'Specifies the deposit amount. Enter the amount before you select Requires Deposit.';
            MinValue = 0;
        }
    }
'''

_RT_DEPOSIT_VALIDATE = '''
        field(5; "Requires Deposit"; Boolean)
        {
            Caption = 'Requires Deposit';
            ToolTip = 'Specifies whether a deposit is required for this rental type.';

            trigger OnValidate()
            begin
                if "Requires Deposit" then
                    Validate("Deposit Amount")
                else
                    "Deposit Amount" := 0;
            end;
        }

        field(6; "Deposit Amount"; Decimal)
        {
            Caption = 'Deposit Amount';
            ToolTip = 'Specifies the deposit amount. Enter the amount before you select Requires Deposit.';
            MinValue = 0;

            trigger OnValidate()
            begin
                if "Requires Deposit" and ("Deposit Amount" <= 0) then
                    Error(DepositAmountErr);
            end;
        }
    }
'''

_RT_KEYS = '''
    keys
    {
        key(PK; "Code")
        {
            Clustered = true;
        }
    }
'''

_RT_ONDELETE = '''
    trigger OnDelete()
    var
        Bicycle: Record Bicycle;
    begin
        Bicycle.SetRange("Rental Type Code", Code);
        if Bicycle.FindFirst() then
            Error(RentalTypeDeleteNotAllowedErr, Code, Bicycle."No.");
    end;
'''

_RT_VAR1 = '''
    var
        DepositAmountErr: Label 'Deposit Amount must be greater than 0 when a deposit is required. Enter the Deposit Amount before you select Requires Deposit.';
}'''

_RT_VAR2 = '''
    var
        DepositAmountErr: Label 'Deposit Amount must be greater than 0 when a deposit is required. Enter the Deposit Amount before you select Requires Deposit.';
        RentalTypeDeleteNotAllowedErr: Label 'Rental type %1 cannot be deleted because it is currently used by bicycle %2.', Comment = '%1 = Rental Type Code, %2 = Bicycle No.';
}'''

_RT_HEAD = '''table 50100 "Rental Type"
{
    Caption = 'Rental Type';
    DataClassification = CustomerContent;

'''

_RT_HEAD_LOOKUP = '''table 50100 "Rental Type"
{
    Caption = 'Rental Type';
    DataClassification = CustomerContent;
    LookupPageId = "Rental Type List";
    DrillDownPageId = "Rental Type List";

'''

RT_1 = _RT_HEAD + _RT_FIELDS + _RT_DEPOSIT_PLAIN + _RT_KEYS + '}'
RT_2 = _RT_HEAD + _RT_FIELDS + _RT_DEPOSIT_VALIDATE + _RT_KEYS + _RT_VAR1
RT_3 = _RT_HEAD + _RT_FIELDS + _RT_DEPOSIT_VALIDATE + _RT_KEYS + _RT_ONDELETE + _RT_VAR2
RT_4 = _RT_HEAD_LOOKUP + _RT_FIELDS + _RT_DEPOSIT_VALIDATE + _RT_KEYS + _RT_ONDELETE + _RT_VAR2

# ---------------------------------------------------------------- Bicycle Status
ENUM_STATUS = '''enum 50100 "Bicycle Status"
{
    Caption = 'Bicycle Status';

    value(0; "Available")
    {
        Caption = 'Available';
    }

    value(1; "Rented")
    {
        Caption = 'Rented';
    }

    value(2; "Maintenance")
    {
        Caption = 'Maintenance';
    }

    value(3; "Retired")
    {
        Caption = 'Retired';
    }
}'''

# ---------------------------------------------------------------- Bicycle
_B_HEAD = '''table 50101 "Bicycle"
{
    Caption = 'Bicycle';
    DataClassification = CustomerContent;
'''
_B_HEAD_LOOKUP = '''table 50101 "Bicycle"
{
    Caption = 'Bicycle';
    DataClassification = CustomerContent;
    LookupPageId = "Bicycle List";
    DrillDownPageId = "Bicycle List";
'''

_B_FIELDS_1 = '''    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';
            ToolTip = 'Specifies the number of the bicycle.';
            NotBlank = true;
        }

        field(2; "Rental Type Code"; Code[20])
        {
            Caption = 'Rental Type Code';
            ToolTip = 'Specifies the rental type of the bicycle.';
            NotBlank = true;
            TableRelation = "Rental Type".Code;

            trigger OnValidate()
            var
                RentalType: Record "Rental Type";
            begin
                if RentalType.Get("Rental Type Code") then
                    Description := RentalType.Description;
            end;
        }

        field(3; "Description"; Text[100])
        {
            Caption = 'Description';
            ToolTip = 'Specifies the description of the bicycle.';
        }

        field(4; "Status"; Enum "Bicycle Status")
        {
            Caption = 'Status';
            ToolTip = 'Specifies the status of the bicycle. The status Rented is set by the rental process and cannot be changed manually.';
            InitValue = Available;
'''

_B_STATUS_TRIGGER = '''
            trigger OnValidate()
            begin
                // Status Rented upravlja izključno proces izposoje
                if Status = xRec.Status then
                    exit;

                if (Status = Status::Rented) or (xRec.Status = xRec.Status::Rented) then
                    Error(StatusManagedByRentalErr, "No.");
            end;
'''

_B_FIELDS_2 = '''        }

        field(5; "Purchase Date"; Date)
        {
            Caption = 'Purchase Date';
            ToolTip = 'Specifies the date when the bicycle was purchased.';
        }

        field(6; "Purchase Price"; Decimal)
        {
            Caption = 'Purchase Price';
            ToolTip = 'Specifies the purchase price of the bicycle.';
            MinValue = 0;
        }

        field(7; "Current Location"; Text[100])
        {
            Caption = 'Current Location';
            ToolTip = 'Specifies where the bicycle is currently located.';
        }

        field(8; "Last Service Date"; Date)
        {
            Caption = 'Last Service Date';
            ToolTip = 'Specifies the date of the last service of the bicycle.';
        }
    }

    keys
    {
        key(PK; "No.")
        {
            Clustered = true;
        }
    }
'''

_B_TAIL = '''
    var
        StatusManagedByRentalErr: Label 'The status Rented of bicycle %1 is managed by the rental process and cannot be changed manually.', Comment = '%1 = Bicycle No.';

    trigger OnInsert()
    begin
        TestField("Rental Type Code");
    end;
}'''

B_1 = _B_HEAD + _B_FIELDS_1 + _B_FIELDS_2 + '}'
B_2 = _B_HEAD + _B_FIELDS_1 + _B_STATUS_TRIGGER + _B_FIELDS_2 + _B_TAIL
B_3 = _B_HEAD_LOOKUP + _B_FIELDS_1 + _B_STATUS_TRIGGER + _B_FIELDS_2 + _B_TAIL

# ---------------------------------------------------------------- Pages
RT_CARD = '''page 50101 "Rental Type Card"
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

                field(MaxRentalDays; Rec."Max Rental Days")
                {
                    ApplicationArea = All;
                }
            }

            group(DepositInfo)
            {
                Caption = 'Deposit Info';

                field(DepositAmount; Rec."Deposit Amount")
                {
                    ApplicationArea = All;
                }

                field(RequiresDeposit; Rec."Requires Deposit")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}'''

RT_LIST = '''page 50100 "Rental Type List"
{
    PageType = List;
    SourceTable = "Rental Type";
    CardPageId = "Rental Type Card";
    Caption = 'Rental Type List';
    ApplicationArea = All;
    UsageCategory = Lists;
    Editable = false;

    layout
    {
        area(Content)
        {
            repeater(RentalTypes)
            {
                field(Code; Rec."Code")
                {
                    ApplicationArea = All;
                }

                field(Description; Rec."Description")
                {
                    ApplicationArea = All;
                }

                field(DailyRate; Rec."Daily Rate")
                {
                    ApplicationArea = All;
                }

                field(RequiresDeposit; Rec."Requires Deposit")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}'''

B_CARD = '''page 50103 "Bicycle Card"
{
    PageType = Card;
    SourceTable = "Bicycle";
    Caption = 'Bicycle Card';
    ApplicationArea = All;
    DelayedInsert = true;

    layout
    {
        area(Content)
        {
            group(GeneralInfo)
            {
                Caption = 'General Info';

                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                }

                field("Rental Type Code"; Rec."Rental Type Code")
                {
                    ApplicationArea = All;
                    ShowMandatory = true;
                }

                field(Description; Rec.Description)
                {
                    ApplicationArea = All;
                }

                field(Status; Rec.Status)
                {
                    ApplicationArea = All;
                }
            }

            group(PurchaseInfo)
            {
                Caption = 'Purchase Info';

                field("Purchase Date"; Rec."Purchase Date")
                {
                    ApplicationArea = All;
                }

                field("Purchase Price"; Rec."Purchase Price")
                {
                    ApplicationArea = All;
                }
            }
            group(OtherInfo)
            {
                Caption = 'Other Info';

                field("Current Location"; Rec."Current Location")
                {
                    ApplicationArea = All;
                }

                field("Last Service Date"; Rec."Last Service Date")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}'''

B_LIST = '''page 50102 "Bicycle List"
{
    PageType = List;
    SourceTable = "Bicycle";
    CardPageId = "Bicycle Card";
    Caption = 'Bicycle List';
    ApplicationArea = All;
    UsageCategory = Lists;
    Editable = false;

    layout
    {
        area(Content)
        {
            repeater(Bicycles)
            {
                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                }
                field(Description; Rec."Description")
                {
                    ApplicationArea = All;
                }

                field("Rental Type Code"; Rec."Rental Type Code")
                {
                    ApplicationArea = All;
                }

                field(Status; Rec."Status")
                {
                    ApplicationArea = All;
                }

                field("Current Location"; Rec."Current Location")
                {
                    ApplicationArea = All;
                }
            }
        }
    }
}'''

PERMSET = '''permissionset 50100 "BS Bike Rental"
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
}'''

# poti
P_APP = 'app.json'
P_GIT = '.gitignore'
P_RT = 'src/Tables/BikeRental/RentalType.Table.al'
P_ENUM = 'src/Enums/BikeRental/BicycleStatus.Enum.al'
P_B = 'src/Tables/BikeRental/Bicycle.Table.al'
P_RT_CARD = 'src/Pages/BikeRental/RentalType/RentalTypeCard.Page.al'
P_RT_LIST = 'src/Pages/BikeRental/RentalType/RentalTypeList.Page.al'
P_B_CARD = 'src/Pages/Bicycle/BicycleCard.Page.al'
P_B_LIST = 'src/Pages/Bicycle/BicycleList.Page.al'
P_PERM = 'src/PermissionSets/BSBikeRental.PermissionSet.al'
