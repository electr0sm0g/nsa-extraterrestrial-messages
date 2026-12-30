# Method

What "deciphered" and "checked" mean in this repository, and how far the checks reach.

## 1. Transcription

The sources are scanned journal pages: a compilation of NSA Technical Journal articles, which
holds both 1966 articles and the 1969 key, and a separate, poorer scan of the 1969 key. The
journal pages of the compilation have no text layer. The separate scan has one, too faulty to
use.

- **Oliver's bit string and raster.** Both figures were read from page images by sampling
  the printed grid, and each was then compared with the image by eye. The two files in
  `data/` are independent transcriptions of two different figures; the program compares
  them.
- **Callimahos's Fig. 3 and Campaigne's series.** Typed by hand from the page images and
  re-read line by line. Campaigne's series 1 to 29 were read from the 1966 article.
  Series 30 and 31 exist only in the appendix of the 1969 key.
- **Second comparison.** In December 2026 all the files were compared with the scans again.
  The dots of Fig. 2 and the digits of Fig. 1 were measured on the page image: no cell
  differs. Callimahos's Fig. 3 was re-read by eye. Campaigne's 267 statements were compared
  with the output of character recognition on the clean scans of 1966 and 1969; where the two
  disagreed, the letter was read on an enlargement. This found one difference: in series 30
  the source prints a `G` where the file had a `C` (see [errata.md](errata.md), B9). The file
  now follows the source.

The decipherment is itself a check on the transcription, because a wrong letter usually makes a
statement false or unparsable. We measured how often, once, by changing letters on purpose. In
Callimahos's transmissions 2 to 30, 38,905 changes of a single symbol are possible, and the 120
checks catch 97.6 per cent of them. In Campaigne's series 3 to 19 they catch 97.2 per cent of
all changes, and in series 20 to 28 and 30 about 93 per cent of a random sample. Nearly all the
rest turn a true statement into another true one ("4 > 2" into "5 > 2"), or an example marked
false into another false one, which no check of truth can notice. For that reason the test suite
also keeps a fingerprint of each transcription.

In the text as transcribed, 376 of 380 checks pass. Three fail and one statement cannot be
decided. The three that fail were re-read against the scans, and the appendix of the 1969 key
prints each of them the same way (see [errata.md](errata.md)).

## 2. Evaluating a statement

Both languages are evaluated by a small interpreter driven by a table that maps each symbol
to a *role* (`add`, `eq`, `not`, …). The key of this repository is one such table. Any other table
can be evaluated in the same way, which is what makes the uniqueness searches possible.

**Callimahos** (`etdecode/callimahos.py`). Infix grammar with the usual precedence; adjacent
factors are multiplied. Numbers are exact fractions; powers with non-integer exponents and the
constants π and e are floating-point. An even root has two values. An equation holds if the
single value on one side is, to 10⁻⁹, one of the values on the other ("√25 = −5"); where both
sides have two values ("√25 = ±5"), both must agree. An order relation or "≈" compares the
principal value. "≈" means a relative difference of at most 5 per cent; the decimals given for π
and e are also checked to their last digit. A statement that ends in a dangling `+` or `−` is an
unfinished series and is checked separately: the program sums the series itself.

**Campaigne** (`etdecode/campaigne.py`). Prefix grammar. Since words are not separated,
the parser returns every complete parse, with words of any length. A value is a number, a truth
value, a finite set of numbers, or one of the three number sets. A number is rational or has the
form x + y√k with x and y rational and k = 2, 3, 5 or −1; sums, products and quotients for the
same k are exact. That these numbers are irrational, or not real when k = −1, is built into
the program, not computed. Division by zero yields an undefined value, which belongs to no
number set, so "1 ÷ 0 is not rational" is true. 0⁰ counts as 1, the usual convention for natural
numbers; without it, "b, c ∈ ℕ ⇒ b^c ∈ ℕ" (series 25) would have an exception.

## 3. Statements with variables

A statement with variables is a universal claim. The program tests it on finite domains:

