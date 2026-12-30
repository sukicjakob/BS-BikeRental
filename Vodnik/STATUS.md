# AL_VODNIK – stanje dela

Zadnja posodobitev: 30. 12. 2026 (gradnja kot novinec: FAZE 1 do 5 zgrajene in preverjene)

## Vir resnice od zdaj naprej

**Vir resnice je `Vodnik/AL_VODNIK.docx`, ki ga Jakob ureja ročno v Wordu** (končna ureditev, zaslonske slike). Orodja v `Vodnik/orodja/` se za ponovno gradnjo **ne uporabljajo več**: ponovna gradnja bi prepisala ročne spremembe. Ostajajo samo kot zapis, kako je vodnik nastal, in za morebitno preverjanje kode (glejte `orodja/README.md`). Ob ročnem urejanju PDF izvozite iz Worda (Datoteka → Izvozi → PDF) in pred tem posodobite kazalo (desni klik na kazalo → Update Field → Update entire table).

## Stanje faz

| Faza | Napisana | Korakov | Preverjena s prehodi | Zgrajena in preverjena pri Jakobu |
|---|---|---|---|---|
| UVOD | da | – | da | da (30. 12. 2026) |
| FAZA 1 – Osnovni podatki | da | 25 | da | da (30. 12. 2026) |
| FAZA 2 – Izposoja | da | 46 | da | da (30. 12. 2026) |
| FAZA 3 – Analitika | da | 21 | da | ne |
| FAZA 4 – Cenik | da | 31 | da | ne |
| FAZA 5 – Razširitve | da | 13 | da | ne |
| FAZA 6 – Fakturiranje | da | 38 | da | ne |
| FAZA 7 – Integracije | da | 21 | da | ne |
| FAZA 8 – Za razmislek | da (samo vprašanja iz naloge) | – | – | – |

Skupaj **195 korakov, 219 strani** (PDF iz Worda, po krogu 5), 126 blokov kode, 70 slik z napisom (oznake za slike, nekatere že s sliko) in kazalo slik.

## Izhodi

| Izhod | Pot |
|---|---|
| Vodnik (Word, vir resnice) | `Vodnik/AL_VODNIK.docx` |
| Vodnik (PDF, izvožen iz Worda) | `Vodnik/AL_VODNIK.pdf` |
| Stanje kode ob koncu faze | `Vodnik/koda_po_fazah/faza1/` … `faza7/` (`faza7` = referenčni `src/`) |
| Paket za novinca | `Vodnik/AL_VODNIK_paket.zip` (mapa `Vodnik` z DOCX, PDF in `koda_po_fazah/`) |
| Orodja (ne uporabljajo se več) | `Vodnik/orodja/` |

V `koda_po_fazah/fazaN/app.json` je namesto GUID-a besedilo `VSTAVITE-SVOJ-GUID`. Mape nimajo več `.gitignore` (Korak 1.0.4 je bil odstranjen v krogu 4). Datoteke so CRLF, brez praznih vrstic na začetku in koncu. Od FAZE 3 naprej vsebujejo tudi `src/Layouts/RentalReport.docx` in `.rdl` (bajtno enaki referenci).

## Kako je preverjeno (krog 2)

- **Prevajalnik:** `alc.exe` iz razširitve AL 18.1.2842859, simboli iz `.alpackages`. Vse mape `koda_po_fazah/faza1`–`faza7` se prevedejo brez napak in opozoril.
- **Trije prehodi od nič na končnem DOCX:** koda se iz `AL_VODNIK.docx` izlušči samodejno in se uporabi korak za korakom skozi vse faze. Dopolnitve se uporabijo z iskanjem sidra, postavitvi poročila pa se kopirata po navodilu iz Koraka 3.3.4. Po vsakem koraku se projekt prevede. Rezultat v vseh treh prehodih:
  - vseh 197 korakov brez napak;
  - stanje po vsaki fazi je identično `koda_po_fazah/fazaN` (0 razlik za faze 1–7);
  - stanje po FAZI 7 je enako `src/` (35 datotek). Datoteke `.al` se ujemajo po normalizaciji (CRLF → LF, brez praznih vrstic na začetku in koncu; nekatere datoteke v `src/` se začnejo s prazno vrstico), postavitvi sta bajtno enaki. `app.json` je enak razen `id`.
