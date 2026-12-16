# ZADNJI PREGLED – BSBikeRental

## PRIPRAVLJENO ZA PREDAJO

Pregled ni našel nobene blokirne težave.

---

## Kaj je bilo preverjeno

- **Prevod:** projekt sem prevedel z `alc.exe` (AL Language 18.1) in simboli iz `.alpackages`. Prevajalnik ne javi nobene napake. Edino opozorilo je AL1025 za `TestData/BicycleImportTest.xml`, ki ne vpliva na delovanje. Pregled ni spremenil nobene obstoječe datoteke.
- **Poslovna logika:** preverjeni so začetek izposoje, vračilo z izračunom dejanskih dni, preklic, korekcija, prodajno naročilo, izračun cen in popustov (cenik izposoje in prodajni ceniki BC), omejitev aktivnih izposoj ter zaklepanje. Ravnanje standardne tabele Sales Line pri Validate polj Description, Unit Price in Line Discount % sem preveril v njeni izvorni kodi iz simbolov. Znesek prodajnega naročila je enak znesku izposoje.
- **Pravice:** naročnika dogodkov za knjiženje in brisanje prodajnih naročil imata `InherentPermissions` nad tabelo Rental Header. Zato uporabnik s samo standardnimi prodajnimi pravicami lahko knjiži in briše naročila. To pokrije preizkus iz Naloge 7.4 in drži, kar o tem trdi README.
- **Poročilo:** Word postavitev je vezana na pravi XML del. Vsi stolpci v Word in RDLC postavitvi obstajajo v podatkih poročila.
- **Query, API in XMLport:** query se prikaže v iskalniku, ker ima nastavljen UsageCategory. Oba API-ja omogočata samo branje. Testna datoteka XMLporta da pričakovani povzetek: 3 uvožena in 3 preskočena kolesa.
- **Izvirna naloga:** vse zahteve so izpolnjene. Razlike glede na izvirnik (prodajno naročilo namesto računa, WorkDate namesto Today) so namerne in skladne z navodili v4.
- **Navodila v4 (.docx in .pdf):** opisujejo enako rešitev, kot je v kodi. Pri namigu za pravice v Nalogi 6.2 (PDF str. 22) sem preveril, da .docx in .pdf vsebujeta enako besedilo.
- **README in FAZA8:** nobena njuna trditev ni neresnična.
