# The NSA "extraterrestrial" practice messages, deciphered and machine-checked

In 1966 two NSA cryptologists, Lambros D. Callimahos and Howard H. Campaigne, published
invented "messages from outer space" in the agency's *Technical Journal*. They are exercises
in decipherment without a key and without a shared language. The articles are marked
"Unclassified", but they appeared in classified issues that NSA released decades later, and
the messages in them are often passed around as intercepted alien signals.

**They are not intercepted signals.** They are puzzles written by people. Callimahos calls his
"a message I have devised". Campaigne's article keeps up the fiction ("Recently a series of
radio messages was heard coming from outer space"), and his key of 1969 calls the series "the
exercise".

This repository contains:

- a plain-text transcription of the three messages ([`data/`](data/)),
- a decipherment of each: the keys and the plain text of every statement are printed
  below, in [The solutions in full](#the-solutions-in-full),
- programs that check every decoded statement and search for alternative keys
  ([`etdecode/`](etdecode/), Python standard library only),
- the full output of those programs ([`results/`](results/)).

| Message | Form | Result |
|---|---|---|
| **Oliver's pictogram** (Callimahos 1966, Figs. 1–2) | 1271 bits = a raster of 41 × 31 cells | Decoded. The printed bit string contains 11 misprinted bits, located here. |
| **Callimahos's transmissions** (1966, Fig. 3) | 30 transmissions in 32 symbols | 120 of 120 checks pass. The key agrees with the author's on all 32 symbols and 15 code words. A blind search recovers the same key. |
| **Campaigne's series** (1966 and 1969) | 31 series in 21 letters, with 260 statements in series 3 to 31 | 256 statements are true, three of them once a one-letter garble is corrected; 3 are false as written; 1 cannot be decided. Five points that the author's own key leaves open or gets wrong are settled. |

![Oliver's pictogram, decoded: 41 columns by 31 rows](results/pictogram.svg)

## Quick start

No installation and no dependencies. Python 3.9 or later. Where the interpreter is called
`python` (Windows, for example), type that instead of `python3`.

```bash
python3 -m etdecode pictogram          # the raster picture and the Fig. 1 misprints
python3 -m etdecode callimahos         # the 30 transmissions, statement by statement
python3 -m etdecode callimahos-blind   # key recovery by exhaustive search (about 35 s)
python3 -m etdecode campaigne          # the 31 series, statement by statement (about 30 s)
python3 -m etdecode campaigne-blind    # is Campaigne's key forced? (about 20 s)
python3 -m etdecode all                # everything
python3 -m etdecode.solutions          # the section "The solutions in full" of this README
python3 -m unittest discover -s tests  # asserts the main results quoted here and in docs/ (about two minutes)
```

## What the messages say

### 1. Oliver's pictogram

Callimahos reprints a message made up by Bernard M. Oliver after the 1961 Green Bank
conference: 1271 binary digits. 1271 = 31 × 41, so the only non-trivial rasters are
41 columns × 31 rows and 31 × 41. The first has a dot in each of its four corners and is the
picture shown above.

Callimahos's article explains the picture. The program checks the corner dots, the numerals,
the planet dots, the atoms, the bracket and the arm on the raster; the star, the wavy line,
the diagonal and the fish-like shape are read by eye:

| Element | Where | Reading |
|---|---|---|
| Four corner dots | corners | frame of the picture |
| Circle, then eight dots below it | left edge | a star and its eight planets |
| Marker dot + binary digits beside each planet | left edge | the numbers 1 to 8, least significant bit first |
| Three "atoms" with 1, 6 and 8 electrons | top, rows 1–7 | hydrogen, carbon, oxygen |
| Wavy line joined to planet 3 by a diagonal, fish-like shape under it | rows 9–14 | the third planet has water and marine life |
| Left-hand figure, arm on the row of planet 4 | rows 15–30 | "we live on the fourth planet" |
| Numeral 6 above the raised hand of the right-hand figure | row 13 | six fingers on each hand, so perhaps base 12 (Callimahos) |
| Bracket spanning the two adult figures, numeral 11 in the middle | right edge | height = 11 units; with a 21 cm wavelength, about 2.3 m |

**New here:** the bit string printed as Fig. 1 does not decode to the drawing printed as
Fig. 2. Fig. 1 has 261 ones, Fig. 2 has 250 dots. The 11 extra bits lie in raster rows 8 to
10, level with the wavy line or just above it, and nine of them recur at its period of six
cells. An independent description of the same pictogram (Freitas 1979) counts 250 pulses,
and a copy of the message posted on a forum in 2010 is blank at all 11 places, so the
drawing is right and the bit string is misprinted. NSA's later reprint of the article
repeats the 11 misprints. Details and bit positions:
[docs/oliver-pictogram.md](docs/oliver-pictogram.md).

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

The author's solution is a one-page key. It does not read the transmissions. The program does:
it reads all of them and passes **120 of 120 checks**. A separate program is given the digits
that transmission 2 defines by counting and the use of `@`, but no key. It tries each of the 21
other symbols in 35 roles, and each base from 2 to 16. Twelve keys survive. They differ only
where truth cannot decide (`>` against `≥` and `≠`, `<` against `≤`, and one way of writing
division), and the strongest of them is the author's key. Details:
[docs/callimahos-transmissions.md](docs/callimahos-transmissions.md).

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
28 here). The program enumerates all of them, with words of any length, and model-checks each
one; no statement has two true readings. Series 29 (sequences) and 31 (the periodic table)
have checks of their own. Of the 260 statements of series 3 to 31, **253 are true as
printed**, **3 are true once a one-letter garble is corrected** (one in series 30, two in
series 31), **1 cannot be decided**, because its word `KSPV` occurs nowhere else, and **3 are
false as written**:

| Series | Statement | Says | Counterexample |
|---|---|---|---|
| 20 | `HQLAVBVQLRAVBVRBVAV` | if a ≠ b then a^b ≠ b^a | 2⁴ = 4² |
| 21 | `SUVUAVBVUBVAV` | a < b or b < a | a = b |
| 26 | `SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN` | cross-multiplying an inequality | a stray `A`; even without it, false when just one of the two denominators is negative |

Campaigne published his own key in 1969. It hesitates on some meanings, and the messages
contradict it on others. Counting true statements settles the first four points, and a
computation the fifth:

| Question | Answer | Evidence |
|---|---|---|
| `H p q`: "implies", "is a consequence of" or "is equivalent to"? | p implies q | 125 of 128 true, against 109 and 109 |
| `U`: `<` or `≤`? | strict `<` | 125 against 124; `QUBB` says "not 2 < 2" |
| `JNV`, `UV`, `TV` on sets | "is contained in", intersection, union | 37 of 37 true; the 1969 reading ("contains", union, intersection) gives 30 |
| Is 0 a member of `JAV`? | yes: `JAV` is {0, 1, 2, …} | `NKVNJAV` states it; the 1969 key says "positive integers" |
| Last limit of series 29 | 1/e ≈ 0.367879 | the 1969 key says the set "contains the number e" |

Details: [docs/campaigne-series.md](docs/campaigne-series.md).

<!-- solutions:begin (generated by `python -m etdecode.solutions --write`; do not edit by hand) -->
## The solutions in full

This section is written by `python -m etdecode.solutions` and compared with the program's output by the test suite. Why each reading is the right one is argued in [docs/](docs/).

### Oliver's pictogram

The 1271 bits in 31 rows of 41, `#` for 1 and `.` for 0. This is the drawing of Fig. 2,
and it is what the bit string of Fig. 1 gives once its 11 misprinted bits are cleared.

```text
#.......................................#
....###..........#.....#......#.....#....
...#...#.................................
...#...#....#......#............#........
...#...#.....#......#........#...#...#...
....###..............#............#......
.........................................
.................#.....#......#.....#....
##...#...................................
..........##....##....##....##....##....#
.........#..#..#..#..#..#..#..#..#..#..#.
#.#..#..#....##....##....##....##....##..
.......#...........#####.#...............
......#...........#.....#...........#.##.
###..#.............#####.#...............
.............#.................#...#..###
............#.#...............#.#..#....#
#..#.#.###..#.#...............#.#..#....#
..........#..#.................#..#.....#
...........#####.............#####......#
##.#.#......#.#.#...........#.#.#.......#
...........#...#.#.........#.#...#.......
...........#...#..#...#...#..##.##..###.#
#.##.#.....#...#...#.#.#.#...#...#.......
...........#...#...#..#..#...#...#......#
............###.....#####.....###.......#
####.#.....#.#.#.....#.#.....#...#......#
..........#.....#....###....#.....#.....#
..........#.....#...#...#...#.....#.....#
#...##....#.....#...#...#...#.....#.....#
#........##.....##.##...##.##.....##..###
```

Numerals are written least significant bit first, after a marker dot. Rows and columns are counted from 0, as in the program output:

| Where | Value | Meaning |
|---|---|---|
| row 8, columns 1–4: `1000` | 1 | planet 1 (marker dot in column 0, the planet itself in column 5) |
| row 11, columns 1–4: `0100` | 2 | planet 2 (marker dot in column 0, the planet itself in column 5) |
| row 14, columns 1–4: `1100` | 3 | planet 3 (marker dot in column 0, the planet itself in column 5) |
| row 17, columns 1–4: `0010` | 4 | planet 4 (marker dot in column 0, the planet itself in column 5) |
| row 20, columns 1–4: `1010` | 5 | planet 5 (marker dot in column 0, the planet itself in column 5) |
| row 23, columns 1–4: `0110` | 6 | planet 6 (marker dot in column 0, the planet itself in column 5) |
| row 26, columns 1–4: `1110` | 7 | planet 7 (marker dot in column 0, the planet itself in column 5) |
| row 29, columns 1–4: `0001` | 8 | planet 8 (marker dot in column 0, the planet itself in column 5) |
| row 13, above the right-hand figure: `011` | 6 | fingers of the raised hand |
| row 22, beside the bracket: `1101` | 11 | height of the adult figures, spanned by the bracket (rows 15–30), in wavelengths |
| left atom, at the top | 1 | electrons around the nucleus: hydrogen |
| middle atom, at the top | 6 | electrons around the nucleus: carbon |
| right atom, at the top | 8 | electrons around the nucleus: oxygen |

The 11 bits to clear in Fig. 1 as printed (lines of 40 digits, counted from 1): line 9, columns 25–26; line 11, columns 1–2, 7–8, 13–14, 19, 25, 31.

### Callimahos's 30 transmissions

**The key.** Numbers are decimal; operators stand between their operands; two factors side by side are multiplied.

| Signal | Meaning |
|---|---|
| `A` – `I` | the digits 1 to 9 |
| `J` | 10 as a single symbol (also written AN) |
| `K` | + (plus; positive sign) |
| `L` | = |
| `M` | - (minus; negative sign) |
| `N` | 0 |
| `O` | x (times) |
| `P` | / (divided by) |
| `Q` | 1/... (reciprocal) |
| `R` | . (decimal point) |
| `S` | not equal |
| `T` | &gt; |
| `U` | &lt; |
| `V` | approximately equal |
| `W` | ( |
| `X` | ) |
| `Y` | ^ (power) |
| `Z` | root (x Z n = n-th root of x) |
| `*` | ! (factorial) |
| `&` | pi |
| `$` | e |
| `¢` | \[ |
| `#` | \] |
| `@` | word indicator: @ + digits = dictionary word, @ + letter = variable |

**The code words.** `@` announces a word, numbered with the message's own digits. `@` and a single letter is a variable.

| Signal | Number | Meaning |
|---|---|---|
| `@NNA` | 001 | ? — the unknown: "what is the answer?" |
| `@NNB` | 002 | TRUE |
| `@NNC` | 003 | FALSE |
| `@NND` | 004 | prime number |
| `@NNE` | 005 | circumference of the circle |
| `@NNF` | 006 | area of the circle |
| `@NNG` | 007 | radius |
| `@NNH` | 008 | volume of the sphere |
| `@NNI` | 009 | etc. — "and so on": the rest of a series or of a list |
| `@NAN` | 010 | perimeter of the rectangle |
| `@NAA` | 011 | area of the rectangle |
| `@NAB` | 012 | perimeter — length of the outline, of any figure |
| `@NAC` | 013 | circle |
| `@NAD` | 014 | area — surface, of any figure |
| `@NAE` | 015 | rectangle |

**The plain text.** In the readings, `x` is multiplication, `a root n` is the n-th root of a, `1/` is the reciprocal sign, square brackets are the message's second pair of brackets, and a final `…` marks a series left unfinished on purpose.

<details>
<summary>All 30 transmissions, statement by statement (145 rows)</summary>

| No. | Signals | Reading |
|---|---|---|
| 1 | `A. B. C. D. E. F. … ¢. #. @.` | the 32 signals in order, sent twice |
| 2 | `A A, B` | 2 strokes, then the signal for 2 |
| 2 | `A A A, C` | 3 strokes, then the signal for 3 |
| 2 | `A A A A, D` | 4 strokes, then the signal for 4 |
| 2 | `A A A A A, E` | 5 strokes, then the signal for 5 |
| 2 | `A A A A A A, F` | 6 strokes, then the signal for 6 |
| 2 | `A A A A A A A, G` | 7 strokes, then the signal for 7 |
| 2 | `A A A A A A A A, H` | 8 strokes, then the signal for 8 |
| 2 | `A A A A A A A A A, I` | 9 strokes, then the signal for 9 |
| 2 | `A A A A A A A A A A, J` | 10 strokes, then the signal for 10 |
| 3 | `A K A L B` | 1 + 1 = 2 |
| 3 | `A K A K A L C` | 1 + 1 + 1 = 3 |
| 3 | `A K A K A K A L D` | 1 + 1 + 1 + 1 = 4 |
| 3 | `A K A L B` | 1 + 1 = 2 |
| 3 | `B K A L C` | 2 + 1 = 3 |
| 3 | `C K A L D` | 3 + 1 = 4 |
| 3 | `B K C L E` | 2 + 3 = 5 |
| 3 | `E L B K C` | 5 = 2 + 3 |
| 3 | `F K D L J` | 6 + 4 = 10 |
| 3 | `J L D K F` | 10 = 4 + 6 |
| 3 | `E L K E` | 5 = + 5 |
| 3 | `K E L E` | + 5 = 5 |
| 4 | `C M A L B` | 3 - 1 = 2 |
| 4 | `D M A L C` | 4 - 1 = 3 |
| 4 | `G M E L B` | 7 - 5 = 2 |
| 4 | `E M G L M B` | 5 - 7 = -2 |
| 5 | `D K N L D` | 4 + 0 = 4 |
| 5 | `G K N L G` | 7 + 0 = 7 |
| 5 | `F M F L N` | 6 - 6 = 0 |
| 5 | `E M E L N` | 5 - 5 = 0 |
| 6 | `J L AN` | 10 = 10 |
| 6 | `J K A L AA` | 10 + 1 = 11 |
| 6 | `J K B L AB` | 10 + 2 = 12 |
| 6 | `AA K A L AB` | 11 + 1 = 12 |
| 6 | `J K J L BN` | 10 + 10 = 20 |
| 6 | `J K J K J L CN` | 10 + 10 + 10 = 30 |
| 6 | `IN K C L IC` | 90 + 3 = 93 |
| 7 | `B O C L F` | 2 x 3 = 6 |
| 7 | `D O B L H` | 4 x 2 = 8 |
| 7 | `E O B L AN` | 5 x 2 = 10 |
| 7 | `D O AN L DN` | 4 x 10 = 40 |
| 8 | `F P C L B` | 6 / 3 = 2 |
| 8 | `H P B L D` | 8 / 2 = 4 |
| 8 | `J P B L E` | 10 / 2 = 5 |
| 8 | `J P E L B` | 10 / 5 = 2 |
| 9 | `A P J L Q J` | 1 / 10 = 1/10 |
| 9 | `A P ANN L Q ANN` | 1 / 100 = 1/100 |
| 9 | `Q J, P J L Q ANN` | 1/10, / 10 = 1/100 |
| 10 | `Q J L R A` | 1/10 = 0.1 |
| 10 | `Q J O B L R B` | 1/10 x 2 = 0.2 |
| 10 | `A R E M A L R E L E O Q J` | 1.5 - 1 = 0.5 = 5 x 1/10 |
| 10 | `Q ANN L R NA` | 1/100 = 0.01 |
| 10 | `Q ANN O B L R NB` | 1/100 x 2 = 0.02 |
| 11 | `H L H` | 8 = 8 |
| 11 | `G S C, C S G` | 7 ≠ 3, 3 ≠ 7 |
| 11 | `D K A L C K B` | 4 + 1 = 3 + 2 |
| 11 | `D K C S E K A` | 4 + 3 ≠ 5 + 1 |
| 11 | `E K A S D K C` | 5 + 1 ≠ 4 + 3 |
| 12 | `D T A` | 4 &gt; 1 |
| 12 | `D T B` | 4 &gt; 2 |
| 12 | `D T C` | 4 &gt; 3 |
| 12 | `D L D` | 4 = 4 |
| 12 | `D U E` | 4 &lt; 5 |
| 12 | `D U F` | 4 &lt; 6 |
| 12 | `D U G` | 4 &lt; 7 |
| 12 | `J T I` | 10 &gt; 9 |
| 12 | `J U AA` | 10 &lt; 11 |
| 13 | `FIRII V GN` | 69.99 ≈ 70 |
| 13 | `ANNN K C V ANNN` | 1000 + 3 ≈ 1000 |
| 13 | `AN P C V CRC` | 10 / 3 ≈ 3.3 |
| 14 | `W E K A X L E K A` | (5 + 1) = 5 + 1 |
| 14 | `B W E K A X L W B O E X K W B O A X L B O F` | 2 (5 + 1) = (2 x 5) + (2 x 1) = 2 x 6 |
| 15 | `C Y B L I` | 3 ^ 2 = 9 |
| 15 | `E Y B L BE` | 5 ^ 2 = 25 |
| 15 | `B Y E L CB` | 2 ^ 5 = 32 |
| 15 | `W D K A X Y B L BE` | (4 + 1) ^ 2 = 25 |
| 16 | `BE Z B L E` | 25 root 2 = 5 |
| 16 | `FD Z B L H` | 64 root 2 = 8 |
| 16 | `BG Z C L C` | 27 root 3 = 3 |
| 16 | `ABE Z C L E` | 125 root 3 = 5 |
| 16 | `W AI K F X Z B L E` | (19 + 6) root 2 = 5 |
| 16 | `BE Z B L M E` | 25 root 2 = -5 |
| 16 | `M ABE Z C L M E` | -125 root 3 = -5 |
| 16 | `BE Z B L KM E` | 25 root 2 = ±5 |
| 17 | `D * L D O C O B O A L BD` | 4! = 4 x 3 x 2 x 1 = 24 |
| 17 | `E * L E O D O C O B O A L ABN` | 5! = 5 x 4 x 3 x 2 x 1 = 120 |
| 17 | `H * L DNCBN` | 8! = 40320 |
| 18 | `& P D L A M Q C K Q E M Q G K Q I M` | π / 4 = 1 - 1/3 + 1/5 - 1/7 + 1/9 - … |
| 18 | `& V CRADAEI` | π ≈ 3.14159 |
| 19 | `$ L A K Q W A * X K Q W B * X K Q W C * X K Q W D * X K` | e = 1 + 1/(1!) + 1/(2!) + 1/(3!) + 1/(4!) + … |
| 19 | `$ V BRGAHBH` | e ≈ 2.71828 |
| 20 | `¢ E K A # L W E K A X` | \[5 + 1\] = (5 + 1) |
| 20 | `B ¢ E K A # L B W E K A X` | 2 \[5 + 1\] = 2 (5 + 1) |
| 20 | `B ¢ E K W D K C X # L B W E K G X` | 2 \[5 + (4 + 3)\] = 2 (5 + 7) |
| 20 | `¢ B # ¢ D # L W B X W D X L B O D` | \[2\] \[4\] = (2) (4) = 2 x 4 |
| 21 | `$ Y ¢ & O W M A X Z B # K A L N` | e ^ \[π x (-1) root 2\] + 1 = 0 |
| 22 | `B K C L ¢ @NNA #` | 2 + 3 = \[?\] |
| 22 | `B K C L E` | 2 + 3 = 5 |
| 22 | `C O D L ¢ @NNA #` | 3 x 4 = \[?\] |
| 22 | `C O D L AB` | 3 x 4 = 12 |
| 22 | `D Y B L ¢ @NNA #` | 4 ^ 2 = \[?\] |
| 22 | `D Y B L AF` | 4 ^ 2 = 16 |
| 23 | `B K C L E` | 2 + 3 = 5 |
| 23 | `¢ @NNB #` | \[TRUE\] |
| 23 | `B K D L E` | 2 + 4 = 5 |
| 23 | `¢ @NNC #` | \[FALSE\] |
| 23 | `E Y B L BE` | 5 ^ 2 = 25 |
| 23 | `¢ @NNB #` | \[TRUE\] |
| 23 | `F Y B L C E` | 6 ^ 2 = 3 5 |
| 23 | `¢ @NNC #` | \[FALSE\] |
| 23 | `I T E` | 9 &gt; 5 |
| 23 | `¢ @NNB #` | \[TRUE\] |
| 23 | `H U C` | 8 &lt; 3 |
| 23 | `¢ @NNC #` | \[FALSE\] |
| 23 | `& V BRGAHBH` | π ≈ 2.71828 |
| 23 | `¢ @NNC #` | \[FALSE\] |
| 24 | `B L ¢ @NND #` | 2 = \[prime number\] |
| 24 | `C L ¢ @NND #` | 3 = \[prime number\] |
| 24 | `E, G, AA, AC, AG, ¢ @NND #` | 5, 7, 11, 13, 17, \[prime number\] |
| 24 | `ANA ¢ @NND #` | 101 \[prime number\] |
| 25 | `¢ @NNE # L B O & ¢ @A #` | \[circumference of the circle\] = 2 x π \[a\] |
| 25 | `¢ @NNF # L & ¢ @A # Y B` | \[area of the circle\] = π \[a\] ^ 2 |
| 25 | `¢ @A # L ¢ @NNG #` | \[a\] = \[radius\] |
| 25 | `¢ @NNE # L B & ¢ @NNG #` | \[circumference of the circle\] = 2 π \[radius\] |
| 25 | `¢ @NNF # L & ¢ @NNG # Y B` | \[area of the circle\] = π \[radius\] ^ 2 |
| 26 | `¢ @NNH # L D O Q C O & ¢ @NNG # Y C` | \[volume of the sphere\] = 4 x 1/3 x π \[radius\] ^ 3 |
| 27 | `Q B K Q D K Q H K Q AF K Q CB V A` | 1/2 + 1/4 + 1/8 + 1/16 + 1/32 ≈ 1 |
| 27 | `Q B K Q D K Q H K Q AF K Q CB K ¢ @NNI # L A` | 1/2 + 1/4 + 1/8 + 1/16 + 1/32 + \[etc.\] = 1 |
| 28 | `C K ¢ @A # L G` | 3 + \[a\] = 7 |
| 28 | `¢ @A # L D` | \[a\] = 4 |
| 28 | `I K ¢ @A # L AB` | 9 + \[a\] = 12 |
| 28 | `¢ @A # L C` | \[a\] = 3 |
| 28 | `FD Z ¢ @A # L H` | 64 root \[a\] = 8 |
| 28 | `¢ @A # L B` | \[a\] = 2 |
| 28 | `¢ @A # L A, R GG, M R GG, J P C, &, K, M, ¢ @NNI #` | \[a\] = 1, 0.77, -0.77, 10 / 3, π, +, -, \[etc.\] |
| 28 | `¢ @B # L A, R GG, M R GG, J P C, &, K, M, ¢ @NNI #` | \[b\] = 1, 0.77, -0.77, 10 / 3, π, +, -, \[etc.\] |
| 28 | `¢ @C # L A, R GG, M R GG, J P C, &, K, M, ¢ @NNI #` | \[c\] = 1, 0.77, -0.77, 10 / 3, π, +, -, \[etc.\] |
| 29 | `¢ @NNE # L B & ¢ @B #` | \[circumference of the circle\] = 2 π \[b\] |
| 29 | `¢ @NNF # L & ¢ @B # Y B` | \[area of the circle\] = π \[b\] ^ 2 |
| 29 | `¢ @NAN # L B ¢ @C # K B ¢ @D #` | \[perimeter of the rectangle\] = 2 \[c\] + 2 \[d\] |
| 29 | `¢ @NAA # L ¢ @C # O ¢ @D #` | \[area of the rectangle\] = \[c\] x \[d\] |
| 30 | `¢ @NNE # L ¢ @NAB #, ¢ @NAC #` | \[circumference of the circle\] = \[perimeter\], \[circle\] |
| 30 | `¢ @NNF # L ¢ @NAD #, ¢ @NAC #` | \[area of the circle\] = \[area\], \[circle\] |
| 30 | `¢ @NAN # L ¢ @NAB #, ¢ @NAE #` | \[perimeter of the rectangle\] = \[perimeter\], \[rectangle\] |
| 30 | `¢ @NAA # L ¢ @NAD #, ¢ @NAE #` | \[area of the rectangle\] = \[area\], \[rectangle\] |

</details>

**The author's two questions** (footnote 5, answered on journal p. 109), read with the same key. `[TRUE ?]` is "true?": is it so?

| Question | Signals | Reading |
|---|---|---|
| Fermat | `¢ @A # Y ¢ @D # K ¢ @B # Y ¢ @D # L ¢ @C # Y ¢ @D #` | \[a\] ^ \[d\] + \[b\] ^ \[d\] = \[c\] ^ \[d\] |
| Fermat | `¢ @D # L B` | \[d\] = 2 |
| Fermat | `¢ @NNB #` | \[TRUE\] |
| Fermat | `¢ @D # L C, D, E, ¢ @NNI #` | \[d\] = 3, 4, 5, \[etc.\] |
| Fermat | `¢ @NNB NNA #` | \[TRUE ?\] |
| Goldbach | `B ¢ @A #` | 2 \[a\] |
| Goldbach | `B ¢ @A # L ¢ @B #` | 2 \[a\] = \[b\] |
| Goldbach | `¢ @B # T B` | \[b\] &gt; 2 |
| Goldbach | `¢ @B # L ¢ @C # K ¢ @D #` | \[b\] = \[c\] + \[d\] |
| Goldbach | `¢ @C # L ¢ @NND #, ¢ @D # L ¢ @NND #` | \[c\] = \[prime number\], \[d\] = \[prime number\] |
| Goldbach | `¢ @NNB NNA #` | \[TRUE ?\] |

### Campaigne's 31 series

**The key.** Prefix notation: the operator comes first, and nothing separates the words. `x`, `y` are numbers, `p`, `q` statements, `s` a set.

| Signal | Meaning |
|---|---|
| `A B C D E F G` | the digits 1 to 7 |
| `N` | 0 |
| `J` | 8, a number outside the digit set |
| `L x y` | x = y (also: equivalent statements, equal sets) |
| `K x y` | x + y |
| `M x y` | x - y |
| `O x y` | x \* y |
| `P x y` | x / y |
| `R x y` | x to the power y |
| `U x y` | x &lt; y (strict) |
| `Q p` | not p; on a set, its complement |
| `S p` | it is true that p |
| `H p q` | p implies q |
| `digits + T` | a numeral in base 8 |
| `letters + V` | a word: variable or name |
| `UV p q` | p or q; on sets, the INTERSECTION |
| `TV p q` | p and q; on sets, the UNION; on numbers, "x and y" named together |
| `HV p q` | p if and only if q |
| `NKV x s` | x is a member of s (also: s contains the number set x) |
| `JNV x s` | x is contained in s (subset; member when x is a single object) |
| `JAV, JOV, JEV` | the natural numbers (0 included), the rationals, the reals |
| `JBV, JCV` | names of sequences |
| `NLV s` | the limit of the sequence s |
| `digits + STV` | the set whose members are those digits |
| `CHAV` | the periodic table |
| `JRn V, JOn V, BLn V` | period n, column n, element of atomic number n (n in octal) |
| `KSPV` | unknown: occurs once |

**The plain text.** Series 1 and 2, then the 260 statements of series 3 to 31: 253 are true as printed, 3 are true once a one-letter garble is corrected, 3 are false as written and 1 cannot be decided. The last three kinds are marked. The statements are shown as printed; the reading of a garbled one is that of its correction. Words are shown without their final `V`, so `AV` is a and `CHAV` is CHA. In series 31, `BL`*n* is the element of atomic number *n*, `JR`*n* a period and `JO`*n* a column.

<details>
<summary>All 31 series, statement by statement (267 rows)</summary>

| Series | Statement | Reading |
|---|---|---|
| 1 | `ABCDEFGHJKLMNOPQRSTUV` | the 21 letters of the alphabet |
| 2 | `AA,B` | 2 strokes, then the letter for 2 |
| 2 | `AAA,C` | 3 strokes, then the letter for 3 |
| 2 | `AAAA,D` | 4 strokes, then the letter for 4 |
| 2 | `AAAAA,E` | 5 strokes, then the letter for 5 |
| 2 | `AAAAAA,F` | 6 strokes, then the letter for 6 |
| 2 | `AAAAAAA,G` | 7 strokes, then the letter for 7 |
| 3 | `LAA` | 1 = 1 |
| 3 | `LBB` | 2 = 2 |
| 3 | `LCC` | 3 = 3 |
| 3 | `LDD` | 4 = 4 |
| 3 | `LEE` | 5 = 5 |
| 3 | `LFF` | 6 = 6 |
| 3 | `LGG` | 7 = 7 |
| 4 | `LBKAA` | 2 = (1 + 1) |
| 4 | `LCKBA` | 3 = (2 + 1) |
| 4 | `LCKAB` | 3 = (1 + 2) |
| 4 | `LDKCA` | 4 = (3 + 1) |
| 4 | `LDKBB` | 4 = (2 + 2) |
| 4 | `LDKAC` | 4 = (1 + 3) |
| 4 | `LEKDA` | 5 = (4 + 1) |
| 4 | `LEKCB` | 5 = (3 + 2) |
| 4 | `LEKBC` | 5 = (2 + 3) |
| 4 | `LEKAD` | 5 = (1 + 4) |
| 4 | `LFKEA` | 6 = (5 + 1) |
| 4 | `LFKDB` | 6 = (4 + 2) |
| 4 | `LFKCC` | 6 = (3 + 3) |
| 4 | `LFKBD` | 6 = (2 + 4) |
| 4 | `LFKAE` | 6 = (1 + 5) |
| 5 | `LFKAKBC` | 6 = (1 + (2 + 3)) |
| 5 | `LFKCKBA` | 6 = (3 + (2 + 1)) |
| 5 | `LGKAKBD` | 7 = (1 + (2 + 4)) |
| 5 | `LGKCKAC` | 7 = (3 + (1 + 3)) |
| 5 | `LKAKBCKKABC` | (1 + (2 + 3)) = ((1 + 2) + 3) |
| 6 | `LAMBA` | 1 = (2 − 1) |
| 6 | `LBMCA` | 2 = (3 − 1) |
| 6 | `LAMCB` | 1 = (3 − 2) |
| 6 | `LCMDA` | 3 = (4 − 1) |
| 6 | `LBMDB` | 2 = (4 − 2) |
| 6 | `LAMDC` | 1 = (4 − 3) |
| 6 | `LDMEA` | 4 = (5 − 1) |
| 6 | `LCMEB` | 3 = (5 − 2) |
| 6 | `LBMEC` | 2 = (5 − 3) |
| 6 | `LAMED` | 1 = (5 − 4) |
| 7 | `LNMAA` | 0 = (1 − 1) |
| 7 | `LNMBB` | 0 = (2 − 2) |
| 7 | `LNMCC` | 0 = (3 − 3) |
| 7 | `LNMDD` | 0 = (4 − 4) |
| 7 | `LNMEE` | 0 = (5 − 5) |
| 7 | `LNMFF` | 0 = (6 − 6) |
| 7 | `LNMGG` | 0 = (7 − 7) |
| 8 | `LAOAA` | 1 = (1 × 1) |
| 8 | `LNONA` | 0 = (0 × 1) |
| 8 | `LBOAB` | 2 = (1 × 2) |
| 8 | `LBOBA` | 2 = (2 × 1) |
| 8 | `LNONB` | 0 = (0 × 2) |
| 8 | `LNOBN` | 0 = (2 × 0) |
| 8 | `LDOBB` | 4 = (2 × 2) |
| 8 | `LDOAD` | 4 = (1 × 4) |
| 8 | `LFOAF` | 6 = (1 × 6) |
| 8 | `LFOBC` | 6 = (2 × 3) |
| 9 | `LFOAOBC` | 6 = (1 × (2 × 3)) |
| 9 | `LFOCOBA` | 6 = (3 × (2 × 1)) |
| 9 | `LFOBOCA` | 6 = (2 × (3 × 1)) |
| 9 | `LODOEFOODEF` | (4 × (5 × 6)) = ((4 × 5) × 6) |
| 10 | `LDRBB` | 4 = (2^2) |
| 10 | `LBRBA` | 2 = (2^1) |
| 10 | `LARBN` | 1 = (2^0) |
| 10 | `LCRCA` | 3 = (3^1) |
| 10 | `LARCN` | 1 = (3^0) |
| 11 | `LRBCKDD` | (2^3) = (4 + 4) |
| 11 | `LRBCKAG` | (2^3) = (1 + 7) |
| 11 | `LRBCOBD` | (2^3) = (2 × 4) |
| 11 | `LRBBD` | (2^2) = 4 |
| 12 | `LRCBKDE` | (3^2) = (4 + 5) |
| 12 | `LRCBOCC` | (3^2) = (3 × 3) |
| 13 | `LJRBC` | 8 = (2^3) |
| 13 | `LJKAG` | 8 = (1 + 7) |
| 13 | `LKJAOCC` | (8 + 1) = (3 × 3) |
| 13 | `LKJARCB` | (8 + 1) = (3^2) |
| 14 | `LBPJD` | 2 = (8 ÷ 4) |
| 14 | `LDPJB` | 4 = (8 ÷ 2) |
| 14 | `LAPCC` | 1 = (3 ÷ 3) |
| 14 | `LCPFB` | 3 = (6 ÷ 2) |
| 15 | `UAB` | 1 &lt; 2 |
| 15 | `UBC` | 2 &lt; 3 |
| 15 | `UCD` | 3 &lt; 4 |
| 15 | `UEJ` | 5 &lt; 8 |
| 15 | `UFJ` | 6 &lt; 8 |
| 15 | `UGJ` | 7 &lt; 8 |
| 15 | `URBCRCB` | (2^3) &lt; (3^2) |
| 16 | `QLNA` | not(0 = 1) |
| 16 | `QLAC` | not(1 = 3) |
| 16 | `QLAKAA` | not(1 = (1 + 1)) |
| 16 | `QLNOAA` | not(0 = (1 × 1)) |
| 16 | `QLRBBB` | not((2^2) = 2) |
| 16 | `QUBB` | not(2 &lt; 2) |
| 16 | `QHLAALAB` | not((1 = 1) ⇒ (1 = 2)) |
| 16 | `QQLCC` | not(not(3 = 3)) |
| 16 | `QUJG` | not(8 &lt; 7) |
| 17 | `SLAA` | TRUE: 1 = 1 |
| 17 | `SUAB` | TRUE: 1 &lt; 2 |
| 17 | `SLBKAA` | TRUE: 2 = (1 + 1) |
| 17 | `SLAOAA` | TRUE: 1 = (1 × 1) |
| 17 | `SLNMAA` | TRUE: 0 = (1 − 1) |
| 17 | `SHLFOAFLAPFF` | TRUE: (6 = (1 × 6)) ⇒ (1 = (6 ÷ 6)) |
| 17 | `SHLAALBB` | TRUE: (1 = 1) ⇒ (2 = 2) |
| 18 | `LATA` | 1 = 1 |
| 18 | `LBTKATA` | 2 = (1 + 1) |
| 18 | `LETKBTCT` | 5 = (2 + 3) |
| 18 | `LFTOCTBT` | 6 = (3 × 2) |
| 18 | `LGTG` | 7 = 7 |
| 18 | `LANTJ` | 8 = 8 |
| 19 | `LABCTKOARJBKOBRJAC` | 83 = ((1 × (8^2)) + ((2 × (8^1)) + 3)) |
| 19 | `LCBATKOCRJBKOBRJAOARJN` | 209 = ((3 × (8^2)) + ((2 × (8^1)) + (1 × (8^0)))) |
| 19 | `LDEFGTKKODRJCOERJBKOFRJAOGRJN` | 2423 = (((4 × (8^3)) + (5 × (8^2))) + ((6 × (8^1)) + (7 × (8^0)))) |
| 20 | `HLJKAAVLGAV` | (8 = (1 + a)) ⇒ (7 = a) |
| 20 | `HLAATRCAVLBAV` | (9 = (3^a)) ⇒ (2 = a) |
| 20 | `HLCAVLAATRAVB` | (3 = a) ⇒ (9 = (a^2)) |
| 20 | `HLEAVLFKAAV` | (5 = a) ⇒ (6 = (1 + a)) |
| 20 | `HLCKAGOVLBGOV` | (3 = (1 + go)) ⇒ (2 = go) |
| 20 | `HLFOBSOVLCSOV` | (6 = (2 × so)) ⇒ (3 = so) |
| 20 | `HLCDOVLAATRDOVB` | (3 = do) ⇒ (9 = (do^2)) |
| 20 | `SLKAVPVKPVAV` | TRUE: (a + p) = (p + a) |
| 20 | `SLOAVPVOPVAV` | TRUE: (a × p) = (p × a) |
| 20 | `SLKAVKPVTVKKAVPVTV` | TRUE: (a + (p + t)) = ((a + p) + t) |
| 20 | `SLOAVOPVSVOOAVPVSV` | TRUE: (a × (p × s)) = ((a × p) × s) |
| 20 | `HQLAVBVQLMAVBVMBVAV` | not(a = b) ⇒ not((a − b) = (b − a)) |
| 20 | `HQLAVBVQLRAVBVRBVAV` | not(a = b) ⇒ not((a^b) = (b^a)) — **false as written**; counterexample: a=2, b=4 |
| 21 | `HLNKBMRDDDVBODDDVCUVLADDDVLBDDDV` | (0 = (2 + ((ddd^2) − (ddd × 3)))) ⇒ ((1 = ddd) or (2 = ddd)) |
| 21 | `HUVLADVLMNADVLARDVB` | ((1 = d) or ((0 − 1) = d)) ⇒ (1 = (d^2)) |
| 21 | `HUVLABVLNBVLNMBVRBVB` | ((1 = b) or (0 = b)) ⇒ (0 = (b − (b^2))) |
| 21 | `SUVLAVBVQLAVBV` | TRUE: (a = b) or not(a = b) |
| 21 | `SUVUAVBVUBVAV` | TRUE: (a &lt; b) or (b &lt; a) — **false as written**; counterexample: a=-3, b=-3 |
| 22 | `QTVUAVBVUBVAV` | not((a &lt; b) and (b &lt; a)) |
| 22 | `QTVLAVBVQLAVBV` | not((a = b) and not(a = b)) |
| 22 | `HTVLRAVBDUNAVLAVB` | (((a^2) = 4) and (0 &lt; a)) ⇒ (a = 2) |
| 22 | `HQUAVBVUVUBVAVLBVAV` | not(a &lt; b) ⇒ ((b &lt; a) or (b = a)) |
| 22 | `SHQTVGVHVUVQGVQHV` | TRUE: not(g and h) ⇒ (not(g) or not(h)) |
| 22 | `SHQUVGVHVTVQGVQHV` | TRUE: not(g or h) ⇒ (not(g) and not(h)) |
| 22 | `LUVAVUVBVCVUVUVAVBVCV` | (a or (b or c)) ⇔ ((a or b) or c) |
| 22 | `LTVAVTVBVCVTVTVAVBVCV` | (a and (b and c)) ⇔ ((a and b) and c) |
| 22 | `LTVAVUVBVCVUVTVAVBVTVAVCV` | (a and (b or c)) ⇔ ((a and b) or (a and c)) |
| 22 | `LUVAVTVBVCVTVUVAVBVUVAVCV` | (a or (b and c)) ⇔ ((a or b) and (a or c)) |
| 23 | `JNVUVBAVCAVBAV` | (ba ∩ ca) ⊆ ba |
| 23 | `JNVBAVTVBAVCAV` | ba ⊆ (ba ∪ ca) |
| 23 | `JNVUVBAVCAVTVBAVCAV` | (ba ∩ ca) ⊆ (ba ∪ ca) |
| 23 | `HJNVBAVCAVLBAVUVBAVCAV` | (ba ⊆ ca) ⇒ (ba = (ba ∩ ca)) |
| 23 | `HJNVBAVCAVLCAVTVBAVCAV` | (ba ⊆ ca) ⇒ (ca = (ba ∪ ca)) |
| 23 | `HTVJNVBAVCAVJNVCAVBAVLBAVCAV` | ((ba ⊆ ca) and (ca ⊆ ba)) ⇒ (ba = ca) |
| 23 | `HJNVBAVCAVJNVQCAVQBAV` | (ba ⊆ ca) ⇒ (∁ca ⊆ ∁ba) |
| 23 | `SHTVJNVBAVCAVJNVCAVDAVJNVBAVDAV` | TRUE: ((ba ⊆ ca) and (ca ⊆ da)) ⇒ (ba ⊆ da) |
| 24 | `NKVAJAV` | 1 ∈ ℕ |
| 24 | `NKVBJAV` | 2 ∈ ℕ |
| 24 | `NKVCJAV` | 3 ∈ ℕ |
| 24 | `NKVDJAV` | 4 ∈ ℕ |
| 24 | `NKVEJAV` | 5 ∈ ℕ |
| 24 | `NKVFJAV` | 6 ∈ ℕ |
| 24 | `NKVGJAV` | 7 ∈ ℕ |
| 24 | `NKVAATJAV` | 9 ∈ ℕ |
| 24 | `NKVABTJAV` | 10 ∈ ℕ |
| 24 | `HNKVAVJAVNKVKAVAJAV` | (a ∈ ℕ) ⇒ ((a + 1) ∈ ℕ) |
| 25 | `NKVTVABJAV` | (1 and 2) ∈ ℕ |
| 25 | `NKVTVTVABCJAV` | (1 and 2 and 3) ∈ ℕ |
| 25 | `NKVTVADTAGTJAV` | (12 and 15) ∈ ℕ |
| 25 | `NKVTVTVGGTANNTANATJAV` | (63 and 64 and 65) ∈ ℕ |
| 25 | `HTVJNVAVNMVJNVBVNMVJNVTVAVBVNMV` | ((a ∈ nm) and (b ∈ nm)) ⇒ ((a and b) ∈ nm) |
| 25 | `NKVNJAV` | 0 ∈ ℕ |
| 25 | `NKVJJAV` | 8 ∈ ℕ |
| 25 | `NKVRJBJAV` | (8^2) ∈ ℕ |
| 25 | `NKVRJCJAV` | (8^3) ∈ ℕ |
| 25 | `NKVRJDJAV` | (8^4) ∈ ℕ |
| 25 | `NKVRJJJAV` | (8^8) ∈ ℕ |
| 25 | `NKVRJANTJAV` | (8^8) ∈ ℕ |
| 25 | `NKVRJANNTJAV` | (8^64) ∈ ℕ |
| 25 | `NKVRJANNNTJAV` | (8^512) ∈ ℕ |
| 25 | `HNKVBVJAVNKVRJBVJAV` | (b ∈ ℕ) ⇒ ((8^b) ∈ ℕ) |
| 25 | `HNKVTVBVCVJAVNKVKBVCVJAV` | ((b and c) ∈ ℕ) ⇒ ((b + c) ∈ ℕ) |
| 25 | `HNKVTVBVCVJAVNKVOBVCVJAV` | ((b and c) ∈ ℕ) ⇒ ((b × c) ∈ ℕ) |
| 25 | `HNKVTVBVCVJAVNKVRBVCVJAV` | ((b and c) ∈ ℕ) ⇒ ((b^c) ∈ ℕ) |
| 25 | `QNKVPABJAV` | not((1 ÷ 2) ∈ ℕ) |
| 25 | `QNKVMABJAV` | not((1 − 2) ∈ ℕ) |
| 25 | `QNKVMNCJAV` | not((0 − 3) ∈ ℕ) |
| 25 | `QNKVPGFJAV` | not((7 ÷ 6) ∈ ℕ) |
| 26 | `NKVJAVJOV` | ℕ ⊂ ℚ |
| 26 | `NKVMNAJOV` | (0 − 1) ∈ ℚ |
| 26 | `HNKVMNBVJAVNKVBVJOV` | ((0 − b) ∈ ℕ) ⇒ (b ∈ ℚ) |
| 26 | `NKVPABJOV` | (1 ÷ 2) ∈ ℚ |
| 26 | `HNKVTVAVBVJOVNKVMAVBVJOV` | ((a and b) ∈ ℚ) ⇒ ((a − b) ∈ ℚ) |
| 26 | `HTVNKVTVAVBVJOVQLNBVNKVPAVBVJOV` | (((a and b) ∈ ℚ) and not(0 = b)) ⇒ ((a ÷ b) ∈ ℚ) |
| 26 | `QNKVPANJAV` | not((1 ÷ 0) ∈ ℕ) |
| 26 | `QNKVPANJOV` | not((1 ÷ 0) ∈ ℚ) |
| 26 | `SLOPAVBVPCVDVPOAVCVOBVDV` | TRUE: ((a ÷ b) × (c ÷ d)) = ((a × c) ÷ (b × d)) |
| 26 | `SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN` | TRUE: ((a × d) &lt; (b × c)) ⇒ ((a ÷ b) &lt; (ac ÷ d)) \[given not((b × d) = 0)\] — **false as written**; counterexample: ac=-1, a=-1, b=-2, c=-2, d=-2 |
| 26 | `HNKVAVJAVUMNAAV` | (a ∈ ℕ) ⇒ ((0 − 1) &lt; a) |
| 27 | `HTVHAVBVHBVAVHVAVBV` | ((a ⇒ b) and (b ⇒ a)) ⇒ (a ⇔ b) |
| 27 | `HHVAVBVTVHAVBVHBVAV` | (a ⇔ b) ⇒ ((a ⇒ b) and (b ⇒ a)) |
| 27 | `HVHVAVBVTVHAVBVHBVAV` | (a ⇔ b) ⇔ ((a ⇒ b) and (b ⇒ a)) |
| 28 | `HLRGVBCQNKVGVJOV` | ((g^2) = 3) ⇒ not(g ∈ ℚ) |
| 28 | `HLRGVBBQNKVGVJOV` | ((g^2) = 2) ⇒ not(g ∈ ℚ) |
| 28 | `HLRGVBEQNKVGVJOV` | ((g^2) = 5) ⇒ not(g ∈ ℚ) |
| 28 | `HLRGVBENKVGVJEV` | ((g^2) = 5) ⇒ (g ∈ ℝ) |
| 28 | `NKVJOVJEV` | ℚ ⊂ ℝ |
| 28 | `NKVJAVJEV` | ℕ ⊂ ℝ |
| 28 | `HLRGVBMNAQNKVGVJEV` | ((g^2) = (0 − 1)) ⇒ not(g ∈ ℝ) |
| 29 | `NKVMARBMNAJBV` | 1 − (2^(0 − 1)) = 1/2 is in sequence JB |
| 29 | `NKVMARCMNAJBV` | 1 − (3^(0 − 1)) = 2/3 is in sequence JB |
| 29 | `NKVMARDMNAJBV` | 1 − (4^(0 − 1)) = 3/4 is in sequence JB |
| 29 | `NKVMARNVMNAJBV` | 1 − (n^(0 − 1)) is in sequence JB (the general term) |
| 29 | `LNLVJBVA` | lim sequence JB = 1 \[general term at n = 10^2, 10^4, 10^6: 0.990000, 0.999900, 0.999999\] |
| 29 | `NKVPAAJCV` | 1 ÷ 1 = 1 is in sequence JC |
| 29 | `NKVPABJCV` | 1 ÷ 2 = 1/2 is in sequence JC |
| 29 | `NKVPACJCV` | 1 ÷ 3 = 1/3 is in sequence JC |
| 29 | `NKVPANVJCV` | 1 ÷ n is in sequence JC (the general term) |
| 29 | `LNLVJCVN` | lim sequence JC = 0 \[general term at n = 10^2, 10^4, 10^6: 0.010000, 0.000100, 0.000001\] |
| 29 | `NKVRMAPABBJBV` | (1 − (1 ÷ 2))^2 = 1/4 is in sequence JB |
| 29 | `NKVRMAPACCJBV` | (1 − (1 ÷ 3))^3 = 8/27 is in sequence JB |
| 29 | `NKVRMAPADDJBV` | (1 − (1 ÷ 4))^4 = 81/256 is in sequence JB |
| 29 | `NKVRMAPARJANNTRJANNTJBV` | (1 − (1 ÷ (8^64)))^(8^64) is in sequence JB |
| 29 | `NKVRMAPANVNVJBV` | (1 − (1 ÷ n))^n is in sequence JB (the general term) |
| 29 | `NKVNLVJBVJEV` | (lim sequence JB) ∈ ℝ \[n = 10^2, 10^4, 10^6: 0.366032, 0.367861, 0.367879 → 1/e = 0.367879\] |
| 30 | `JNVAJAV` | 1 ∈ ℕ |
| 30 | `JNVBJAV` | 2 ∈ ℕ |
| 30 | `JNVCJAV` | 3 ∈ ℕ |
| 30 | `JNVABCSTVJAV` | {1, 2, 3} ⊆ ℕ |
| 30 | `HJNVAVABCDSTVJNVAVJAV` | (a ∈ {1, 2, 3, 4}) ⇒ (a ∈ ℕ) |
| 30 | `LUVABGDESTVDEFGSTVDESTV` | ({1, 2, 3, 4, 5} ∩ {4, 5, 6, 7}) = {4, 5} — *GARBLE: G is printed for C in the first set, which makes the statement false; section 30 of the 1969 key reads "12345", so read ABCDE* |
| 30 | `LTVABCDESTVDEFGSTVABCDEFGSTV` | ({1, 2, 3, 4, 5} ∪ {4, 5, 6, 7}) = {1, 2, 3, 4, 5, 6, 7} |
| 31 | `JNVJRAVCHAV` | JR1 ∈ CHA |
| 31 | `JNVJRBVCHAV` | JR2 ∈ CHA |
| 31 | `JNVJRGVCHAV` | JR7 ∈ CHA |
| 31 | `JNVJRAVJRBVJRCVJRDVJREVJRFVJRGVSTVCHAV` | {JR1 ... JR7} ⊆ CHA (7 words, numbered 1 to 7 without a gap) |
| 31 | `JNVJOAVCHAV` | JO1 ∈ CHA |
| 31 | `JNVJOBVCHAV` | JO2 ∈ CHA |
| 31 | `JNVJOBBVCHAV` | JO18 ∈ CHA |
| 31 | `JNVJOAVJOBVJOCVJODVJOEVJOFVJOGVJOANVJOAAVJOABVJOACVJOADVJOAEVJOAFVJOAGVJOBNVJOBAVJOBBVSTVCHAV` | {JO1 ... JO18} ⊆ CHA (18 words, numbered 1 to 18 without a gap) |
| 31 | `HTVUNAVUAVBBTJNVJOAVVCHAV` | (0 &lt; a and a &lt; 18) ⇒ JO\[a\] ∈ CHA (a variable index inside a word: JO·AV·V) — *strict bound: the rule covers JO1 to JO17; JO18 is asserted separately (JNVJOBBVCHAV)* |
| 31 | `JNVBLAVJRAV` | BL1 ∈ JR1 \[H, Z = 1, period 1\] |
| 31 | `JNVBLBVJRAV` | BL2 ∈ JR1 \[He, Z = 2, period 1\] |
| 31 | `JNVBLCVJRBV` | BL3 ∈ JR2 \[Li, Z = 3, period 2\] |
| 31 | `JNVBLDVJRBV` | BL4 ∈ JR2 \[Be, Z = 4, period 2\] |
| 31 | `JNVBLABVJRBV` | BL10 ∈ JR2 \[Ne, Z = 10, period 2\] |
| 31 | `HVTVQUAVCQUABTAVJNVBLAVVJRBV` | (not(a &lt; 3) and not(10 &lt; a)) ⇔ BL\[a\] ∈ JR2 \[period 2 really is Z = 3 to 10\] |
| 31 | `HVTVQUAVACTQUBBTAVJNVBLAVVJRCV` | (not(a &lt; 11) and not(18 &lt; a)) ⇔ BL\[a\] ∈ JR3 \[period 3 really is Z = 11 to 18\] |
| 31 | `HVTVQUAVBCTQUDDTAVJNVBLAVVJRDV` | (not(a &lt; 19) and not(36 &lt; a)) ⇔ BL\[a\] ∈ JR4 \[period 4 really is Z = 19 to 36\] |
| 31 | `HVTVQAVDETQUFFTAVJNVBLAVVJREV` | (not(a &lt; 37) and not(54 &lt; a)) ⇔ BL\[a\] ∈ JR5 \[period 5 really is Z = 37 to 54\] — *GARBLE: a U is missing (QAV... instead of QUAV...)* |
| 31 | `HVTVQUAVFGTQUABFTAVJNVBLAVVJRFV` | (not(a &lt; 55) and not(86 &lt; a)) ⇔ BL\[a\] ∈ JR6 \[period 6 really is Z = 55 to 86\] |
| 31 | `HVTVQUAVABGTQUADBTAVJNVBLAVVJRGV` | (not(a &lt; 87) and not(98 &lt; a)) ⇔ BL\[a\] ∈ JR7 \[period 7 really is Z = 87 to 98\] |
| 31 | `JNVBLAVBLCVBLACVBLBCVBLDEVBLFGVBLABGVSTVJOAV` | {H, Li, Na, K, Rb, Cs, Fr} ⊆ JO1 \[IA: H and the alkali metals\] |
| 31 | `JNVBLBVBLDVBLADVBLBDVBLDFVBLGNVBLACNVSTVJOBV` | {He, Be, Mg, Ca, Sr, Ba, Ra} ⊆ JO2 \[IIA: He and the alkaline earths\] |
| 31 | `JNVBLEVBLAEVBLCGVBLFAVBLABAVSTVJOCV` | {B, Al, Ga, In, Tl} ⊆ JO3 \[IIIA\] |
| 31 | `JNVTVTVTVTVBLFVBLAFVBLDNVBLFBVBLABBVSTVJODV` | {C, Si, Ge, Sn, Pb} ⊆ JO4 \[IVA\] — *mixed syntax: both TV...TV and STV are used (redundant)* |
| 31 | `JNVBLGVBLAGVBLDAVBLFCVBLABCVSTVJOEV` | {N, P, As, Sb, Bi} ⊆ JO5 \[VA\] |
| 31 | `JNVBLANNBLBNVBLDBVBLFDVBLABDVSTVJOFV` | {O, S, Se, Te, Po} ⊆ JO6 \[VIA\] — *GARBLE: BLANN has no final V (its last symbol was keyed instead of V); as it stands it is BL64 = Gd, already in JO9; read BLANV = BL8 = O* |
| 31 | `JNVBLAAVBLBAVBLDCVBLFEVBLABEVSTVJOGV` | {F, Cl, Br, I, At} ⊆ JO7 \[VIIA: halogens\] |
| 31 | `JNVBLABVBLBBVBLDDVBLFFVBLABFVSTVJOANV` | {Ne, Ar, Kr, Xe, Rn} ⊆ JO8 \[noble gases Ne to Rn\] |
| 31 | `JNVBLBEVBLDGVBLGAVBLGBVBLGCVBLGDVBLGEVBLGFVBLGGVBLANNVBLANAVBLANBVBLANCVBLANDVBLANEVBLANFVBLANGVBLACAVBLACBVBLACCVBLACDVBLACEVBLACFVBLACGVBLADNVBLADAVBLADBVSTVJOAAV` | {Sc, Y, La, Ce, Pr, Nd, Pm, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu, Ac, Th, Pa, U, Np, Pu, Am, Cm, Bk, Cf} ⊆ JO9 \[IIIB with the lanthanides and actinides\] |
| 31 | `JNVTVTVBLBFVBLENVBLAANVJOABV` | {Ti, Zr, Hf} ⊆ JO10 \[IVB\] |
| 31 | `JNVBLBGVBLEAVBLAAAVSTVJOACV` | {V, Nb, Ta} ⊆ JO11 \[VB\] |
| 31 | `JNVBLCNVBLEBVBLAABVSTVJOADV` | {Cr, Mo, W} ⊆ JO12 \[VIB\] |
| 31 | `JNVBLCAVBLECVBLAACVSTVJOAEV` | {Mn, Tc, Re} ⊆ JO13 \[VIIB\] |
| 31 | `JNVBLCBVBLEDVBLAADVSTVJOAFV` | {Fe, Ru, Os} ⊆ JO14 \[VIII (Fe)\] |
| 31 | `JNVBLCCVBLEEVBLAAEVSTVJOAGV` | {Co, Rh, Ir} ⊆ JO15 \[VIII (Co)\] |
| 31 | `JNVBLCDVBLEFVBLAAFVSTVJOBNV` | {Ni, Pd, Pt} ⊆ JO16 \[VIII (Ni)\] |
| 31 | `JNVBLCEVBLEGVBLAAGVSTVJOBAV` | {Cu, Ag, Au} ⊆ JO17 \[IB\] |
| 31 | `JNVBLCFVBLFNVBLABNVSTVJOBBV` | {Zn, Cd, Hg} ⊆ JO18 \[IIB\] |
| 31 | `JNVCHAVKSPV` | CHA ∈ KSP (KSP occurs nowhere else: its meaning cannot be determined) |

</details>

**The periodic table of series 31**, rebuilt from the statements alone. Rows are the periods `JR1` to `JR7`; columns are `JO1` to `JO18` in the message's own order.

```text
     JO1 JO2 JO3 JO4 JO5 JO6 JO7 JO8 JO9 JO10JO11JO12JO13JO14JO15JO16JO17JO18
JR1  H   He  ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·
JR2  Li  Be  B   C   N   O   F   Ne  ·   ·   ·   ·   ·   ·   ·   ·   ·   ·
JR3  Na  Mg  Al  Si  P   S   Cl  Ar  ·   ·   ·   ·   ·   ·   ·   ·   ·   ·
JR4  K   Ca  Ga  Ge  As  Se  Br  Kr  Sc  Ti  V   Cr  Mn  Fe  Co  Ni  Cu  Zn
JR5  Rb  Sr  In  Sn  Sb  Te  I   Xe  Y   Zr  Nb  Mo  Tc  Ru  Rh  Pd  Ag  Cd
JR6  Cs  Ba  Tl  Pb  Bi  Po  At  Rn  La… Hf  Ta  W   Re  Os  Ir  Pt  Au  Hg
JR7  Fr  Ra  ·   ·   ·   ·   ·   ·   Ac… ·   ·   ·   ·   ·   ·   ·   ·   ·
(JO9, periods 6 and 7: La to Lu, Z = 57-71, and Ac to Cf, Z = 89-98, share one cell each)
```
<!-- solutions:end -->

## What was already published, and what is new here

We searched for earlier solutions in December 2026. The search was limited (see
[docs/prior-work.md](docs/prior-work.md) for what was read and what could not be opened),
so "new" below means "we found no earlier publication", not "certainly first".

**Already published**

- The interpretation of Oliver's picture: it is in Callimahos's article. We did not search
  for earlier printed accounts of it.
- Callimahos's key, his 15 code words and his two sample questions: journal p. 109, hosted
  by NSA. The compilation this work started from lacks that page, so the key here was
  found independently; it adds nothing to the author's key.
- Campaigne's key (1969), including the garbles he flagged himself (the stray `A` in series
  26; in series 31 a repeated `N`, which is the garble `BLANN`), his doubt about `JNV` and,
  in section 22, the reading of `U` as strict `<`.