- Vsako fazo je pred tem posebej preveril še njen avtor s tremi prehodi iz stanja prejšnje faze.
- **PDF:** koda vseh 127 blokov v PDF je enaka kodi v DOCX. Kazalo je posodobljeno v Wordu. Postavitev je pregledana po straneh: noben blok se ne prelomi čez stran brez oznake. Edini blok, daljši od strani, je **Korak 1.2.2 `Bicycle.Table.al`** (str. 19 → 20, označen kot 2 dela). Orodje javi še en lažni alarm na str. 202: besedilo (ne koda) se prelomi pri vezaju v `TEST-BIKE-03`.
- **Ročne spremembe Jakoba** (naslovnica: VODNIK, AL VODNIK, Interno, Izdelal: Jakob Sukič; prazne vrstice pred naslovi) so prenesene v vir in so v končnem DOCX. Napake v kodi iz ročno urejenega DOCX (1.3.1, 1.3.4, 1.1.2) niso prenesene; koda FAZE 1 je enaka `koda_po_fazah/faza1`.
- V DOCX (vsi deli, tudi glave, noge in lastnosti) in PDF ni nikjer »v5« ali »dopolnjen…«.
- **Branje kot novinec** (dva bralca, FAZE 2–4 in 5–8). Popravljeno:
  - sidra so zdaj vedno z vsebinsko vrstico, ne samo z `var` ali `end;`;
  - nov element je rumen od začetka do zaključnega oklepaja;
  - prelomljeno nadaljevanje dolge vrstice je zamaknjeno globlje od začetka vrstice, uvod pa opozori tudi na imena v dvojnih narekovajih in komentarje;
  - vrstni red napak v preizkusu 2.7.3, BIKE-004 v 2.7.2, napaka brez serije v 2.4.1;
  - vrstni red datumov v 4.6.5, številka polja 9 v 4.4.2, ApplicationArea pri queryju (3.1.1).
- **Ni preverjeno v Business Centralu** (tu ni dostopa do okolja):
  - točna besedila standardnih napak BC (TestField, MinValue, napake API in manjkajočih pravic) so opisana po pomenu;
  - imena nekaterih elementov vmesnika (Post → Ship and Invoice, Find entries, Preview, polja na Sales Price Lists, okno za nalaganje datoteke, akcije na kartici uporabnika);
  - ali ima Rental Header na zahtevni strani poročila svoj zavihek (dataitem ima `DataItemTableView` s ključem in `RequestFilterFields`) – od tega je odvisen preizkus filtrov v 3.4.4;
  - ali prodajni cenik s popustom stranki 10000 res da 10 % (4.6.4) in ali BC dovoli knjiženje vrstice z negativno ceno (korekcija, 6.5.7);
  - stranka 20000 in oblika številk prodajnih naročil v Cronusu.
  Besedila iz Label-ov so citirana dobesedno.

## Krog 3: ureditev za predajo (18. 12. 2026)

DOCX je urejen neposredno (skripta na odstavkih, brez ponovne gradnje iz `orodja/`). Koda, naslovi, oznake slik, oblika korakov, naslovnica in »Keep with next« niso spremenjeni.

- **DODATNO:** vsi koraki so obvezni. Uvod to pove izrecno, oznaka DODATNO ostane samo kot informacija o razširitvi osnovne naloge. Stavki »po nalogi neobvezen …« v korakih so zamenjani z utemeljitvijo, zakaj je korak obvezen. Edina neizvedena razširitev (skupni znesek vseh izpisanih izposoj, 3.2) je navedena v uvodu in pod okvirjem 3.2, brez spodbude k samostojni izvedbi.
- **Namig:** vsi odstavki Namig so odstranjeni (15 v okvirjih, 2 v uvodu sta pretvorjena v navadni navodili). Vsebina namigov je že v razlagah korakov, manjkajoči del (zakaj je Deposit Amount pred Requires Deposit, čemu služi ključ cenika in ključ za štetje izposoj) je prenesen v »Zakaj«. Sklici »(namig iz naloge)« so preoblikovani.
- **Okvirji »Zahteve iz naloge«:** vseh 35 je skrajšanih na povzetek zahtev, brez »Uporabni nasveti«, »Razmislite«, »če ste naredili Nalogo 4.4« in postopkov, ki jih koraki izvedejo. Pokritost je preverjena s primerjavo izrazov: stari okvirji vsebujejo vse vrstice izvirne naloge, novi pa vse njene zahteve (implementacijska pravila, npr. OnValidate, OnNewRecord, triggerji Rental Line, TableRelation s pogojem, so ohranjena).
- **Uvod:** predviden čas je »uvajanje v prvih treh tednih zaposlitve«; »Kako brati vodnik« opisuje okvir kot povzetek zahtev in ima nov odstavek o paketu. Korak 3.3.4 se sklicuje na mapo, kamor je paket razširjen.
- **Paket:** `Vodnik/AL_VODNIK_paket.zip` = `Vodnik/AL_VODNIK.docx`, `Vodnik/AL_VODNIK.pdf`, `Vodnik/koda_po_fazah/faza1…7` (185 datotek, brez `orodja/` in `STATUS.md`). Ob vsaki spremembi DOCX/PDF ga je treba narediti znova.
- **Preverjeno:** kodni odstavki (3993) so po stilu, besedilu, runih, senčenju in keepNext enaki kot pred krogom; trije prehodi od nič na končnem DOCX: 197 korakov brez napak, faze 1–7 identične `koda_po_fazah`, rezultat enak `src/` (35 datotek, app.json razen id); PDF iz Worda (kazalo posodobljeno) ima 197 strani, 127 blokov enakih DOCX, 0 napak postavitve, en označen prelom (1.2.2), 38 praznin > 120 pt (uredi Jakob). V dokumentu ni »Namig«, »neobvezen korak«, »v5« ali »dopolnjen«.

