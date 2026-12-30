# Callimahos's 30 transmissions

Source: L. D. Callimahos, "Communication with Extraterrestrial Intelligence", *NSA Technical
Journal* XI(1), Winter 1966, Fig. 3 (journal p. 84). The author's solution is on p. 109.

Programs: `python -m etdecode callimahos` and `python -m etdecode callimahos-blind`.
Output: [results/callimahos.txt](../results/callimahos.txt),
[results/callimahos_blind.txt](../results/callimahos_blind.txt).

## The message

Callimahos imagines 32 distinct radio signals and writes them as the letters A to Z and
the signs `* & $ ¢ # @`. Pauses of different lengths group the signals: adjacent symbols
form one group, a space is a longer pause, and `,` `;` `.` are longer still. The first
transmission sends the 32 symbols twice. The other 29 teach a language.

The transcription is in [data/callimahos_fig3.txt](../data/callimahos_fig3.txt).

## The key

| Symbol | Meaning | Symbol | Meaning |
|---|---|---|---|
| `A`–`I` | the digits 1 to 9 | `S` | ≠ |
| `J` | 10 as one symbol (also written `AN`) | `T` | > |
| `N` | 0 | `U` | < |
| `K` | + (also the positive sign) | `V` | ≈ |
| `M` | − (also the negative sign) | `W` `X` | ( ) |
| `L` | = | `Y` | power: `C Y B` = 3² |
| `O` | × | `Z` | root: `BE Z B` = the square root of 25 |
| `P` | ÷ | `*` | factorial, written after the number |
| `Q` | reciprocal, written before the number | `&` | π |
| `R` | decimal point | `$` | e |
| `¢` `#` | [ ], a second pair of brackets | `@` | marks a code word |

Numbers are decimal and positional. Operators stand between their operands, with the usual
precedence. Two factors written side by side are multiplied.

Code words are numbered with the message's own digits (`@NNA` is word 001):

| Word | Meaning | Word | Meaning | Word | Meaning |
|---|---|---|---|---|---|
| 001 | "?": the unknown asked for | 006 | area of the circle | 011 | area of the rectangle |
| 002 | true | 007 | radius | 012 | perimeter |
| 003 | false | 008 | volume of the sphere | 013 | circle |
| 004 | prime number | 009 | "and so on" | 014 | area |
| 005 | circumference of the circle | 010 | perimeter of the rectangle | 015 | rectangle |

`@` followed by a letter (`@A`, `@B`, …) is a variable.

### Agreement with the author

The key above was worked out from the cipher text, from a copy of the article that stops
at p. 86. It was compared with the author's p. 109 only afterwards. The two agree on all
32 symbols and all 15 code words. The author's wording differs in two places only: 001 is
"question" and 009 is "... (ellipsis)". His page prints 008 as "volume or sphere", an
evident slip for "of". The program prints both keys side by side.

## What each transmission teaches

| No. | Content | Example | Reading |
|---|---|---|---|
| 1 | the 32 symbols, twice | | |
| 2 | 1 to 10 by counting | `A A A, C` | three strokes: 3 |
| 3 | + and = | `F K D L J` | 6 + 4 = 10 |
| 4 | − and negative numbers | `E M G L M B` | 5 − 7 = −2 |
| 5 | zero | `F M F L N` | 6 − 6 = 0 |
| 6 | positional notation | `IN K C L IC` | 90 + 3 = 93 |
| 7 | × | `D O AN L DN` | 4 × 10 = 40 |
| 8 | ÷ | `J P E L B` | 10 ÷ 5 = 2 |
| 9 | reciprocal | `A P ANN L Q ANN` | 1 ÷ 100 = 1/100 |
| 10 | decimal fractions | `A R E M A L R E L E O Q J` | 1.5 − 1 = .5 = 5 × 1/10 |
| 11 | ≠ | `D K C S E K A` | 4 + 3 ≠ 5 + 1 |
| 12 | > and < | `J T I`; `J U AA` | 10 > 9; 10 < 11 |
| 13 | ≈ | `AN P C V CRC` | 10 ÷ 3 ≈ 3.3 |
| 14 | parentheses | `B W E K A X L W B O E X K W B O A X L B O F` | 2(5 + 1) = (2 × 5) + (2 × 1) = 2 × 6 |
| 15 | powers | `W D K A X Y B L BE` | (4 + 1)² = 25 |
| 16 | roots, with both signs | `BE Z B L KM E` | √25 = ±5 |
| 17 | factorial | `H * L DNCBN` | 8! = 40320 |
| 18 | π | `& P D L A M Q C K Q E M Q G K Q I M` | π/4 = 1 − 1/3 + 1/5 − 1/7 + 1/9 − … |
| 19 | e | `$ L A K Q W A * X K Q W B * X K Q W C * X K Q W D * X K` | e = 1 + 1/(1!) + 1/(2!) + 1/(3!) + 1/(4!) + … |
| 20 | square brackets | `B ¢ E K W D K C X # L B W E K G X` | 2[5 + (4 + 3)] = 2(5 + 7) |
| 21 | Euler's identity | `$ Y ¢ & O W M A X Z B # K A L N` | e^[π × √(−1)] + 1 = 0 |
| 22 | word 001 | `B K C L ¢ @NNA #; B K C L E` | 2 + 3 = ? ; 2 + 3 = 5 |
| 23 | words 002, 003 | `H U C; ¢ @NNC #` | 8 < 3 ; false |
| 24 | word 004 | `E, G, AA, AC, AG, ¢ @NND #` | 5, 7, 11, 13, 17: prime |
| 25–26 | circle and sphere | `¢ @NNH # L D O Q C O & ¢ @NNG # Y C` | volume of the sphere = 4 × 1/3 × π × radius³ |
| 27 | word 009 | `Q B K Q D K Q H K Q AF K Q CB K ¢ @NNI # L A` | 1/2 + 1/4 + 1/8 + 1/16 + 1/32 + … = 1 |
| 28 | variables | `C K ¢ @A # L G; ¢ @A # L D` | 3 + a = 7 ; a = 4 |
| 29 | rectangle | `¢ @NAA # L ¢ @C # O ¢ @D #` | area of the rectangle = c × d |
| 30 | definitions | `¢ @NNE # L ¢ @NAB #, ¢ @NAC #` | circumference of the circle = perimeter, circle |

