# The NSA "extraterrestrial" practice messages, deciphered and machine-checked

In 1966 two NSA cryptologists, Lambros D. Callimahos and Howard H. Campaigne, published
invented "messages from outer space" in the agency's *Technical Journal*. They are exercises
in decipherment without a key and without a shared language. The journals were declassified
decades later and are often passed around as intercepted alien signals.

**They are not intercepted signals.** They are puzzles written by people, and the articles
say so: Callimahos introduces his as transmissions that "could have come" from another
planet, and Campaigne's key calls his own series "the exercise".

This repository contains:

- a plain-text transcription of the three messages ([`data/`](data/)),
- a decipherment of each,
- programs that check every decoded statement and search for alternative keys
  ([`etdecode/`](etdecode/), Python standard library only),
- the full output of those programs ([`results/`](results/)).

| Message | Form | Result |
|---|---|---|
| **Oliver's pictogram** (Callimahos 1966, Figs. 1–2) | 1271 bits = a raster of 41 × 31 cells | Decoded. The printed bit string contains 11 misprinted bits, located here. |
| **Callimahos's transmissions** (1966, Fig. 3) | 30 transmissions in 32 symbols | 119 of 119 checks pass. The key agrees with the author's on all 32 symbols and 15 code words. A blind search recovers the same key. |
| **Campaigne's series** (1966 and 1969) | 31 series in 21 letters, 260 statements | 257 statements are true, 3 are false as written. Five points that the author's own key leaves open or gets wrong are settled by counting. |