## Krog 4: komentarji Eme Seražin (24. 12. 2026)

Osnova je Jakobova verzija s komentarji (`krog4/komentarji.docx`, z njegovimi ročnimi spremembami in slikami). Vse odločitve so v `krog4/odlocitve_komentarji.md`, skripte v `krog4/skripte/` (`uredi4.py` vnese vse spremembe, `mesta.py` opise mest, `dopolnitve.py` nov prikaz dopolnitev).

- **Mesto vstavljanja (glavni cilj):** vse dopolnitve so prikazane znova: nad vsakim delom so sive glave elementov (polje, trigger, procedura, akcija …), nov element je v celoti rumen (brez »zdrsnjenih« vrstic, npr. 2.6.3), »Kaj naredite« pri vseh 83 korakih z dopolnitvami z besedami pove, kam gre koda. Uvod: sive glave, vrstni red ni pomemben, Postopek s Ctrl+P / Ctrl+F, projekt se prevede šele po vseh rumenih vrsticah koraka.
- **Varščina (sprememba `src/`, Jakobova odločitev):** na kartici je Requires Deposit pred Deposit Amount, Deposit Amount je `Editable = Rec."Requires Deposit"`, kartica z označeno varščino brez zneska se ne zapre (OnQueryClosePage, nov Label), ob označitvi ni več preverjanja. `src/` se prevede brez napak in opozoril, `Translations/BSBikeRental.g.xlf` je osvežen. Vodnik: okvir 1.1, 1.1.2, 1.3.1, 1.4.1, okvir 1.5, preizkus 1.5.2. **SLIKA 1.5-a je treba posneti znova** (nova napaka ob zapiranju kartice).
- **Okolje:** sklic na navodila »Priprava razvojnega okolja – postopki« (BS-TP-001); 1.0.1 (pot `C:\Projects\…`, F1, brez točke Hello World), 1.0.4 (launch.json: ime containerja, breakOnError, okvir o napačnem imenu, objava s F5), 1.0.3 postopek za GUID. Bloka kode za launch.json ni: pokažeta ga Jakobovi sliki.
- **Prečrtano v Jakobovi verziji in odstranjeno:** razdelek o snippetih in tabela bližnjic v uvodu, Korak 1.0.4 (.gitignore, tudi iz `koda_po_fazah` in strukture projekta), Korak 1.5.1. Koraki 1.0.5 in 1.5.2–1.5.6 so preštevilčeni.
- **Bližnjice:** uvedene postopoma: FAZA 1 osnovne (v uvodu faze in ob prvi uporabi), FAZA 2 Ctrl+Space, FAZA 3 F12, FAZA 4 Ctrl+Shift+F, FAZA 5 Ctrl+. .
- **Ostalo:** paket se razširi zunaj mape projekta (zakaj), 1.1.1 postopek z New File, Ctrl+S, belim krogcem in okvirjem »Če se projekt ne prevede«, Preverjanje razloži Ctrl+Shift+B; v vseh Razlagah je del pred pomišljajem krepek; 2.1.11 razlaga vrstni red v `var`; delovni datum D je opredeljen v 2.5 in nastavljen po korakih v 2.5.3 (z okvirjem za vrnitev), sklici v 2.7 in 6.5. Nove oznake slik: 1.0-c, 1.0-d, 1.1-a, 2.5-d. Komentarji so odstranjeni.
- **Preverjeno:** trije prehodi od nič na končnem DOCX (`orodja/prehod.py` zdaj podpira samostojne sive glave): 195 korakov brez napak, faze 1–7 identične `koda_po_fazah`, rezultat enak `src/` (35 datotek, app.json razen id). PDF iz Worda (kazalo posodobljeno): 213 strani, 126 blokov enakih DOCX, 0 napak postavitve, 5 označenih prelomov blokov, 48 praznin > 120 pt (uredi Jakob). Jakobove slike in rdeči okvirji na njih so na mestu. Paket: 178 datotek.

## Krog 5: drugi krog komentarjev (29. 12. 2026)

Osnova je `AL_VODNIK.docx` po krogu 4 z Jakobovimi ročnimi spremembami. Vse odločitve so v `krog4/odlocitve_krog5.md`, primerjava z zeleno označenimi spremembami v `krog5/primerjava_krog5.docx/.pdf`.