| Type | Values |
|---|---|
| number | the integers −3 to 9, ±1/2, √2, √3, √5, √−1 |
| truth value | true, false |
| set | the eight subsets of {1, 1/2, √2} |

The three members of the sets are a natural number, a rational one and an irrational one, so that
a set variable is not contained in ℕ or ℚ by accident. Sets that a statement writes out, such
as {1, 2, 3, 4, 5}, are not limited to these members, and each of them is added to the values
of the set variables of that statement.

Each variable is tried with each type, and every combination of values is substituted. A type
fits when the statement makes sense with it: in "a ∈ {1, 2, 3, 4} ⇒ a ∈ ℕ", `a` can be a number
or a set. A reading counts as **true** when at least one type fits and, for all the types that
fit, it holds in every case that can be evaluated. The cases left out are those that would mix
two different roots (√2 + √3), raise a number to a power that is not an integer, raise a root to
a negative power, order imaginary numbers or compare an undefined value. Statements with five
variables use a smaller number domain.

This is model checking on small domains. A statement that it calls false is false: each of the
three comes with a concrete counterexample. A statement that it calls true has met no
counterexample among the values tried, which is not a proof for all numbers. The true statements
are elementary identities whose proofs are well known; the program's job is to confirm that the
*reading* is right, not to prove algebra.

## 4. Choosing between readings

Among all parses of a statement, the program keeps the true one. In this corpus there is never
more than one, whatever the length of the words. If none is true, it keeps the well-typed
reading with the fewest and shortest variable names and reports the statement as false, with a
counterexample.

For a false statement the program then searches for a **repair**: every string one
deletion, substitution or insertion away is parsed and checked. A repair must be true for
all values and must not be true merely because its premise can never hold.

Three statements are garbled by one letter in the source, and the source also shows what was
meant (errata B5, B6 and B9). The data file keeps them as printed. The program judges the
corrected statement, prints the garble beside it and counts it apart. One statement contains
a word that occurs nowhere else; it is counted as undetermined.

## 5. Settling an open meaning by counting

Where the author's key hesitates (for example, whether `H` is "implies" or "is implied
by"), each alternative is put into the table and every affected statement is checked
again. The alternative with the most true statements wins. Because no alternative makes every
statement true, the criterion is the count, not unanimity.

## 6. Blind searches

The blind searches ask whether the key is forced by the text.

- Each unknown symbol is tried in every role of a fixed menu.
- A partial key is abandoned as soon as one statement whose symbols are all assigned
  fails.
- All survivors are kept, so the output is the complete set of keys consistent with the
  text, relative to the menu.

Two limits apply. First, the menus are finite: 34 roles and the digit 0 for Callimahos,
41 roles for Campaigne. A role outside the menu is not excluded. Second, truth cannot
separate a relation from a weaker one that holds in the same examples ("=" from "≤",
">" from "≥"). Where the message gives a false example, the weaker reading is excluded;
where it does not, the search reports the ambiguity, and the stronger reading is preferred
on the principle that a teaching example is chosen to say as much as possible.

In the Callimahos search, a statement ending in a dangling operator is accepted when its
partial sum is within 10 per cent of the other side. The search is not told the key, but it
does assume a good deal about the language: infix notation with the usual precedence,
multiplication of adjacent factors, two values for an even root, `+` and `−` together read as
±, and `@` as the sign of a code word.

## 7. Reproducibility

The results quoted in the README and in these documents are produced by the programs, and the
main ones are asserted in `tests/test_etdecode.py`. Not produced by the programs are running
times, the comparisons with scans and with other copies described in section 1 and in
[oliver-pictogram.md](oliver-pictogram.md#the-misprint-in-fig-1), the rates of detection given in
section 1, and what the articles themselves say. The programs use the Python standard library
only and run in about a minute and a half in total. The files
in `results/` are their unedited output; that of `pictogram` was made with
`--svg results/pictogram.svg`.
The section "The solutions in full" of the README is written by `etdecode/solutions.py`, and
`tests/test_readme.py` fails if the two ever differ.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