![Oliver's pictogram, decoded: 41 columns by 31 rows](results/pictogram.svg)

## Quick start

No installation and no dependencies. Python 3.8 or later.

```bash
python -m etdecode pictogram          # the raster picture and the Fig. 1 misprints
python -m etdecode callimahos         # the 30 transmissions, statement by statement
python -m etdecode callimahos-blind   # key recovery by exhaustive search (about 35 s)
python -m etdecode campaigne          # the 31 series, statement by statement (about 20 s)
python -m etdecode campaigne-blind    # is Campaigne's key forced? (about 15 s)
python -m etdecode all                # everything
python -m unittest discover -s tests  # 20 tests; every number in this README is asserted
```

## What the messages say

### 1. Oliver's pictogram

Callimahos reprints a message made up by Bernard M. Oliver after the 1961 Green Bank
conference: 1271 binary digits. 1271 = 31 × 41, so the only non-trivial rasters are
41 columns × 31 rows and 31 × 41. The first has a dot in each of its four corners and is the
picture shown above.

Callimahos's article explains the picture, and the program confirms each element on the raster:

| Element | Where | Reading |
|---|---|---|
| Four corner dots | corners | frame of the picture |
| Circle, then eight dots below it | left edge | a star and its eight planets |
| Marker dot + binary digits beside each planet | left edge | the numbers 1 to 8, least significant bit first |
| Three "atoms" with 1, 6 and 8 electrons | top row | hydrogen, carbon, oxygen |
| Wavy line joined to planet 3 by a diagonal, fish-like shape under it | rows 9–14 | the third planet has water and marine life |
| Left-hand figure, arm on the row of planet 4 | rows 15–30 | "we live on the fourth planet" |
| Numeral 6 above the raised hand of the right-hand figure | row 13 | six fingers (Callimahos infers base 12) |
| Bracket spanning the tallest figure, numeral 11 in the middle | right edge | height = 11 units; with a 21 cm wavelength, about 2.3 m |

**New here:** the bit string printed as Fig. 1 does not decode to the drawing printed as
Fig. 2. Fig. 1 has 261 ones, Fig. 2 has 250 dots. The 11 extra bits all lie beside the
wavy line and repeat its period of six cells. An independent description of the same
pictogram (Freitas 1979) counts 250 pulses, so the drawing is right and the bit string is
misprinted. Details and bit positions: [docs/oliver-pictogram.md](docs/oliver-pictogram.md).

### 2. Callimahos's 30 transmissions

Thirty numbered transmissions in 32 symbols (the letters A–Z and `* & $ ¢ # @`). They are
an arithmetic primer in ordinary infix notation, base 10:

| Transmissions | Content |
|---|---|
| 1–2 | the 32 symbols; the integers 1 to 10 by counting strokes |
| 3–10 | `+`, `=`, `−`, zero, positional notation, `×`, `÷`, reciprocal, decimal fractions |
| 11–13 | `≠`, `>`, `<`, `≈` |
| 14–17 | parentheses, powers, roots (both signs), factorials |
| 18–21 | the series for π and e; a second pair of brackets; Euler's identity `e^[π × (−1) root 2] + 1 = 0` |
| 22–24 | words: "?" as the unknown, TRUE and FALSE as verdicts, "prime" |
| 25–30 | circle, sphere and rectangle formulas; "etc."; variables; definitions by genus and species |

The key (`K` = +, `L` = =, `M` = −, `N` = 0, `O` = ×, `P` = ÷, `Q` = reciprocal,
`R` = decimal point, `S` = ≠, `T` = >, `U` = <, `V` = ≈, `W X` = ( ), `Y` = power,
`Z` = root, `*` = factorial, `&` = π, `$` = e, `¢ #` = [ ], `@` = code-word indicator)
was recovered from the cipher text and afterwards compared with the author's solution page.
The two agree on every symbol and every code word.

The author's solution is a one-page key. It does not read the transmissions. The program
does: it parses and evaluates all of them and passes **119 of 119 checks**. A separate
program, given no key at all, tries each unknown symbol in 35 roles and each base from
2 to 16. Twelve keys survive. They differ only where truth cannot decide (`>` against `≥`
and `≠`, `<` against `≤`, and one way of writing division), and the strongest of them is the
author's key. Details: [docs/callimahos-transmissions.md](docs/callimahos-transmissions.md).

### 3. Campaigne's 31 series

Thirty-one series in a 21-letter alphabet (A–V without I), written in prefix (Polish)
notation with no separators between words: `LFKAKBC` is `= 6 + 1 + 2 3`, that is
6 = 1 + (2 + 3). Numerals are octal.

| Series | Content |
|---|---|
| 1–2 | the alphabet; the digits 1 to 7 by counting |
| 3–14 | `=`, `+`, `−`, 0, `×`, powers, the number 8, `÷` |
| 15–17 | `<`, "it is false that", "it is true that", implication |
| 18–19 | numerals ending in `T`: positional notation in base 8 |
| 20–22 | words ending in `V`: variables, algebra, "or", "and", De Morgan's laws |
| 23–28 | sets; the naturals, the rationals and the reals; logical equivalence |
| 29 | sequences and their limits |
| 30 | finite sets written out |
| 31 | the periodic table: 98 elements placed in 7 periods and 18 columns |

Because nothing separates the words, a statement can have many syntactic readings (up to
28 here). The program enumerates all of them and model-checks each one. Of the 260
statements of series 3 to 31, **257 are true** (two of them after correcting a one-letter
garble) and **3 are false as written**:

| Series | Statement | Says | Counterexample |
|---|---|---|---|
| 20 | `HQLAVBVQLRAVBVRBVAV` | if a ≠ b then a^b ≠ b^a | 2⁴ = 4² |
| 21 | `SUVUAVBVUBVAV` | a < b or b < a | a = b |
| 26 | `SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN` | cross-multiplying an inequality | a stray `A`; even without it, false for negative denominators |

Campaigne published his own key in 1969. It hesitates on some meanings, and the messages
contradict it on others. Counting true statements settles each point:

| Question | Answer | Evidence |
|---|---|---|
| `H p q`: "implies", "follows from" or "is equivalent to"? | p implies q | 125 of 128 true, against 112 and 112 |
| `U`: `<` or `≤`? | strict `<` | 125 against 124; `QUBB` says "not 2 < 2" |
| `JNV`, `UV`, `TV` on sets | "is contained in", intersection, union | 37 of 37 true; the 1969 reading ("contains", union, intersection) gives 31 |
| Is 0 a member of `JAV`? | yes: `JAV` is {0, 1, 2, …} | `NKVNJAV` states it; the 1969 key says "positive integers" |
| Last limit of series 29 | 1/e ≈ 0.367879 | the 1969 key says the set "contains the number e" |

Details: [docs/campaigne-series.md](docs/campaigne-series.md).

## What was already published, and what is new here

We searched for earlier solutions in December 2026. The search was limited (see
[docs/prior-work.md](docs/prior-work.md) for what was read and what could not be opened),
so "new" below means "we found no earlier publication", not "certainly first".

**Already published**

- The interpretation of Oliver's picture: it is in Callimahos's article.
- Callimahos's key, his 15 code words and his two sample questions: journal p. 109, hosted
  by NSA. The compilation this work started from lacks that page, so the key here was
  found independently; it adds nothing to the author's key.
- Campaigne's key (1969), including garbles he flagged himself (the stray `A` in series 26,
  a repeated `N` and a dropped `V` in series 31, his doubt about `JNV`).