Notes on the less obvious ones:

- **16.** The same expression `BE Z B` is set equal to 5, to −5 and to `KM E`, "plus or
  minus five". The two sign symbols written together form ±.
- **18 and 19.** Both series end with a dangling operator. That is how the message writes
  "and so on" before it has a word for it. The five terms sent for π/4 sum to 0.8349; the
  program sums two million terms and gets 0.7853980 against π/4 = 0.7853982. The second
  statement of each transmission gives the decimal value: `& V CRADAEI` is π ≈ 3.14159.
- **21.** The imaginary unit is written `W M A X Z B`, the square root of −1. The program
  evaluates the left side to zero within machine precision.
- **23.** Seven statements, each followed by a verdict. Four are false on purpose
  (2 + 4 = 5, 8 < 3, π ≈ 2.71828 and a wrong square), and the verdict is 003 exactly
  there.
- **24.** Word 004 is attached to 2, 3, 5, 7, 11, 13, 17 and 101. All are prime.
- **27.** Word 009 replaces the dangling operator: the five terms sum to 31/32, and the
  statement with "… + 009 = 1" is exact because the rest of the series is 1/32.
- **28.** After three equations in one unknown, each variable is given a range:
  `¢ @A # L A, R GG, M R GG, J P C, &, K, M, ¢ @NNI #`, that is "a = 1, .77, −.77, 10/3,
  π, positive, negative, and so on". A variable may be any number.
- **30.** Four compound words are defined by two simpler ones. The grid {perimeter, area}
  × {circle, rectangle} agrees with the formulas of 25 and 29.

## Verification

The program parses every statement under the key and evaluates it with exact rational
arithmetic where possible. It makes 120 checks:

| Transmissions | Checks | What is checked |
|---|---|---|
| 1–2 | 10 | the alphabet is sent twice identically; n identical strokes define the digit n |
| 3–17 | 78 | every statement is true |
| 18–21 | 9 | the terms sent are the first five of the series for π/4 and e, which converge to them; the decimal values, to the last digit printed; the bracket identities; Euler's identity |
| 22–24 | 5 | each question is followed by the same expression with its value; the seven verdicts match; the eight numbers labelled 004 are the first seven primes and one more |
| 25–26, 29 | 10 | the formulas hold with two sets of sample values |
| 27–28 | 7 | "and so on" equals the rest of the series; the announced solutions satisfy the equations; the three lists of values are the same and read as given above |
| 30 | 1 | the definitions agree with the formulas |

All 120 pass. As a control, exchanging the meanings of two symbols breaks many statements:

| Key | True statements in transmissions 3–17 (the 75 that contain no comma) |
|---|---|
| the key | 75 of 75 |
| `K` ↔ `M` (+ and −) | 46 |
| `K` ↔ `O` (+ and ×) | 40 |
| `O` ↔ `P` (× and ÷) | 58 |
| `T` ↔ `U` (> and <) | 67 |
| `L` ↔ `S` (= and ≠) | 11 |
| `Y` ↔ `Z` (power and root) | 63 |
| `L` ↔ `V` (= and ≈) | 71 |

## Blind search: is the key the only one?

`callimahos_blind` is given the cipher text, the digits defined by counting in transmission
2, and a menu of roles. It is not given the key.

