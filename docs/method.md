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

The decipherment is itself a check on the transcription. A wrong letter nearly always
makes a statement false or unparsable, and 376 of 380 checks pass. Three fail and one
statement cannot be decided. The three that fail were re-read against the scans, and the
author's 1969 key transcribes each of them the same way (see [errata.md](errata.md)). A
letter that turns one true statement into another is not caught in this way, so the test
suite also keeps a fingerprint of each transcription.

## 2. Evaluating a statement

Both languages are evaluated by a small interpreter driven by a table that maps each symbol
to a *role* (`add`, `eq`, `not`, …). The key of this repository is one such table. Any other table
can be evaluated in the same way, which is what makes the uniqueness searches possible.

**Callimahos** (`etdecode/callimahos.py`). Infix grammar with the usual precedence;
adjacent factors are multiplied. Numbers are exact fractions; powers with non-integer
exponents and the constants π and e are floating-point. An even root has two values, and
an equation holds if any pair of values agrees to 10⁻⁹. "≈" means a relative difference of
at most 5 per cent. A statement that ends in a dangling `+` or `−` is an unfinished series
and is checked separately: the program sums the series itself.

**Campaigne** (`etdecode/campaigne.py`). Prefix grammar. Since words are not separated,
the parser returns every complete parse. A value is a rational number, one of four surds
(√2, √3, √5, √−1), a truth value, a subset of {1, 2, 3}, or one of the three number sets.
Division by zero yields an undefined value, which belongs to no number set, so "1 ÷ 0 is
not rational" is true.

## 3. Statements with variables

A statement with variables is a universal claim. The program tests it on finite domains:

| Type | Values |
|---|---|
| number | the integers −3 to 9, ±1/2, √2, √3, √5, √−1 |
| truth value | true, false |
| set | the eight subsets of {1, 2, 3} |

Each variable is tried with each type, and every combination of values is substituted. A
reading counts as **true** when it is well-typed and holds in every case that can be
evaluated. Statements with five variables use a smaller number domain.

This is model checking on small domains. It refutes false statements reliably: each of the
three false statements comes with a concrete counterexample. It does not prove the true
ones for all numbers. The true statements are elementary identities whose proofs are well
known; the program's job is to confirm that the *reading* is right, not to prove algebra.

## 4. Choosing between readings

Among all parses of a statement, the program keeps the true one. In this corpus there is
never more than one. If none is true, it keeps the well-typed reading with the fewest and
shortest variable names and reports the statement as false, with a counterexample.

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
again. The alternative with the most true statements wins. Because three statements are
false under every reading, the criterion is the count, not unanimity.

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
partial sum is within 10 per cent of the other side.

## 7. Reproducibility

The results quoted in the README and in these documents are produced by the programs, and the
main ones are asserted in `tests/test_etdecode.py`. Two things are not produced by the
programs: running times, and the comparisons with scans and with other copies described in
section 1 and in [oliver-pictogram.md](oliver-pictogram.md#the-misprint-in-fig-1). The
programs use the Python standard library only and run in about a minute in total. The files
in `results/` are their unedited output; that of `pictogram` was made with
`--svg results/pictogram.svg`.
The section "The solutions in full" of the README is written by `etdecode/solutions.py`, and
`tests/test_readme.py` fails if the two ever differ.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
