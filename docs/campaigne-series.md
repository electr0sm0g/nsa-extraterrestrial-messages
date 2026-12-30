# Campaigne's 31 message series

Sources:

- H. H. Campaigne, "Extraterrestrial Intelligence", *NSA Technical Journal* XI(2), Spring
  1966: series 1 to 29, without solution.
- H. H. Campaigne, "Key to the Extraterrestrial Messages", *NSA Technical Journal* XIV(1),
  Winter 1969: the author's key, with series 30 and 31 added.

Programs: `python -m etdecode campaigne` and `python -m etdecode campaigne-blind`.
Output: [results/campaigne.txt](../results/campaigne.txt),
[results/campaigne_blind.txt](../results/campaigne_blind.txt).

## The notation

The alphabet has 21 letters: A to V without I. Statements are written in prefix (Polish)
notation, operator first, with no brackets and no separators:

```
LFKAKBC      =  6  +  1  +  2  3        6 = 1 + (2 + 3)
```

Two letters have a purely syntactic job. `T` ends a numeral of several digits, and `V`
ends a word. `LABCTKOARJBKOBRJAC` is "`ABC`-numeral = 1 × 8² + (2 × 8¹ + 3)", so `ABCT`
is 123 in base 8. `AV`, `GOV` and `DDDV` are variables named a, go and ddd.

| Symbol | Meaning |
|---|---|
| `A`–`G` | the digits 1 to 7 |
| `N` | 0 |
| `J` | 8, a number with no digit of its own |
| `L x y` | x = y; between statements, "is equivalent to" |
| `K`, `M`, `O`, `P` | x + y, x − y, x × y, x ÷ y |
| `R x y` | x to the power y |
| `U x y` | x < y |
| `Q p` | not p; on a set, the complement |
| `S p` | it is true that p |
| `H p q` | p implies q |
| digits + `T` | a numeral in base 8 |
| letters + `V` | a word: a variable or a name |
| `UV p q` | p or q; on sets, the intersection |
| `TV p q` | p and q; on sets, the union; on numbers, "x and y" named together |
| `HV p q` | p if and only if q |
| `NKV x s` | x is a member of s; between two number sets, x is contained in s |
| `JNV x s` | x is contained in s; for a single object, x is a member of s |
| `JAV`, `JOV`, `JEV` | the natural numbers with 0, the rationals, the reals |
| `JBV`, `JCV` | names of sequences |
| `NLV s` | the limit of the sequence s |
| digits + `STV` | the set of those digits |
| `CHAV` | the periodic table |
| `JR`n`V`, `JO`n`V`, `BL`n`V` | period n, column n, element of atomic number n |
| `KSPV` | unknown |

## The series