- An independent reading of Campaigne's messages by Doug Webber (2013), who identified
  `JR` as the period and `JO` as the column of the periodic table, the `BLANN` garble, and the
  bound that stops at 17 instead of 18.

**Not found in any earlier publication**

- The 11 misprinted bits of Fig. 1, with their positions.
- A statement-by-statement reading of Callimahos's transmissions, checked by program.
- The blind searches: both keys are the only ones consistent with the messages, up to the
  weak-relation ambiguity described above.
- For Campaigne: the counterexample 2⁴ = 4² in series 20; the set words in series 30
  contradicting the 1969 key's reading; the limit 1/e; 0 as a natural number; the fact that
  the corrected statement of series 26 is still false for negative numbers.

## Errors in the source documents

All are listed with positions in [docs/errata.md](docs/errata.md). In brief: 11 misprinted
bits in Callimahos's Fig. 1; three false statements and five garbles in Campaigne's
messages; the five points of his 1969 key discussed above, and two smaller slips in it.

## How the checking works

Each message is turned into a list of statements. Each statement is parsed under a table
that maps symbols to roles, and then evaluated: with exact rational arithmetic for closed
formulas, and by substituting every combination of values from small domains (numbers,
truth values, sets) for formulas with variables. A statement counts as verified when it is
true in every case. The blind searches run the same evaluator over every other table.
Finite checking is evidence, not proof; the domains and tolerances are stated in
[docs/method.md](docs/method.md).

## Limitations

- The messages were transcribed by hand from scans, and the pictogram bits were read from
  page images. Every statement was re-read against the scan, but a transcription error
  that happens to produce another true statement would go unnoticed.
- Uniqueness of the keys is relative to the role menus in the code (35 roles for
  Callimahos, 41 for Campaigne).
- One word, `KSPV` in Campaigne's last series, occurs once and cannot be determined.
  The 1969 key guesses a generalisation of "periodic table".
- We looked for a second layer (acrostics, counts that spell something) only superficially
  and found nothing.
- Oliver's original figure was not collated cell by cell with Callimahos's Fig. 2.

## Related messages

Other messages of the same kind, which this repository does not analyse, are listed in
[docs/prior-work.md](docs/prior-work.md#related-messages): Drake's 551-bit message (1961),
Ivan Bell's message (1960), the Cosmic Call primers (1999, 2003), the Busch–Reddick test
message (2009) and others.

## Sources

- L. D. Callimahos, "Communication with Extraterrestrial Intelligence", *NSA Technical
  Journal*, Vol. XI, No. 1 (Winter 1966), pp. 79–86, solution on p. 109.
  [NSA copy](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/ufo/communication_with_et.pdf).
- H. H. Campaigne, "Extraterrestrial Intelligence", *NSA Technical Journal*, Vol. XI, No. 2
  (Spring 1966), from p. 101.
- H. H. Campaigne, "Key to the Extraterrestrial Messages", *NSA Technical Journal*,
  Vol. XIV, No. 1 (Winter 1969).
- R. A. Freitas Jr., *Xenology* (1979), [section 24.2.4](https://www.xenology.info/Xeno/24.2.4.htm).
- D. Webber, ["A Decoded NSA Extraterrestrial Radio Signal from Outer Space"](https://dream-prophecy.blogspot.com/2013/06/a-decoded-nsa-extraterrestrial-radio.html) (2013).
- NSA's index of declassified material: [UFO documents](https://www.nsa.gov/news-features/declassified-documents/ufo),
  [internal periodicals](https://www.nsa.gov/Helpful-Links/NSA-FOIA/Declassification-Transparency-Initiatives/Internal-Periodicals-Publications/).

The source scans are not redistributed here. The transcriptions in `data/` quote
declassified U.S. Government publications.

## Author and contact

Etienne Lacoche, <etienne.lacoche@pm.me>

Questions, corrections and earlier sources we missed are welcome, by e-mail or as an issue.

## License

Code and documentation: [MIT](LICENSE). Copyright (c) 2026 Etienne Lacoche.
