# Data

Plain-text transcriptions of the messages. Lines starting with `#` are comments.

| File | Content | Source |
|---|---|---|
| `oliver_fig1_bits.txt` | the 1271 binary digits, in the printed layout (31 lines of 40 digits and one of 31) | Callimahos 1966, Fig. 1, journal p. 82 |
| `oliver_fig2_raster.txt` | the decoded picture, 31 rows of 41 cells, `1` = dot | Callimahos 1966, Fig. 2, journal p. 82 |
| `callimahos_fig3.txt` | the 30 transmissions, one per line: `number: text` | Callimahos 1966, Fig. 3, journal p. 84 |
| `campaigne_series.txt` | the 31 series, one per line: `number: statement statement …` | Campaigne 1966 (series 1–29) and 1969 (series 1–31) |

## Conventions

**Oliver.** The two files transcribe two different figures and are kept as printed. They
disagree in 11 cells: `oliver_fig1_bits.txt` reproduces the misprints of Fig. 1. Use
`oliver_fig2_raster.txt` for the correct picture.

**Callimahos.** The printed figure shows pauses of five lengths. Adjacent symbols form one
group; a space, a comma, a semicolon and a full stop are pauses of 2, 4, 8 and 16 units.
The 32 symbols are `A`–`Z` and `* & $ ¢ # @`. The file is UTF-8 because of `¢`.

**Campaigne.** In the source, the statements of a series are separated by pauses printed
as `;` and `.`. Here they are separated by blanks. A comma inside a statement is in the
source: it occurs in series 2 (strokes, then the digit) and once in series 26 (a
statement, then its side condition).

## Reliability

The transcriptions were made by hand from scanned pages and re-read. Known weak points:

- The scan of the 1969 key is poor, and Campaigne's series 30 and 31 exist only in its
  appendix.
- In transmission 23 of Callimahos, `F Y B L C E` is printed with a gap between `C` and
  `E`. The statement is labelled false and is false whether the right side is read as
  3 × 5 or as 35.
- Three of Campaigne's statements are false as transcribed. They are false in the source
  too; see [docs/errata.md](../docs/errata.md).

Corrections are welcome. A changed letter will usually make a test fail, which is the
intended alarm.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