| Series | Statements | Teaches | Example | Reading |
|---|---|---|---|---|
| 1 | 1 | the alphabet | `ABCDEFGHJKLMNOPQRSTUV` | |
| 2 | 6 | digits by counting | `AAA,C` | three strokes: 3 |
| 3 | 7 | = | `LAA` | 1 = 1 |
| 4 | 15 | + | `LBKAA` | 2 = 1 + 1 |
| 5 | 5 | + is associative | `LKAKBCKKABC` | 1 + (2 + 3) = (1 + 2) + 3 |
| 6 | 10 | − | `LAMBA` | 1 = 2 − 1 |
| 7 | 7 | 0 | `LNMAA` | 0 = 1 − 1 |
| 8 | 10 | × | `LFOBC` | 6 = 2 × 3 |
| 9 | 4 | × is associative | `LODOEFOODEF` | 4 × (5 × 6) = (4 × 5) × 6 |
| 10 | 5 | powers | `LARBN` | 1 = 2⁰ |
| 11–12 | 6 | checks | `LRBCKDD` | 2³ = 4 + 4 |
| 13 | 4 | the number 8 | `LJRBC` | J = 2³ |
| 14 | 4 | ÷ | `LBPJD` | 2 = 8 ÷ 4 |
| 15 | 7 | < | `URBCRCB` | 2³ < 3² |
| 16 | 9 | not | `QUBB` | not (2 < 2) |
| 17 | 7 | "it is true that"; implication | `SHLAALBB` | true: (1 = 1) ⇒ (2 = 2) |
| 18 | 6 | numerals | `LANTJ` | 10₈ = 8 |
| 19 | 3 | positional notation | `LABCTKOARJBKOBRJAC` | 123₈ = 1 × 8² + 2 × 8 + 3 |
| 20 | 13 | variables, algebra | `HLJKAAVLGAV` | (8 = 1 + a) ⇒ (7 = a) |
| 21 | 5 | or | `HUVLADVLMNADVLARDVB` | (d = 1 or d = −1) ⇒ d² = 1 |
| 22 | 10 | and; De Morgan | `SHQTVGVHVUVQGVQHV` | not (g and h) ⇒ (not g or not h) |
| 23 | 8 | sets | `HTVJNVBAVCAVJNVCAVBAVLBAVCAV` | (B ⊆ C and C ⊆ B) ⇒ B = C |
| 24 | 10 | membership; ℕ | `HNKVAVJAVNKVKAVAJAV` | a ∈ ℕ ⇒ a + 1 ∈ ℕ |
| 25 | 22 | ℕ is closed under +, ×, powers | `QNKVPABJAV` | 1 ÷ 2 ∉ ℕ |
| 26 | 11 | ℚ | `QNKVPANJOV` | 1 ÷ 0 ∉ ℚ |
| 27 | 3 | equivalence | `HVHVAVBVTVHAVBVHBVAV` | (a ⇔ b) ⇔ ((a ⇒ b) and (b ⇒ a)) |
| 28 | 7 | ℝ | `HLRGVBMNAQNKVGVJEV` | g² = −1 ⇒ g ∉ ℝ |
| 29 | 16 | sequences and limits | `LNLVJCVN` | the limit of the sequence 1/n is 0 |
| 30 | 7 | finite sets | `LTVABCDESTVDEFGSTVABCDEFGSTV` | {1,2,3,4,5} ∪ {4,5,6,7} = {1,2,3,4,5,6,7} |
| 31 | 39 | the periodic table | `JNVBLCVJRBV` | element 3 is in period 2 |

Series 3 to 31 contain 260 statements.

## Cutting a statement into words

Without separators, a string can often be cut in several ways. `HUVLADVLMNADVLARDVB` has
26 syntactic readings. Two of them:

```
H UV L A DV L M N A DV   L A R DV B      (d = 1 or d = −1) ⇒ 1 = d²        true
H UV L A DV L M N A DV   L ARDV B        (d = 1 or d = −1) ⇒ ard = 2       not true
```

In the second, `ARDV` is taken as a variable of its own. The program does not guess. For
each statement it:

1. enumerates every complete parse, with words of any length;
2. tries every assignment of types (number, truth value, set) to the variables;
3. substitutes every combination of values from small domains and evaluates;
4. keeps the reading that is true in all cases.

Of the 205 statements of series 3 to 28 and 30, 38 have more than one syntactic reading (28 at
most), and none has more than one true reading. The division into words is therefore never in
doubt. This takes a fair choice of test values: `JNVABCSTVJAV` can also be cut `JNV ABCSTV JAV`,
"the set `ABCST` is contained in ℕ", which is refuted only because the set variables may contain
numbers that are not natural. Series 29 and 31 are handled by dedicated checks described below.

## Result: 256 true, 3 false, 1 undecided

| Statements | |
|---|---|
| true as printed | 253 |
| true once a one-letter garble is corrected | 3: one in series 30, two in series 31 |
| false as printed | 3: one each in series 20, 21 and 26 |
| undecided | 1: `JNVCHAVKSPV`, the last of series 31, whose word `KSPV` occurs nowhere else |

A garble is corrected only where the source itself shows what was meant: in series 30 by
the author's key, in series 31 by the pattern of the neighbouring statements. The three
false statements are left as they are: no one-letter change turns any of them into a true
statement, unless one counts an implication whose premise is impossible.

### Series 20: `HQLAVBVQLRAVBVRBVAV`