- **Obarvanje kode:** pravilo »nova vrstica rumena, obstoječa siva, izbrisana rdeče prečrtana« je preverjeno in popravljeno v vseh blokih; dolgi bloki so razbiti z oznako »1. del od N« / »nadaljevanje« (8 prelomov, vključno s 6.4.14).
- **Imena:** imena iz Business Centrala (strani, polja, gumbi, vrednosti) so v »…«, imena iz kode v pisavi kode. Akcije v postopkih so »gumb«, s potjo v meniju (npr. gumb »Process« → »Start Rental«, »Report« → »Rental Report«).
- **Kje smo:** postopki povedo, na kateri strani se korak začne; dodan stavek o F5 in o posnetku zaslona (Win+Shift+S).
- **Datumi:** demo licenca dovoli samo datume od novembra do februarja, zato so vsi preizkusi v tem obdobju (ceniki AUTUMN 1.–30. 11. 2026, MTB-WINTER 1. 12. 2026–31. 1. 2027, FAZA 7 december 2026–februar 2027). Opozorila o tem so v uvodu in v korakih s tabelami.
- **Ceniki (4.5.3):** najprej vklop nove izkušnje prodajnih cen (Feature Management), nato dva prodajna cenika (»Bike rental 2026-2027« za vse stranke in »Rental discount 10000«) v dveh tabelah, preverjanje Sales Unit of Measure; v 4.6.4 okvir »Če Business Central javi, da cene ne najde«.
- **6.5.4:** dodana točka 8 (uspešna korekcija za BIKE-002), posledično popravljeni 6.5.5–6.5.8 in slike 6.5-c/d.
- **Napisi in kazalo slik:** pod vsako oznako za sliko je napis (slog Caption, »Slika N.N-x: …«), ki ostane, ko oznako zamenjate s sliko; Jakobovi sliki launch.json imata napisa 1.0-e in 1.0-f. Za kazalom vsebine je »Kazalo slik« (polje TOC \c, posodobi se z desnim klikom → Update Field).
- **Preverjeno:** trije prehodi od nič na končnem DOCX: 195 korakov brez napak, faze 1–7 identične `koda_po_fazah`, rezultat enak `src/`. PDF iz Worda: 219 strani, 126 blokov enakih DOCX, 0 napak postavitve. Koda in `koda_po_fazah` se v tem krogu nista spremenili.

## Odločitve

- Oblika koraka: **Kaj naredite / Zakaj / (Postopek) / Datoteka + Koda / Razlaga / Preverjanje**, pri preizkusih **Postopek / Pričakovan rezultat**. Koraki so `Korak F.N.K` (Heading 3, niso v kazalu).
- Vsaka naloga se začne s sivim okvirjem **Zahteve iz naloge** z jedrnatim povzetkom zahtev izvirne naloge (od kroga 3; prej dobesedno besedilo). V vodniku je naloga vedno »naloga« ali »izvirna naloga«, brez oznake različice.
- Koda: nova datoteka v celoti, dopolnitev samo s spremembami in sidrom (rumene nove, sive sidro, `…` izpust, rdeče prečrtane se zamenjajo). Sidro je enolično tudi brez praznih vrstic in zamikov ter ima pred in za spremembo vsebinsko vrstico.
- Postavitev blokov: vse vrstice bloka razen zadnje imajo v DOCX »Keep with next«, zato Word blok sam drži na eni strani. Oznaki »1. del od N« in »nadaljevanje« sta samo pri blokih, daljših od strani (samo 1.2.2). Posledica so ponekod večje praznine pred blokom (40 mest z več kot 120 pt).
- Prelomljena dolga vrstica: nadaljevanje je zamaknjeno 6 znakov globlje od začetka vrstice (viseči zamik po vrstici).
- Kodo novinec kopira iz DOCX ali jo pretipka, iz PDF ne (piše v uvodu).
- Stanja faz so izračunana nazaj iz `src/` (faza 7 = `src/`), vsaka faza je dodala natanko dele, ki ji pripadajo po izvirni nalogi. Kjer del potrebuje objekt iz kasnejše faze, je prestavljen (spodaj).
- DODATNO zahteve so izvedene vse, ki jih ima referenčna rešitev, in so v vodniku obvezne (oznaka DODATNO je samo informacija, da gre za razširitev osnovne naloge). DODATNO v 3.2 (skupni znesek vseh izpisanih izposoj) ni izvedena, ker je `src/` nima; vodnik to pove.
- Postavitvi poročila: prevajalnik ju ustvari sam ob prvi gradnji z lastnostmi postavitve (3.3.1), novinec ju oblikuje sam (3.3.2–3.3.3), nato ju zamenja z referenčnima iz `Vodnik/koda_po_fazah/faza3/src/Layouts/` (3.3.4). Word postavitev med prevajanjem ne sme biti odprta.
- Testni podatki se nadaljujejo čez faze: vrste CITY/MTB/ROAD in kolesa BIKE-001…005 iz FAZE 1, stranka 10000, serija RENT (RENT00001), ceniki CITY-AUTUMN/MTB-AUTUMN/ROAD-AUTUMN/MTB-WINTER, artikel RENT-CITY in prodajna cenika »Bike rental 2026-2027« in »Rental discount 10000«, artikel RENTAL (FAZA 6), testni uporabnik RENTALTEST (FAZA 7). Vsi datumi preizkusov so med novembrom in februarjem (omejitev demo licence, krog 5).
- FAZA 8 je samo razdelek »Za razmislek« z vprašanji iz izvirne naloge, brez odgovorov, korakov in kode. Vsebina `FAZA8.md` ni uporabljena; navodilo naloge za zapis v FAZA8.md/README je nadomeščeno z »zapišite in predstavite mentorju«.

## Odstopanja od izvirne naloge po fazah