- **Menu.** Each of the 21 unknown symbols may be the digit 0 or one of 34 roles: five
  additive operators (+, −, reversed −, max, min), four multiplicative ones (×, ÷, reversed
  ÷, mod), four power operators, seven relations (=, ≠, <, >, ≤, ≥, ≈), four prefix and
  two postfix functions, five constants (π, e, φ, √2, i), two brackets and the decimal
  point. The base may be anything from 2 to 16.
- **Requirement.** Each of the 90 statements without code words must parse and be true.
  The seven statements of transmission 23 must be true or false as their labels say, where
  the program is told only that the two labels are opposite verdicts, not which is which.
- **Search.** Symbols are assigned in order of first appearance. A partial key is dropped
  as soon as a statement whose symbols are all assigned fails. Every survivor is kept, so
  the result is the complete list of consistent keys. About 1.6 million partial keys are
  examined.

Survivors after each symbol:

| Symbol | Survivors | Roles still possible |
|---|---|---|
| `K`, `L` | 3 | `K` = +; `L` ∈ {=, ≤, ≈} |
| `M` | 5 | −, unary minus, 0 |
| `N` | 4 | 0 |
| base | 16 | 10 to 16 |
| `O`, `P`, `Q`, `R` | 494 | several each, pruned later |
| `S` | 494 | ≠ |
| `T` | 1482 | >, ≥, ≠ |
| `U` | 2964 | <, ≤ |
| `V` | 456 | ≈, ≠ |
| `W`, `X` | 4896 | |
| `Y`, `Z` | 48 | power, root |
| `*`, `&`, `$` | 24 | factorial, π, e |
| `¢`, `#` | **12** | brackets |

Twelve keys are consistent with everything. They agree on base 10, on which label means
"true", and on 18 of the 21 symbols. They differ in three places:

1. **`P`.** The division sign can also be parsed as a prefix reciprocal, because "x times
   the reciprocal of y" is x ÷ y. This is one operation written two ways. Setting the
   variant aside leaves six keys.
2. **`T`** can be >, ≥ or ≠, and **`U`** can be < or ≤. No list of true examples can
   separate a relation from a weaker one that also holds in each example. Transmission 12
   comes close: it compares 4 with 1 to 7 in turn and writes `T` for 1, 2, 3, `L` for 4
   and `U` for 5, 6, 7. That is how one teaches strict relations, but it does not say
   that "4 > 4" is false.

Among the six, exactly one is at least as strong as all the others in every relation. It
is the key above, which is also the author's.

The search also shows how much rests on the false examples of transmission 23:

- `L` cannot be ≥, because 2 + 4 = 5 is labelled false.
- `V` cannot be ≠, because π ≈ 2.71828 is labelled false.
- `U` cannot be ≠, because 8 < 3 is labelled false.
- `T` has no false example, so it keeps all three readings.
- `L` could be ≤ or ≈ in every equation but one: `BE Z B L M E`, "the square root of 25
  is −5". There the program rejects both, because an order relation and ≈ compare the
  principal value of the root, which is 5. The result rests on that convention: without this
  one statement the same search returns 11,172 keys, and none of them is at least as strong as
  all the others. (To repeat it, call `callimahos_blind.search(without=["BE Z B L M E"])`; it
  takes about two minutes.)

## Footnote 5: two questions to send back

Callimahos asks the reader to put Fermat's Last Theorem and Goldbach's conjecture into the
notation, as questions for "them". His own answers are on p. 109:

```
¢ @A # Y ¢ @D # K ¢ @B # Y ¢ @D # L ¢ @C # Y ¢ @D #. ¢ @D # L B; ¢ @NNB #.
¢ @D # L C, D, E, ¢ @NNI #; ¢ @NNB NNA #.
```

"a^d + b^d = c^d. d = 2: true. d = 3, 4, 5, and so on: true?" The last bracket joins the
words 002 and 001 into "true?".

```
B ¢ @A #. B ¢ @A # L ¢ @B #; ¢ @B # T B. ¢ @B # L ¢ @C # K ¢ @D #;
¢ @C # L ¢ @NND #, ¢ @D # L ¢ @NND #. ¢ @NNB NNA #.
```

"2a. 2a = b; b > 2. b = c + d; c is prime, d is prime. True?"

The program reads both strings with the key and checks their arithmetic on finite ranges:
the first equation holds for d = 2 at (3, 4, 5) and has no solution for d = 3 to 6 with
a ≤ b ≤ 24 and c ≤ 39; the second has a solution in primes for every a from 2 to 2000.

Before seeing p. 109 we had written our own versions, using only idioms that the
transmissions teach: a variable's range as a list ending in "and so on" (28), "x = 004" for
"x is prime" (24), and a final "001" for the question (22). They are printed by the program
after the author's. The author's are shorter, and his "true?" is a neater question than
ours.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