Reading: not (a = b) ⇒ not (a^b = b^a). The statement before it is the same with subtraction,
and is true. This one is false: 2⁴ = 4² = 16. It stays false when a and b are restricted to
positive integers. Two changes of a single letter make it true, but only by making the premise
impossible: "not (b = b) ⇒ …" and "not (a = a) ⇒ …". The transcription is not in doubt: section
20 of the 1969 key renders the statement in the same way, "AV ≠ BV =· AV^BV ≠ BV^AV" (`=·` is
the author's sign for `H`), and passes on without comment.

### Series 21: `SUVUAVBVUBVAV`

Reading: it is true that (a < b or b < a). False when a = b. The 1969 key notices the
problem and first concludes, in section 21, that `U` means ≤. In section 22 it takes that
back: "U is used here for <, not ≤. Either there is a mistake, or the usage varies." It is a
mistake, and it is in this statement: series 16 states `QUBB`, "not (2 < 2)", and series 22
states `QTVUAVBVUBVAV`, "not (a < b and b < a)". With ≤, those two become false and this one
becomes true: 124 true statements out of 128 instead of 125.
The intended statement was probably the trichotomy that series 22 gives correctly:
not (a < b) ⇒ (b < a or b = a).

### Series 26: `SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN`

Reading as written: (a × d < b × c) ⇒ (a ÷ b < `ac` ÷ d), given b × d ≠ 0, where `ACV` is
a fifth variable. The 1969 key already calls the `A` extraneous. Deleting it gives
(a × d < b × c) ⇒ (a ÷ b < c ÷ d). That statement is true for positive numbers and false
in general: a = b = c = −3, d = 1 gives −3 < 9, but 1 < −3 fails. No change of a single
letter turns the statement into a true one. The side condition should have been
0 < b × d.

### The garble of series 30: `LUVABGDESTVDEFGSTVDESTV`

The first set is printed `ABGDE`, with a `G`. Read so, the statement says
{1, 2, 7, 4, 5} ∩ {4, 5, 6, 7} = {4, 5}, which is false: 7 is in both sets. The 1969 key
reads "12345 or 4567 = 45 as sets" and does not mention the letter, so the author meant
`ABCDE`, and `G` is a misprint for `C`. The next statement prints the same set correctly:
`LTVABCDESTVDEFGSTVABCDEFGSTV`. The data file keeps the `G`; the program judges the
corrected statement and says so. Series 30 is printed only in the appendix of the 1969 key,
so there is no second printing to compare.

## Five points about the 1969 key

Campaigne's key was written as a worked solution and records his doubts. The program tests
each alternative on every statement that involves it.

**1. `H`.** The key offers "X implies Y", "X is a consequence of Y" and "logically
equivalent". On the 128 statements of the logical series (15 to 28 and 30):

| `H p q` | True statements |
|---|---|
| p implies q | 125 |
| q implies p | 109 |
| p if and only if q | 109 |

**2. `U`.** Strict <: 125 of 128. With ≤: 124 (see series 21 above). The key hesitates
between the two; its section 22 already leans to <.

**3. The set words.** For series 23 the key reads `JNV X Y` as "X contains Y", `UV` as
union and `TV` as intersection. Series 23 is symmetric under exchanging the two operations
and reversing the inclusion, so it cannot tell that reading from its mirror image. Series
30 can, because it writes sets out: `UV` of {1,2,3,4,5} and {4,5,6,7} is {4,5} (garble
corrected), and `TV` of the same two is {1,2,3,4,5,6,7}. In its section 30 the key changes
`JNV` to "belongs to" and notes the doubt, but it still writes "or" for `UV` and "and" for
`TV` without saying that "or" now gives the common part. Counting
over series 23, 25 and 30:

| `JNV`, `UV`, `TV` | True statements |
|---|---|
| is contained in, intersection, union | 37 of 37 |
| contains, union, intersection (the key, section 23) | 30 |
| is contained in, union, intersection | 30 |
| contains, intersection, union | 27 |

On truth values `UV` is "or" and `TV` is "and", so the set usage is the opposite of the
usual correspondence (or with union, and with intersection). Whether the author intended
that cannot be known. Of the four combinations it is the only one under which all 37
statements are true.

**4. Zero.** The key concludes that `JAV` is "the set of positive integers". Series 25
states `NKVNJAV`, 0 ∈ `JAV`, and the key transcribes that line itself. `JAV` is
{0, 1, 2, …}.

**5. The last limit.** Series 29 defines a sequence by the terms (1 − 1/2)², (1 − 1/3)³,
(1 − 1/4)⁴ and (1 − 1/n)ⁿ and states that its limit is a member of `JEV`. The key
comments that `JEV` then contains the number e. The limit is 1/e ≈ 0.367879.

The base of the numerals is not in doubt but is checked too: of the 19 statements of series
18 to 20, 24 and 25 that contain a numeral ending in `T`, all are true in base 8 and 13 in any
base from 9 to 16.

## Series 29: sequences

A sequence is introduced by listing members: `NKV` term `JBV`, "this term is in the
sequence JB". Three or four numerical terms are followed by a general term with the
variable `NV`. Then `NLV` gives the limit.

| Sequence | Terms sent | General term | Stated | Computed at n = 10⁶ |
|---|---|---|---|---|
| `JBV` | 1 − 2⁻¹, 1 − 3⁻¹, 1 − 4⁻¹ | 1 − n⁻¹ | limit = 1 | 0.999999 |
| `JCV` | 1/1, 1/2, 1/3 | 1/n | limit = 0 | 0.000001 |
| `JBV` again | (1 − 1/2)², (1 − 1/3)³, (1 − 1/4)⁴, (1 − 1/8⁶⁴)^(8⁶⁴) | (1 − 1/n)ⁿ | limit ∈ ℝ | 0.367879 |

The program checks that each numerical term is an instance of the general term and that
the general term tends to the stated limit. The general term itself defines the sequence and
cannot be false. The last statement says only that the limit is a real number; that the number
is 1/e is a computation of ours.

## Series 31: the periodic table

The last series has 39 statements about four kinds of object: `CHAV`, seven words `JR1V`
to `JR7V`, eighteen words `JO1V` to `JO18V`, and `BL`n`V` for n from 1 to 98, with n
written in octal. The statements say:

- each `JR` and each `JO` belongs to `CHAV`;
- which numbers n have `BL`n in each `JR`: elements 1 and 2 are named for `JR1`, and the
  other six are given by a pair of bounds, as in `HVTVQUAVCQUABTAVJNVBLAVVJRBV`,
  "(not a < 3 and not 10 < a) ⇔ `BL`a ∈ `JR2`";
- which `BL` belong to each `JO`, as an explicit set.

Checked against the real table, `JR`n is period n and `BL`n is the element of atomic
number n. The six stated ranges are the real periods: 3–10, 11–18, 19–36, 37–54, 55–86,
and 87–98, where the message stops. Once the garble `BLANN` is corrected (see below), every
element from hydrogen (1) to californium (98) is placed in exactly one column. Every placement
agrees with the standard table, the lanthanides and actinides being counted in group 3, except
that helium stands in column 2:

```
     JO1 JO2 JO3 JO4 JO5 JO6 JO7 JO8 JO9 JO10JO11JO12JO13JO14JO15JO16JO17JO18
JR1  H   He  ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·   ·
JR2  Li  Be  B   C   N   O   F   Ne  ·   ·   ·   ·   ·   ·   ·   ·   ·   ·
JR3  Na  Mg  Al  Si  P   S   Cl  Ar  ·   ·   ·   ·   ·   ·   ·   ·   ·   ·
JR4  K   Ca  Ga  Ge  As  Se  Br  Kr  Sc  Ti  V   Cr  Mn  Fe  Co  Ni  Cu  Zn
JR5  Rb  Sr  In  Sn  Sb  Te  I   Xe  Y   Zr  Nb  Mo  Tc  Ru  Rh  Pd  Ag  Cd
JR6  Cs  Ba  Tl  Pb  Bi  Po  At  Rn  La… Hf  Ta  W   Re  Os  Ir  Pt  Au  Hg
JR7  Fr  Ra  ·   ·   ·   ·   ·   ·   Ac… ·   ·   ·   ·   ·   ·   ·   ·   ·
```

The columns come in the message's own order: the eight main groups first, then the ten
transition groups. With helium above beryllium, column 8 runs from neon to radon. Column 9
holds scandium, yttrium, all the lanthanides (57–71) and the actinides up to 98.

The 1969 key identifies the periodic table and lays it out with `JO` as rows and `JR` as
columns. In chemical terms `JR` is the period and `JO` the group, as Doug Webber pointed
out in 2013.

Garbles in this series:

| Statement | Problem |
|---|---|
| `HVTVQAVDETQUFFT…JREV` (period 5) | a `U` is missing: `QAV` for `QUAV` |
| `JNVBLANNBLBNV…JOFV` (oxygen group) | `BLANN` for `BLANV`: an `N` stands in place of the final `V`. Read with the `V` missing, as the 1969 key does ("BL100", in octal), it is element 64, which is already in column 9. Corrected, it is element 8, oxygen. |
| `JNVTVTVTVTV…STVJODV` (carbon group) | lists its members with `TV` and also closes with `STV`; either would do |
| `HTVUNAVUAVBBTJNVJOAVVCHAV` | "0 < a < 18 ⇒ `JO`a ∈ `CHAV`" covers columns 1 to 17; column 18 is asserted separately |

Some of these were noticed before. The 1969 key says of the oxygen statement "note a garble
here, an N is repeated". Webber (2013) lists the `BLANN` garble and the bound. The key also
calls the rule for the columns, `HTVUNAVUAVBBT…`, garbled, because "there was a V omitted". That
is not a garble of the message: the appendix of the same article prints both `V`s, in
`…JNVJOAVVCHAV`, so the letter must have been missing from the author's working copy.

The key's text announces 41 messages in this series, the thirtieth of them long. Its
appendix and its own transcription have 39, with the long one twenty-ninth.

The last statement, `JNVCHAVKSPV`, says that the periodic table is contained in `KSPV`.
The word occurs nowhere else. The key suggests "table", "scientific fact" or "university
subject". Nothing in the messages decides, so the program counts this statement as
undetermined and not as true.

## Blind search: is the key forced?

`campaigne_blind` runs three exhaustive searches.

**The letters.** Series 3 to 17 use twelve letters besides the digits and no variables.
Each letter is tried in 41 roles: six numbers, eleven binary operations, six relations,
negation, identity and all sixteen binary truth functions. A key survives if every one of
the 100 statements parses completely and is true.

Five keys survive. Eleven letters have a single possible role, the one in the table above:
`L` =, `K` +, `M` −, `N` 0, `O` ×, `R` power, `J` 8, `P` ÷, `U` <, `Q` not, `S` "it is
true that". Only `H` is open, because series 16 and 17 give it three examples: it may be
"implies", "and", "if and only if" (twice, once as a relation and once as a truth
function) or "the second statement".

**The connectives.** The later series use `H`, `UV`, `TV` and `HV` with variables. Each
is tried as each of the sixteen truth functions on the statements that contain it. Where `UV`
or `TV` joins sets or numbers, the truth function plays no part, so the table also gives the
number of statements that depend on the choice, true under some functions and false under
others:

| Symbol | Statements | That depend on the choice | Best | Runner-up |
|---|---|---|---|---|
| `H` | 44 | 44 | implies: 42 | if and only if: 26 (among the four that series 16–17 allow) |
| `UV` | 15 | 11 | or: 14 | always true: 12 |
| `TV` | 27 | 15 | and: 27 | always false: 22 |
| `HV` | 3 | 3 | if and only if: 3 | two functions with 2 |

The two statements that keep `H` from 44 and the one that keeps `UV` from 15 are the three
false statements described above. `UV` is decided by a margin of two statements, and `HV` by
one: it rests on only three statements, all in series 27.

**The connectives together.** In that table each symbol is tried while the other three keep
their published meaning. The last search drops this assumption and varies all four at once,
with `H` restricted to the four functions that series 16 and 17 allow: 16,384 combinations, on
the 52 statements in which at least one of the four joins two statements. The published
combination is the only one that makes 49 of them true; the next best make 48. The three
others are the three false statements again.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