**FAZA 1**
1. Nova Naloga 1.0 (projekt, app.json, simboli, prvo prevajanje).
2. Pravilo »vrste kolesa ni mogoče izbrisati, če jo uporablja kolo« je v Koraku 1.2.4.
3. Pravilo »kolesa ni mogoče izbrisati, če je na izposoji« je prestavljeno v Korak 2.1.14.
4. Permission set nastane v 1.3.7, prva objava v 1.3.8. Naloga 1.4 ima konkretne podatke, 1.5 je razdeljena na 6 korakov.

**FAZA 2**
1. Tabeli Rental Header in Rental Line nastajata postopoma (polja, nato kontrole ena za drugo); Total Amount v 2.1.12.
2. DODATNO ročne številke in AssistEdit v 2.2.7 (potrebuje kartico); LookupPageId/DrillDownPageId glave v 2.2.6.
3. StartRental v dveh korakih (2.3.1 glava, 2.3.2 vrstice).
4. Kontrola največjega števila aktivnih izposoj (2.3) je v FAZI 5.
5. DODATNO preklic vrnjene izposoje (2.6) je v Koraku 6.2.9, ker potrebuje polje Sales Order No.
6. Naloga 2.4 ima še preverjanje napake brez serije in DODATNO preizkus ročne številke; dodana Naloga 2.7 s preizkusi iz naloge po korakih.

**FAZA 3**
1. Filter `"Line Type" = const(Rental)` v queryju je v Koraku 6.4.5 (polje nastane v FAZI 6).
2. DODATNO skupni znesek vseh izpisanih izposoj ni izveden (referenčna rešitev ga nima).
3. Poročilo nastaja v 5 korakih, lastnosti postavitev šele v 3.3.1; postavitvi novinec najprej oblikuje sam, nato prevzame referenčni (3.3.4).
4. Permission set v dveh korakih (query, report). Testni podatki za tri nove stranke (30000/40000/50000), da stare izposoje ne motijo vsot.

**FAZA 4**
1. LookupPageId/DrillDownPageId cenika v 4.2.3, ko seznam obstaja; kontrola cenika pri brisanju vrste kolesa kot Korak 4.1.5.
2. Obvezni datumi s TestField v OnInsert/OnModify (ne NotBlank).
3. Naloga 4.3 po korakih: najprej dve preobremenjeni proceduri SetDailyRate brez spremembe obnašanja, nato cenik, nato ponoven izračun.
4. Naloga 4.4 (DODATNO) izvedena v celoti v 7 korakih; Process Return ostane brez spremembe (razloženo v 4.4.6). Naloga 4.5 je brez kode (BC nastavitve).
5. Predlagani podatki cenikov in prodajnih cenikov; preizkus 4.6 z datumi v novembru 2026 in februarju 2027 (demo licenca).

**FAZA 5**
1. Dodan Korak 5.2.2 (objava in pogled kartice stranke).
2. Naloga 5.3 po korakih: ključ, procedura z Label-i, klic ob vnosu stranke, klic v StartRental.
3. Permission set ostane nespremenjen (razširitve se v njem ne navajajo – okvir Pomembno).
4. Preizkus 5.4 v šestih korakih; na koncu stranka 10000 nima aktivnih izposoj.

**FAZA 6**
1. Privzeti artikel v Rental Setup se nastavi v 6.2.10, ko polje obstaja; Naloga 6.1 je brez kode.
2. DODATNO preklic vrnjene izposoje (iz 2.6) v 6.2.9; filter Line Type v queryju (iz 3.1) v 6.4.5.
3. AddRentalAdjustment, dialog in naročniki dogodkov so razdeljeni na več korakov.
4. Osnovna zahteva »korekcija samo, dokler ni naročila« je nadomeščena z DODATNO (korekcija na odprto naročilo), kot v referenčni rešitvi.
5. Naročnika OnBeforePostSalesDoc v vmesniku ni mogoče sprožiti (varovalka, razloženo v 6.2.7).

**FAZA 7**
1. Rental API v dveh korakih (stran, nato CalcFields); XMLport v treh korakih, akcija na seznamu za njim.
2. Testna datoteka XML (enaka `TestData/BicycleImportTest.xml`) na koncu Naloge 7.2, s tabelo pričakovanih izidov.
3. Naloga 7.4: celoten proces izvede testni uporabnik RENTALTEST s permission setom rešitve, preizkus brez permission seta je zadnji (7.4.5). Dodan preklic izposoje in opis razlik za SaaS.

**FAZA 8**
1. Samo vprašanja za razmislek iz izvirne naloge, brez odgovorov.

## Oznake za slike

