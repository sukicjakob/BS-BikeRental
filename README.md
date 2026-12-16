# BSBikeRental

AL razširitev za Microsoft Dynamics 365 Business Central, ki podpira proces izposoje koles. V rešitvi je implementiranih vseh 8 faz opisanih v [AL_PROGRAMIRANJE_NALOGA_dopolnjena_v5.pdf](AL_PROGRAMIRANJE_NALOGA_dopolnjena_v5.pdf).

## Okolje

Aplikacija zahteva najmanj Business Central različico 28 (`application` 28.0, AL runtime 17.0). Prevedena in preizkušena je bila v razvojnem okolju, iz katerega so preneseni simboli v `.alpackages` (Base Application 29.1). Ob koncu razvoja posamezne faze sem tudi testiral delovanje dodane kode. Ker imam na svojem računalniku nameščen Windows 11 Home, ki ne podpira Hyper-V virtualizacije in poganjanja Windows Docker Containerjev, sem si Docker v katerem sem poganjal Business Central postavil na Azure VM virtualnem Windows strežniku. Konfiguriral sem ga tako, da sem do Docker containerja lahko dostopal iz VSCode okolja na svojem lokalnem računalniku in normalno poganjal aplikacijo

Podatki, ki sem jih vnesel v Business Central niso del repozitorija. Za izdelavo prodajnega naročila mora v ciljnem podjetju obstajati storitveni artikel za obračun izposoje (npr. "RENTAL" z mersko enoto "DAY"). Artikel se nastavi na posameznem tipu izposoje (Rental Item No.) ali kot privzeti artikel na strani Rental Setup (Default Rental Item No.). Na Rental Setup je treba nastaviti tudi številsko serijo izposoj (Rental Nos.).

Testna datoteka za uvoz koles z veljavnimi in neveljavnimi zapisi je [TestData/BicycleImportTest.xml](TestData/BicycleImportTest.xml). Pričakovan povzetek uvoza: 3 uvožena kolesa, 3 preskočeni zapisi. Kolo TEST-BIKE-04 v datoteki nima opisa, zato dobi opis vrste kolesa CITY.

## Implementacija

- evidenca tipov izposoje in koles (status "Rented" upravlja izključno proces izposoje),
- ceniki z obdobji veljavnosti in kontrolo prekrivanja,
- izposoje z vrsticami, izračunom zneskov, omejitvijo aktivnih izposoj kupca in največjim številom dni izposoje (datum izposoje se na delovni datum nastavi že ob odprtju nove izposoje, število dni na novi vrstici pa se predlaga iz datuma izposoje in predvidenega datuma vračila, sicer je 1),
- ponoven izračun cen na vrsticah ob spremembi kupca ali datuma izposoje,
- začetek izposoje (ne pred datumom izposoje), vračilo koles in spremembe statusov (z zaklepanjem zapisov pri sočasnem delu več uporabnikov),
- izdelava standardnega prodajnega naročila (cena in popust iz prodajnih cenikov BC, če ima tip izposoje nastavljen artikel); ob brisanju neknjiženega naročila se povezava na izposoji počisti,
- preklic izposoje z razlogom in korekcija dni po vračilu,
- razširitev kartice kupca,
- analiza aktivnih izposoj s Query objektom,
- poročilo izposoj po kupcih z Word in RDLC postavitvijo,
- API za branje podatkov o kolesih in izposojah,
- XMLport za uvoz koles s povzetkom uvoženih in preskočenih zapisov,
- permission set "BS Bike Rental" za dodelitev dostopa uporabnikom; naročnika dogodkov imata inherentne pravice (InherentPermissions) nad tabelo Rental Header, zato knjiženje in brisanje prodajnih naročil deluje tudi za uporabnike brez tega permission seta.

## Prevodi

Vsa besedila sporočil in napak so zapisana v Label-ih, napisi polj in objektov pa v Caption-ih. V `app.json` je vklopljena funkcija `TranslationFile`, zato se ob prevajanju generira datoteka `Translations/BSBikeRental.g.xlf`. Skladno z navodili je rešitev s tem pripravljena za prevod v prihodnosti (npr. v slovenski jezik); sam prevod ni del naloge, zato je datoteka `Translations/BSBikeRental.sl-SI.xlf` pripravljena, a še neizpolnjena, jezik `sl-SI` pa zato (še) ni naveden med `supportedLocales` v `app.json`. Besedila v postavitvah poročila (naslov, glave stolpcev) so po navodilih (Naloga 3.3) vpisana neposredno v Word in RDLC postavitev, v obeh enako v slovenščini.

Razmislek o nadaljnjem razvoju je predstavljen v [FAZA8.md](FAZA8.md).
