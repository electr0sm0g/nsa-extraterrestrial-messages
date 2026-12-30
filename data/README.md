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
group; a space, a comma, a semicolon and a full stop are pauses of 2, 4, 8 and 16 units, and
32 units separate two transmissions. The comma in `Q J, P J L Q ANN` (transmission 9) is in the
source; it separates nothing that we can see, and the program ignores it.
The 32 symbols are `A`–`Z` and `* & $ ¢ # @`. The file is UTF-8 because of `¢`.

**Campaigne.** In the source, the statements of a series are separated by pauses printed as `;`
and `.`, and once by a comma (`LBB, LCC` in series 3). Here they are separated by blanks. A
comma inside a statement is in the source: it occurs in series 2 (strokes, then the digit) and
once in series 26 (a statement, then its side condition). The source prints series 1 several
times over ("each message except the first is given here only once"); the file gives it once.
Garbled statements are kept as printed, in series 26, 30 and 31.

## Reliability

The transcriptions were made by hand from scanned pages, re-read, and compared with the scans
a second time in December 2026 (see [docs/method.md](../docs/method.md#1-transcription)).
Known weak points:

- Campaigne's series 30 and 31 exist only in the appendix of the 1969 key, so they cannot be
  compared with a second printing. Two scans of it were read, one clean and one poor.
- In series 30, `LUVABGDESTVDEFGSTVDESTV` is printed with a `G` where the author's key reads
  a `C`. The file keeps the `G`; the program corrects it.
- In transmission 23 of Callimahos, `F Y B L C E` is printed with a gap between `C` and
  `E`. The statement is labelled false and is false whether the right side is read as
  3 × 5 or as 35.
- Three of Campaigne's statements are false as transcribed. They are false in the source
  too; see [docs/errata.md](../docs/errata.md).

Corrections are welcome. The test suite keeps a fingerprint of each file, without its
comments, so any changed symbol makes a test fail. After a deliberate correction, update the
fingerprint in `tests/test_etdecode.py`.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
