# Errata for the source documents

The misprints and the false or garbled statements (A1, A2 and section B), the counts of C1 to C3,
C4 and C5 are reproduced by the programs. The rest was read from the pages: A3, C6 to C10, what
the 1969 key says, and the two comparisons with other copies of Fig. 1 at the end of section A.
"Earlier mention" says whether we found the
point in an earlier publication; see [prior-work.md](prior-work.md) for the limits of that
search.

## A. Callimahos, "Communication with Extraterrestrial Intelligence" (1966)

| # | Where | Problem | Earlier mention |
|---|---|---|---|
| A1 | Fig. 1, printed line 9, columns 25–26 | two 1s that are blank in Fig. 2 (bits 344 and 345, counting from 0) | none found |
| A2 | Fig. 1, printed line 11, columns 1, 2, 7, 8, 13, 14, 19, 25, 31 | nine 1s that are blank in Fig. 2 (bits 400, 401, 406, 407, 412, 413, 418, 424, 430) | none found |
| A3 | p. 109, code value 008 | "volume or sphere" for "volume of sphere" | |

With A1 and A2 removed, Fig. 1 decodes exactly to Fig. 2: 250 dots. The 30 transmissions
of Fig. 3 contain no error: all 120 checks pass.

Two other copies bear on A1 and A2. NSA's later reprint in the *Cryptologic Spectrum*
([PDF](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/cryptologic-spectrum/communications_with_extraterrestrial.pdf))
prints the same string, with the same 11 errors. A [forum post of 2010](https://www.physicsforums.com/threads/deciphering-drakes-message-astronomers-solve-alien-code.380638/)
gives a version of the message that is blank at all 11 places; neither it nor its replies
mention the misprints. See [oliver-pictogram.md](oliver-pictogram.md#the-misprint-in-fig-1).

## B. Campaigne's messages (1966, 1969)

| # | Series | Statement | Problem | Earlier mention |
|---|---|---|---|---|
| B1 | 20 | `HQLAVBVQLRAVBVRBVAV` | "a ≠ b ⇒ a^b ≠ b^a" is false: 2⁴ = 4² | none found; the 1969 key transcribes the statement this way without comment |
| B2 | 21 | `SUVUAVBVUBVAV` | "a < b or b < a" is false for a = b | the 1969 key sees the tension and blames the meaning of `U` |
| B3 | 26 | `SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN` | a stray `A` turns c into a new variable `ac` | 1969 key |
| B4 | 26 | the same, with the `A` removed | "ad < bc ⇒ a/b < c/d, given bd ≠ 0" is false when bd < 0 | none found |
| B5 | 31 | `HVTVQAVDETQUFFTAVJNVBLAVVJREV` | a `U` is missing after the first `Q` | none found; the 1969 key reads the statement correctly without comment |
| B6 | 31 | `JNVBLANNBLBNVBLDBVBLFDVBLABDVSTVJOFV` | `BLANN` for `BLANV` (oxygen) | 1969 key; Webber 2013 |
| B7 | 31 | `JNVTVTVTVTVBLFVBLAFVBLDNVBLFBVBLABBVSTVJODV` | `TV` chain and `STV` used together | none found; the 1969 key reads the statement correctly without comment |
| B8 | 31 | `HTVUNAVUAVBBTJNVJOAVVCHAV` | the bound 18 is strict, so the rule stops at column 17 | Webber 2013 |
| B9 | 30 | `LUVABGDESTVDEFGSTVDESTV` | `G` printed for `C`: as printed, {1,2,7,4,5} ∩ {4,5,6,7} = {4,5} is false | none found; the 1969 key and Tarr 2014 read `C` without comment |

## C. Campaigne, "Key to the Extraterrestrial Messages" (1969)

| # | Section | The key says | The messages say | Earlier mention |
|---|---|---|---|---|
| C1 | 17 | `H`: "implies", "is a consequence of" or "equivalent" | implies (125 of 128 true, against 110 and 110) | none found |
| C2 | 21–22 | `U` means ≤ (21); "U is used here for <, not ≤. Either there is a mistake, or the usage varies" (22) | strict <; the mistake is statement B2 | the author's own section 22; Webber 2013 doubts the ≤ reading |
| C3 | 23, 30 | `JNV` "contains", `UV` union, `TV` intersection; later `JNV` "belongs to", with doubt | "is contained in", intersection, union: 37 of 37 true, against 31 | the doubt about `JNV` is the author's own; Webber 2013 suggests swapped operands; the `UV`/`TV` point: none found |
| C4 | 24–25 | `JAV` is "the set of positive integers" | 0 ∈ `JAV` (`NKVNJAV`, series 25) | none found |
| C5 | 29 | the limit shows that `JEV` "contains the number e" | the limit of (1 − 1/n)ⁿ is 1/e | none found |
| C6 | 31 | 41 messages, the thirtieth long | 39 statements, the twenty-ninth long | none found |
| C7 | 31 | `JR` is the column, `JO` the row | `JR` is the period, `JO` the group | Webber 2013 |
| C8 | 31 | `BL16` in column `JO12`, both in the list (p. 19) and in the diagram (p. 20) | `BL26` (octal for 22, titanium); `BL16` is silicon, listed correctly in its own column | none found |
| C9 | 20 | "AV × (PV × TV) = (AV + PV) + TV" for `SLOAVOPVSVOOAVPVSV` (p. 15) | a × (p × s) = (a × p) × s | none found |
| C10 | 22 | "It is true that not TV GV HV =· GV or HV; It is true that GV and HV =· TV GV HV" (p. 16) | not (g and h) ⇒ (not g or not h); (not g or not h) ⇒ not (g and h) | none found |

C7 concerns only the orientation of the author's own diagram. He identifies the periodic
table correctly. C8 to C10 are slips of copying in the key and do not affect its meanings.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