- An independent reading of Campaigne's messages by Doug Webber (2013), who identified
  `JR` as the period and `JO` as the column of the periodic table, and the bound that stops
  at 17 instead of 18. He also lists the `BLANN` garble.

**Not found in any earlier publication**

- The 11 misprinted bits of Fig. 1, with their positions.
- A statement-by-statement reading of Callimahos's transmissions, checked by program.
- The blind searches. Callimahos's key is the only one consistent with his messages, up to
  the variants described above. For Campaigne, 11 of the 12 letters introduced in series 3
  to 17 have a single possible role; `H` and the connectives `UV`, `TV` and `HV` are settled
  by counting true statements. His other words were not searched blind.
- For Campaigne: the counterexample 2⁴ = 4² in series 20; the `G` printed for `C` in series
  30; the set words in series 30 contradicting the 1969 key's reading; the limit 1/e; 0 as a
  natural number; the fact that the corrected statement of series 26 is still false when
  just one of the two denominators is negative.

## Errors in the source documents

All are listed with positions in [docs/errata.md](docs/errata.md). In brief: 11 misprinted
bits and one word in Callimahos's article; in Campaigne's messages three false statements, four
one-letter garbles (one of them in a false statement) and two looser points; in his 1969 key
the five points discussed above and five smaller slips.

