# BSBikeRental

AL razširitev za Microsoft Dynamics 365 Business Central, ki podpira proces izposoje koles. V rešitvi je implementiranih vseh 8 faz opisanih v [AL_PROGRAMIRANJE_NALOGA_dopolnjena.pdf](AL_PROGRAMIRANJE_NALOGA_dopolnjena.pdf).

## Okolje

Projekt je bil razvit in preizkušen z Business Central različico 28 in AL runtime 17.0. Ob koncu razvoja posamezne faze sem tudi testiral delovanje dodane kode. Ker imam na svojem računalniku nameščen Windows 11 Home, ki ne podpira Hyper-V virtualizacije in poganjanja Windows Docker Containerjev, sem si Docker v katerem sem poganjal Business Central postavil na Azure VM virtualnem Windows strežniku. Konfiguriral sem ga tako, da sem do Docker containerja lahko dostopal iz VSCode okolja na svojem lokalnem računalniku in normalno poganjal aplikacijo

Podatki, ki sem jih vnesel v Business Central niso del repozitorija. Za izdelavo prodajnega naročila mora v ciljnem podjetju obstajati storitveni artikel za obračun izposoje (npr. "RENTAL" z mersko enoto "DAY"). Artikel se nastavi na posameznem tipu izposoje (Rental Item No.) ali kot privzeti artikel na strani Rental Setup (Default Rental Item No.). Na Rental Setup je treba nastaviti tudi številsko serijo izposoj (Rental Nos.).

## Implementacija

- evidenca tipov izposoje in koles (status "Rented" upravlja izključno proces izposoje),
- ceniki z obdobji veljavnosti in kontrolo prekrivanja,
- izposoje z vrsticami, izračunom zneskov, omejitvijo aktivnih izposoj kupca in največjim številom dni izposoje,
- ponoven izračun cen na vrsticah ob spremembi kupca ali datuma izposoje,
- začetek izposoje, vračilo koles in spremembe statusov (z zaklepanjem zapisov pri sočasnem delu več uporabnikov),
- izdelava standardnega prodajnega naročila (cena in popust iz prodajnih cenikov BC, če ima tip izposoje nastavljen artikel); ob brisanju neknjiženega naročila se povezava na izposoji počisti,
- preklic izposoje z razlogom in korekcija dni po vračilu,
- razširitev kartice kupca,
- analiza aktivnih izposoj s Query objektom,
- poročilo izposoj po kupcih z Word in RDLC postavitvijo,
- API za branje podatkov o kolesih in izposojah,
- XMLport za uvoz koles s povzetkom uvoženih in preskočenih zapisov,
- permission set "BS Bike Rental" za dodelitev dostopa uporabnikom.

## Prevodi

Vsa besedila sporočil in napak so zapisana v Label-ih, napisi polj in objektov pa v Caption-ih. V `app.json` je vklopljena funkcija `TranslationFile`, zato se ob prevajanju generira datoteka `Translations/BSBikeRental.g.xlf`. Rešitev je tako pripravljena za prevod v slovenski jezik (sl-SI); datoteka `Translations/BSBikeRental.sl-SI.xlf` obstaja, vendar slovenski prevod v njej (še) ni izpolnjen.

Razmislek o nadaljnjem razvoju je predstavljen v [FAZA8.md](FAZA8.md).
