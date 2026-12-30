# Oliver's 1271-bit pictogram

Source: L. D. Callimahos, "Communication with Extraterrestrial Intelligence", *NSA Technical
Journal* XI(1), Winter 1966. Fig. 1 (journal p. 82) prints the message as a string of binary
digits; Fig. 2 prints the decoded picture. Callimahos attributes the message to Bernard M.
Oliver, who made it up after the 1961 conference at Green Bank.

Program: `python -m etdecode pictogram --svg results/pictogram.svg`. Output:
[results/pictogram.txt](../results/pictogram.txt) and
[results/pictogram.svg](../results/pictogram.svg).

## From bits to picture

The message has 1271 digits, and 1271 = 31 × 41, both prime. A receiver who suspects a
picture has two rasters to try. The program compares them:

| | 41 columns × 31 rows | 31 columns × 41 rows |
|---|---|---|
| dots in the four corners | 4 of 4 | 3 of 4 |
| dots in the first row | 2 (the corners) | 1 |
| pairs of dots touching across two consecutive rows | 208 | 163 |
| isolated dots | 24 | 39 |

The counts are those of the string as printed, misprints included. The 41-column raster is
framed by its corner dots and has more connected structure. It is the picture:

```
█·······································█
····███··········█·····█······█·····█····
···█···█·································
···█···█····█······█············█········
···█···█·····█······█········█···█···█···
····███··············█············█······
·········································
·················█·····█······█·····█····
██···█···································
··········██····██····██····██····██····█
·········█··█··█··█··█··█··█··█··█··█··█·
█·█··█··█····██····██····██····██····██··
·······█···········█████·█···············
······█···········█·····█···········█·██·
███··█·············█████·█···············
·············█·················█···█··███
············█·█···············█·█··█····█
█··█·█·███··█·█···············█·█··█····█
··········█··█·················█··█·····█
···········█████·············█████······█
██·█·█······█·█·█···········█·█·█·······█
···········█···█·█·········█·█···█·······
···········█···█··█···█···█··██·██··███·█
█·██·█·····█···█···█·█·█·█···█···█·······
···········█···█···█··█··█···█···█······█
············███·····█████·····███·······█
████·█·····█·█·█·····█·█·····█···█······█
··········█·····█····███····█·····█·····█
··········█·····█···█···█···█·····█·····█
█···██····█·····█···█···█···█·····█·····█
█········██·····██·██···██·██·····██··███
```

Rows and columns are numbered from 0 below.

## Reading the picture

The interpretation is the one that Callimahos gives; we did not look for earlier ones in print.
The program checks the parts that can be checked on the raster.

**Numerals.** A number is written as a marker dot followed by binary digits, least
significant digit first. The left edge carries eight such numerals, each beside a planet
dot in column 5:

| Row | Digits after the marker | Value |
|---|---|---|
| 8 | `1000` | 1 |
| 11 | `0100` | 2 |
| 14 | `1100` | 3 |
| 17 | `0010` | 4 |
| 20 | `1010` | 5 |
| 23 | `0110` | 6 |
| 26 | `1110` | 7 |
| 29 | `0001` | 8 |

The same rule reads `011` = 6 in row 13 (columns 36–39) and `1101` = 11 in row 22
(columns 36–40).

**The scene.**

- Top left: a circle, the star. Below it, eight planets numbered 1 to 8.
- At the top (rows 1 to 7): three atoms with 1, 6 and 8 electrons: hydrogen, carbon and oxygen,
  the chemistry of the senders.
- From the dot of planet 3 a diagonal rises to a wavy line that crosses the picture
  (rows 9 to 11). A fish-like shape lies under it (rows 12 to 14). The third planet has
  water and marine life, and the senders know it; Callimahos concludes that they have been
  there and have space travel.
- Three figures stand at the bottom: two adults and a smaller one between them. The arm
  of the left-hand figure lies on row 17, the row of planet 4: the senders live on the
  fourth planet.
- The numeral 6 stands above the raised hand of the right-hand figure. Callimahos takes it as
  "perhaps implying" six fingers on each hand, and so "probably" a base-12 number system.