## How the checking works

Each message is turned into a list of statements. Each statement is parsed under a table
that maps symbols to roles, and then evaluated. Closed formulas are computed with exact
fractions, except where π, e or a root calls for floating point. Formulas with variables are
tested by substituting every combination of values from small domains (numbers, truth
values, sets). A statement counts as verified when it is true in every case that can be
computed, whatever type of value fits its variables. The blind searches run the same evaluator
over the other tables that a menu of roles allows. Finite checking is evidence, not proof; the
domains and tolerances are stated in [docs/method.md](docs/method.md).

## Limitations

- The messages were transcribed by hand from scans, and the pictogram bits were read from
  page images. They were then compared with the scans a second time, with the help of
  character recognition ([data/README.md](data/README.md#reliability)). A transcription error
  that happens to produce another true statement could still have escaped both readings.
- Uniqueness of the keys is relative to the role menus in the code (35 roles for
  Callimahos, 41 for Campaigne).
- One word, `KSPV` in Campaigne's last series, occurs once and cannot be determined, so the
  statement that contains it is counted neither as true nor as false. The 1969 key guesses a
  generalisation of "periodic table".
- We looked for a second layer (acrostics, counts that spell something) only superficially
  and found nothing.
- Oliver's original figure was not collated cell by cell with Callimahos's Fig. 2.

## Related messages

Other messages of the same kind, which this repository does not analyse, are listed in
[docs/prior-work.md](docs/prior-work.md#related-messages): Drake's 551-bit message (1961),
Ivan Bell's message (1960), the Cosmic Call primers (1999, 2003), the Busch–Reddick test
message (2009) and others. The Busch–Reddick message has a repository of its own, by the same
author and with the same method:
[busch-reddick-seti-message](https://github.com/electr0sm0g/busch-reddick-seti-message).

## Sources

- L. D. Callimahos, "Communication with Extraterrestrial Intelligence", *NSA Technical
  Journal*, Vol. XI, No. 1 (Winter 1966), pp. 79–86, solution on p. 109.
  [NSA copy](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/ufo/communication_with_et.pdf).
- H. H. Campaigne, "Extraterrestrial Intelligence", *NSA Technical Journal*, Vol. XI, No. 2
  (Spring 1966), pp. 101–102.
- H. H. Campaigne, "Key to the Extraterrestrial Messages", *NSA Technical Journal*,
  Vol. XIV, No. 1 (Winter 1969), pp. 13–23.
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