| Oznaka | Opis | Korak |
|---|---|---|
| SLIKA 1.0-a | Raziskovalec v VS Code z novim projektom, ki ga je ustvaril AL: Go! | 1.0.1 |
| SLIKA 1.0-b | Raziskovalec v VS Code po prvem prevajanju: mape .alpackages, .vscode in Translations ter paket .app | 1.0.4 |
| SLIKA 1.0-c | izpis v oknu Output po uspešnem prevajanju (Success) in mapa .alpackages s simboli | 1.0.4 |
| SLIKA 1.0-d | Business Central v brskalniku po prvi objavi | 1.0.4 |
| SLIKA 1.0-e | Datoteka launch.json, kot jo ustvari AL: Go! (strežnik http://bcserver) (slika že vstavljena) | 1.0.4 |
| SLIKA 1.0-f | Datoteka launch.json z imenom containerja (http://BCSandbox) in container BCSandbox v Docker Desktop (slika že vstavljena) | 1.0.4 |
| SLIKA 1.1-a | zavihek neshranjene datoteke z belim krogcem | 1.1.1 |
| SLIKA 1.3-a | Iskalnik Business Central z zadetkom Rental Type List | 1.3.8 |
| SLIKA 1.3-b | Prazen seznam Rental Type List z gumbom New | 1.3.8 |
| SLIKA 1.4-a | Kartica Rental Type Card za vrsto MTB z vnesenim zneskom varščine | 1.4.1 |
| SLIKA 1.4-b | Seznam Rental Type List s tremi vnesenimi vrstami koles | 1.4.1 |
| SLIKA 1.4-c | Kartica Bicycle Card z odprtim seznamom za izbiro vrste kolesa | 1.4.2 |
| SLIKA 1.4-d | Seznam Bicycle List s petimi kolesi | 1.4.2 |
| SLIKA 1.5-a | Napaka ob zapiranju kartice z označeno varščino brez zneska | 1.5.2 |
| SLIKA 1.5-b | Napaka ob ročni nastavitvi statusa Rented na kartici kolesa | 1.5.4 |
| SLIKA 1.5-c | Napaka ob brisanju vrste kolesa, ki jo uporablja kolo | 1.5.5 |
| SLIKA 2.3-a | Prazna stran Rental Setup s poljem Rental Nos. v skupini Numbering | 2.3.5 |
| SLIKA 2.4-a | Stran No. Series z vrstico RENT in stran No. Series Lines z začetno številko RENT00001 | 2.4.2 |
| SLIKA 2.4-b | Stran Rental Setup z izbrano serijo RENT | 2.4.3 |
| SLIKA 2.4-c | Kartica Rental Card nove izposoje RENT00001 s statusom Open | 2.4.4 |
| SLIKA 2.5-a | Kartica izposoje z dvema vrsticama in Total Amount 120 | 2.5.1 |
| SLIKA 2.5-b | Kartica izposoje s statusom Active: polja in vrstice niso urejljivi, gumb Start Rental ni omogočen | 2.5.2 |
| SLIKA 2.5-c | Vrnjena izposoja: Actual Return Date, Rental Days 2 in Total Amount 80 | 2.5.3 |
| SLIKA 2.5-d | My Settings s poljem Work Date | 2.5.3 |
| SLIKA 2.6-a | Dialog Cancel Rental s številko izposoje in razlogom preklica | 2.6.5 |
| SLIKA 2.7-a | Napaka ob drugem dodajanju istega kolesa na izposojo | 2.7.2 |
| SLIKA 3.1-a | Iskalnik Business Central z zadetkom Active Rentals Analysis | 3.1.4 |
| SLIKA 3.1-b | Rezultat queryja Active Rentals Analysis | 3.1.4 |
| SLIKA 3.3-a | Raziskovalec v VS Code z mapo src/Layouts in datotekama RentalReport.docx in RentalReport.rdl | 3.3.1 |
| SLIKA 3.3-b | Word postavitev z odprtim XML Mapping Pane in ponavljajočimi sekcijami CustomerData, RentalHeader in RentalLine | 3.3.2 |
| SLIKA 3.3-c | RDLC postavitev v Report Builderju: tabela s skupinama CustomerNo in RentalNo ter vsoto v nogi skupine stranke | 3.3.3 |
| SLIKA 3.3-d | Zahtevna stran poročila Rental Report z zavihkoma Customer in Rental Header | 3.3.5 |
| SLIKA 3.3-e | Stran Report Layouts s postavitvama Word (privzeta) in RDLC za poročilo 50100 | 3.3.5 |
| SLIKA 3.4-a | Rezultat queryja z aktivnima izposojama strank A in B | 3.4.2 |
| SLIKA 3.4-b | Predogled poročila Rental Report z Word postavitvijo za stranki A in B | 3.4.3 |
| SLIKA 3.4-c | Predogled poročila Rental Report z RDLC postavitvijo | 3.4.5 |
| SLIKA 4.2-a | Kartica Rental Price Card z označenimi obveznimi polji | 4.2.5 |
| SLIKA 4.2-b | Seznam Rental Price List s štirimi ceniki | 4.2.5 |
| SLIKA 4.5-a | Kartica artikla RENT-CITY s Type = Service, Base Unit of Measure = DAY in knjižnima skupinama | 4.5.2 |
| SLIKA 4.5-b | Prodajni cenik Bike rental 2026-2027 z dvema vrsticama za RENT-CITY in statusom Active | 4.5.3 |
| SLIKA 4.5-c | Kartica Rental Type Card za vrsto CITY z izpolnjenim poljem Rental Item No. | 4.5.4 |
| SLIKA 4.6-a | Napaka ob shranjevanju cenika s prekrivajočim se obdobjem | 4.6.1 |
| SLIKA 4.6-b | Kartica izposoje z vrsticama MTB in ROAD po spremembi Rental Date na novembrski datum | 4.6.2 |
| SLIKA 4.6-c | Vrstica izposoje za kolo CITY s ceno in popustom iz prodajnega cenika | 4.6.4 |
| SLIKA 4.6-d | Vrnjena izposoja z ponovno izračunano ceno vrstice CITY in nespremenjeno ceno vrstice MTB | 4.6.5 |
| SLIKA 5.2-a | Kartica stranke s skupino Rental Information na koncu kartice | 5.2.2 |
| SLIKA 5.4-a | Skupina Rental Information na kartici stranke 10000 z odprto izbiro Preferred Rental Type | 5.4.1 |
| SLIKA 5.4-b | Napaka ob vnosu stranke z Max Active Rentals = 0 na izposojo | 5.4.2 |
| SLIKA 5.4-c | Napaka ob gumbu Start Rental, ko je stranka dosegla največje število aktivnih izposoj | 5.4.4 |
| SLIKA 5.4-d | Rental List s filtrom na stranko 10000: izposoje s statusi Returned, Cancelled in Active | 5.4.6 |
| SLIKA 6.1-a | Kartica artikla RENTAL: Type Service, Base Unit of Measure DAY in knjižni skupini na zavihku Costs & Posting | 6.1.1 |
| SLIKA 6.1-b | General Posting Setup z vrstico za knjižno skupino stranke in artikla RENTAL ter izpolnjenim Sales Account | 6.1.2 |
| SLIKA 6.2-a | Stran Rental Setup z zavihkom Items in izbranim artiklom RENTAL v polju Default Rental Item No. | 6.2.10 |
| SLIKA 6.3-a | Prodajno naročilo, ustvarjeno iz izposoje: glava z Your Reference in vrstici z opisom koles, količino, ceno in popustom | 6.3.2 |
| SLIKA 6.3-b | Find entries za knjižen prodajni račun: knjižbe kupca (Cust. Ledger Entry) in glavne knjige (G/L Entry) | 6.3.3 |
| SLIKA 6.4-a | Dialog Add Rental Adjustment s privzetim številom dni 1 | 6.4.15 |
| SLIKA 6.4-b | Lookup stran Select Rental Bicycle s kolesi izposoje | 6.4.15 |
| SLIKA 6.5-a | Kartica izposoje B s skupino Invoicing in izpolnjenim Sales Order No.; gumba Create Sales Order in Cancel Rental nista omogočena | 6.5.2 |
| SLIKA 6.5-b | Napaka ob korekciji z več dnevi, kot jih ima originalna vrstica | 6.5.4 |
| SLIKA 6.5-c | Vrstice izposoje B z dvema vrsticama tipa Adjustment, negativno dnevno ceno in razlogom v opisu | 6.5.4 |
| SLIKA 6.5-d | Poročilo Rental Report s tremi vrsticami korekcij pri izposoji B | 6.5.8 |
| SLIKA 7.2-a | Seznam Bicycle List z gumbom Import Bicycles v meniju Process | 7.2.5 |
| SLIKA 7.3-a | Postman: nova zahteva GET z izbrano prijavo Basic Auth na zavihku Authorization | 7.3.1 |
| SLIKA 7.3-b | Postman: odgovor zahteve …/api/v2.0/companies z označenim id podjetja Cronus | 7.3.2 |
| SLIKA 7.3-c | Postman: odgovor zahteve …/bicycles s seznamom koles v obliki JSON | 7.3.3 |
| SLIKA 7.3-d | Postman: odgovor zahteve POST na …/bicycles s statusom napake in objektom error | 7.3.4 |
| SLIKA 7.4-a | Okno za nalaganje datoteke ob zagonu uvoza Import Bicycles | 7.4.1 |
| SLIKA 7.4-b | Sporočilo s povzetkom uvoza: Imported bicycles: 3, Skipped records: 3 | 7.4.1 |
| SLIKA 7.4-c | Kartica uporabnika RENTALTEST z dodeljenima permission setoma BS BIKE RENTAL in D365 BUS FULL ACCESS | 7.4.2 |
| SLIKA 7.4-d | Postman: odgovor zahteve …/rentals za novo izposojo s statusom Returned in zneskom totalAmount | 7.4.4 |

Oznake so v dokumentu rdeče, črtkano obrobljene, oblike `[SLIKA N.N-x: opis]`, pod vsako je napis »Slika N.N-x: opis«. Jakob oznako zamenja s sliko, napis ostane.

## Naslednji korak: gradnja »kot novinec« (dogovor 30. 12. 2026)

Krog 5 je zadnji krog urejanja; `AL_VODNIK.docx` velja za končno verzijo. Naslednji korak je preizkus v novem chatu:

- Claude gradi aplikacijo **izključno po `Vodnik/AL_VODNIK.docx`**, korak za korakom, kot novinec: kodo vpiše natanko tako, kot piše, nič iz `src/`, `koda_po_fazah/` ali spomina. Kar ni jasno ali se ne prevede, je napaka vodnika.
- **Kodo izvede Claude** (datoteke, prevajanje, objava). **V BC klika Jakob v FAZAH 1–3, 5 in 7**, strogo po besedilu vodnika, in sporoči, kaj ni jasno ali se ne zgodi tako, kot piše. **V FAZAH 4 in 6 klika Claude** (vgrajeni brskalnik, Jakob se prijavi), ker je tam največ novega besedila iz kroga 5. Posnetke zaslona dela Jakob. To je zadnji pregled vodnika (dogovor 30. 12. 2026).
- Prevajanje in objava: PowerShell z BcContainerHelper (`Compile-AppInBcContainer`, `Publish-BcContainerApp`), enakovredno Ctrl+Shift+B / F5. Koraki, vezani na sam VS Code (AL: Go!, F1, Problems, Ctrl+Space), se preverijo vsebinsko; za te in za posnetke VS Code pokliče Jakoba.
- BC: `http://BCNovinec/BC/`. Ko klika Jakob, Claude pri vsakem koraku navede, katere točke izvesti, in čaka na rezultat.
- Mapa za gradnjo: **nova, prazna mapa** (predlog `C:\Users\jakob.sukic\Projects\BS_BikeRental-Novinec`). Mape `Projects\BS_BikeRental-Vodnik` se ne dotikamo.
- Container: `BCNovinec` (BC 28, lokalni Docker Desktop, brez BSBikeRental), ustvarjen 30. 12. 2026.
- DOCX ureja naenkrat samo eden: Jakob vstavlja slike, Claude popravke besedila zbira in jih vnese, ko Jakob DOCX zapre. Od 30. 12. 2026 Claude vstavlja tudi slike (posname jih Jakob), popravkov pa ne označuje več, ker gre za zadnjo verzijo. Na koncu PDF, ZIP in STATUS.
- **Že vstavljene slike** (po krogu 5 vsaj 1.0-a/b/c/e/f, 1.1-a, 1.5-a, 2.5-a, 2.5-b; Jakob jih morda doda še): ob njih se gradnja ne ustavi za nov posnetek. Claude sliko pogleda (izvleče iz DOCX) in preveri, ali se ujema z napisom in s tem, kar v tem koraku dejansko vidimo (imena, vrednosti, gumbi po krogu 5). Novo sliko zahteva samo, če se ne ujema.
- Kontrolni seznam kroga 5 (`krog5/kontrolni_seznam_krog5.docx`) se s tem preveri sproti; točke BC so v FAZAH 4 in 6.

### Potek gradnje (30. 12. 2026)

- UVOD, FAZA 1 in FAZA 2: koda zgrajena po vodniku, po vsakem koraku se prevede brez napak in opozoril, enaka `koda_po_fazah/faza2`. Preizkusi v BC so uspeli, popravki in slike so vneseni v DOCX. PDF in ZIP še nista posodobljena (na koncu).
- FAZA 3: preizkusi v BC so uspeli, popravki in slike so vneseni v DOCX; po popravku presledkov v Word postavitvi je posnet nov 3.4-b. FAZA 4: zgrajena in v celoti preizkušena v BC. Najdena je napaka v kodi (prodajna cena se je iskala po delovnem datumu namesto po »Rental Date«, vrstica 41 v napake_vodnika.md), popravljena v projektu Novinec, `src/`, `koda_po_fazah/faza4` do `faza7` in v DOCX (z Jakobovim dovoljenjem). Popravki in slike FAZE 4 so v AL_VODNIK.docx. FAZA 5: zgrajena in v celoti preizkušena v BC, brez napak v kodi; trije manjši popravki in pet slik so v AL_VODNIK.docx. Naslednja je FAZA 6, ki se začne šele, ko Jakob to potrdi. Ročno oblikovanje postavitev poročila (Koraka 3.3.2 in 3.3.3) po Jakobovi odločitvi ni preizkušeno; uporabljeni sta referenčni postavitvi iz Koraka 3.3.4.
- Napake vodnika in njihovo stanje: `gradnja_novinec/napake_vodnika.md`. Posnetki: `gradnja_novinec/slike/`. Prejšnje različice DOCX: `gradnja_novinec/varnostne_kopije/`.
- Odprto: meni »Process« je odstranjen iz besedila FAZ 2–5 (gumbi na kartici izposoje so neposredno v vrstici); v FAZAH 6 in 7 ter na seznamu Bicycle List ga je treba še preveriti.

## Naslednji koraki

- Jakob vodnik ročno uredi v Wordu in vstavi slike; po njem zgradi aplikacijo v ločenem repozitoriju in containerju. Kar se ne prevede ali ni jasno, se popravi neposredno v `AL_VODNIK.docx`.
- Preveriti v BC zgoraj naštete točke (standardna sporočila, zavihek Rental Header na zahtevni strani, prodajni cenik s popustom, knjiženje negativne vrstice).