- A bracket on the right edge spans rows 15 to 30, the full height of the two adult figures,
  with the numeral 11 in its middle. The only length both parties share is the wavelength
  of the transmission. With the 21 cm hydrogen line, 11 units are about 2.3 m, which
  Callimahos rounds to seven and a half feet.

## The misprint in Fig. 1

Decoding the bit string of Fig. 1 does not give the drawing of Fig. 2. The string has 261
ones; the drawing has 250 dots. The two differ in 11 cells, and in every one of them Fig. 1
has a 1 where Fig. 2 is blank.

| Bit (0-based) | Fig. 1 line, column (1-based) | Raster row, column |
|---|---|---|
| 344 | 9, 25 | 8, 16 |
| 345 | 9, 26 | 8, 17 |
| 400 | 11, 1 | 9, 31 |
| 401 | 11, 2 | 9, 32 |
| 406 | 11, 7 | 9, 37 |
| 407 | 11, 8 | 9, 38 |
| 412 | 11, 13 | 10, 2 |
| 413 | 11, 14 | 10, 3 |
| 418 | 11, 19 | 10, 8 |
| 424 | 11, 25 | 10, 14 |
| 430 | 11, 31 | 10, 20 |

Fig. 1 is printed in lines of 40 digits, so its lines do not coincide with raster rows.

Which figure is wrong? Four observations point to the bit string:

1. **The extra bits follow the wavy line.** In printed line 11 they fall in columns 1–2,
   7–8, 13–14, 19, 25 and 31: a step of six, the period of the wave. They look like
   fragments of the wave pattern set a second time, one line off.
2. **They damage the picture.** With them, stray dots appear above one crest of the wave (row
   8), in two gaps between its crests (row 9), beside it (row 10) and in the left margin near
   the planet numerals (row 10). Without them, every element is clean.
3. **An independent count agrees with the drawing.** R. A. Freitas, in *Xenology* (1979,
   section 24.2.4), describes the same pictogram (1271 bits, 31 × 41, the numerals six
   and eleven) and counts 250 pulses and 1021 pauses. That is the count of Fig. 2.
4. **An independent copy is blank at all 11 places.** A [forum post of 2010](https://www.physicsforums.com/threads/deciphering-drakes-message-astronomers-solve-alien-code.380638/)
   gives the message as text, without a source: 1271 digits, 250 of them ones, with a 0 at
   each of the 11 positions above. It is another version of the picture, not a copy of
   Fig. 2: 18 other cells differ. The electrons of carbon and oxygen stand in other places
   (16 cells), with the same counts of 6 and 8, and the marker dot of planet 8 stands one
   row higher (2 cells). The wavy line is the same in both.

The misprints outlived the first printing. NSA reprinted the article, revised, in its
*Cryptologic Spectrum* ([PDF](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/cryptologic-spectrum/communications_with_extraterrestrial.pdf)).
The string printed there is the same as Fig. 1 in all 1271 digits, so it has the same 11
errors.

The comparisons with the forum post and with the reprint were made once, in December 2026,
and are not part of the programs. Neither text is redistributed here.

The file [data/oliver_fig1_bits.txt](../data/oliver_fig1_bits.txt) keeps the string exactly
as printed, misprints included. [data/oliver_fig2_raster.txt](../data/oliver_fig2_raster.txt)
is the drawing.

## Open points

- **Oliver's original.** Fig. 2 and the forum post draw two atoms differently. Which of the
  two is closer to what Oliver drew is not known: we have not seen his own figure. Freitas
  gives the bit string as an image, which we did not process. His count matches; his cells
  were not compared.
- **Attribution.** We follow Callimahos, the primary source here, who names Oliver. Other
  accounts say that Frank Drake sent a 551-bit message to the Green Bank participants and
  that Oliver answered with a message of his own. David Darling's online encyclopedia
  describes a 1271-bit message as "Drake's cryptogram". Freitas names no author.
- **The unit of length.** Callimahos takes 21 cm. Freitas takes 10 cm as an example and
  gets 110 cm. The picture fixes the number 11, not the unit.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
