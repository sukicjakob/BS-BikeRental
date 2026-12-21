# Orodja za AL_VODNIK (arhiv)

**Orodja se za gradnjo vodnika ne uporabljajo več.** Od 18. 12. 2026 je vir resnice `../AL_VODNIK.docx`, ki ga Jakob ureja ročno v Wordu.
Ponovna gradnja z `build.py` ali `gradi.py` bi ročne spremembe (slike, urejanje) prepisala. Orodja ostajajo kot zapis, kako je vodnik nastal,
in za preverjanje kode iz ročno urejenega DOCX (`prehod.py`, `primerjava_faza.py`, `primerjava.py` samo berejo DOCX).

## Vsebina

| Datoteka | Kaj vsebuje |
|---|---|
| `content.py` | naslovnica, kazalo, UVOD in FAZA 1; na koncu kliče `faza2.py` … `faza8.py` |
| `faza2.py` … `faza8.py` | besedilo faz (`faza(g)`), koda korakov se izračuna iz `faze.py` |
| `faze.py` | stanje vseh datotek ob koncu faz 1–7, izračunano nazaj iz `src/` (`STANJE[n]`), razred `Koda` (blok dopolnitve iz trenutnega stanja, `konec()` preveri stanje faze), `zapisi_fazo(n, mapa)` |
| `faza1_code.py`, `faza2_code.py` | vmesna stanja datotek FAZ 1 in 2 |
| `docbuilder.py` | zapis v DOCX: naslovi, okvirji, bloki kode (sidro, keep with next, deli samo pri blokih, daljših od strani) |
| `build.py` | sestavi DOCX iz predloge naloge (naslovnica s podatki iz `COVER`) |

## Ukazi (samo za preverjanje ali zgodovino)

| Ukaz | Kaj naredi |
|---|---|
| `python -X utf8 prehod.py <docx> <prazna mapa> [--start <mapa faze>]` | zgradi projekt samo iz besedila DOCX, korak za korakom, in ga po vsakem koraku prevede z `alc`; ob koncu vsake faze naredi posnetek `<mapa>_fazaN`. Z `--start` začne iz stanja prejšnje faze. |
| `python -X utf8 primerjava_faza.py <mapa> <N>` | primerja mapo s `../koda_po_fazah/fazaN` (app.json brez GUID-a) |
| `python -X utf8 primerjava.py <mapa>` | primerja zgrajen projekt z referenčnim `src/` (normalizirano, postavitvi bajtno) |
| `python -X utf8 pdfcheck.py <docx> <pdf>` | koda v PDF je enaka kodi v DOCX |
| `python -X utf8 postavitev.py <pdf>` | preveri prelome blokov kode in praznine |
| `python -X utf8 gradi.py <docx> <pdf>` | (ne uporabljajte več) celotna gradnja z Wordom: kazalo, PDF |
| `python -X utf8 gradi_fazo.py <N> <docx>` | (ne uporabljajte več) DOCX samo z eno fazo |

Prevajalnik: `alc.exe` iz razširitve AL (ms-dynamics-smb.al-18.1.2842859), simboli iz `../../.alpackages`.
