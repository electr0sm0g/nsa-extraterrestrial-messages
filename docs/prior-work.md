# Prior work, and what is new here

The question "has this been published before?" was checked by web search and reading in
December 2026. This page records what was found, so that the claims in the README can be
judged and corrected.

## What was read

- **NSA's own copies.** The Technical Journal printing of Callimahos's article
  ([PDF](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/ufo/communication_with_et.pdf),
  nine pages) ends with journal p. 109, printed upside down under the title "Solution to Mr.
  Callimahos' Space Communication". We read that page. A later, revised version of the article
  in NSA's *Cryptologic Spectrum*
  ([PDF](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/cryptologic-spectrum/communications_with_extraterrestrial.pdf))
  walks through transmissions 1 to 10 in prose, sums up 11 to 20 by topic, names Euler's
  identity for transmission 21 and says of the rest that they introduce words. It prints no
  table of symbols and no list of code words. It reprints the bit string of Fig. 1 with the same
  11 misprints.
- **Freitas, *Xenology* (1979), section 24.2.4**
  ([page](https://www.xenology.info/Xeno/24.2.4.htm)): describes the 1271-bit pictogram,
  gives the count of 250 pulses, names no author, and prints the bits as an image.
- **A Physics Forums thread, 2010**
  ([post](https://www.physicsforums.com/threads/deciphering-drakes-message-astronomers-solve-alien-code.380638/)):
  gives a version of the 1271-bit message as text, without a source. It is blank at the 11
  misprinted places and differs from Fig. 2 in 18 other cells. The misprints are not
  mentioned.
- **Doug Webber, 2013**
  ([post](https://dream-prophecy.blogspot.com/2013/06/a-decoded-nsa-extraterrestrial-radio.html)):
  the only independent reading of Campaigne's messages that we found.
- **Daniel Tarr, 2014** ([page](https://www.tarrdaniel.com/documents/Ufology/alien_message.html)):
  transcriptions of both Campaigne articles.
- A dozen news items and blog posts that discuss the documents without decoding them.

Not read: a Cosmoquest forum thread on the FOIA release, an Above Top Secret thread, a
SETI@home forum thread and archived mailing-list posts, which were behind logins or
unavailable. Print literature was not searched.

## Who found what

| Finding | Earliest publication found |
|---|---|
| Interpretation of Oliver's picture | Callimahos 1966, in the article; books and magazines that may describe the picture earlier were not searched |
| The 11 misprinted bits of Fig. 1 | none; Freitas's count of 250 and the forum copy of 2010 are consistent with it |
| Callimahos's key, code words, and his Fermat and Goldbach questions | Callimahos 1966, p. 109 |
| A reading of each of the 30 transmissions | the *Spectrum* version covers 1 to 10 in prose and 11 to 21 by topic; 22 to 30: none |
| Machine verification; uniqueness of Callimahos's key | none |
| Campaigne's key | Campaigne 1969 |
| `JR` = period, `JO` = group; the bound 18; the table ends at 98 | Webber 2013 |
| Stray `A` in series 26; repeated `N` (`BLANN`) in series 31; doubt about `JNV`; `U` read as < in section 22 | Campaigne 1969 |
| 2⁴ = 4² refutes the statement of series 20 | none |
| `G` printed for `C` in series 30 | none; the 1969 key and Tarr 2014 read `C` without comment |
| `UV` and `TV` on sets are intersection and union | none; Webber reads series 30 that way without comment |
| The limit in series 29 is 1/e | none |
| 0 ∈ `JAV` against "positive integers" | none |
| The corrected statement of series 26 is false when bd < 0 | none |
| The slips of copying in the 1969 key (errata C8 to C10) | none |
| Exhaustive search over roles for Campaigne's letters and connectives | none |

Our key for Callimahos's transmissions was found before we had seen p. 109, because the
compilation we started from omits that page. It is therefore an independent confirmation
of the author's key and not a new result.

If you know of an earlier source for any line marked "none", please open an issue.

## Related messages

Messages of the same kind that this repository does not analyse. The descriptions are
taken from the linked pages and have not been verified here.

| Message | Form | Raw data online | Status |
|---|---|---|---|
| Frank Drake's test message, sent to the Green Bank participants (1961) | 551 bits, 19 × 29 raster | as text in a [forum post](https://www.physicsforums.com/threads/deciphering-drakes-message-astronomers-solve-alien-code.380638/), unsourced | solved in print; accounts of who solved it differ |
| Ivan Bell's message (1960), reprinted by Martin Gardner | paragraphs of text in 24 symbols | in Gardner's *Sixth Book of Mathematical Games*, ch. 25 | solved in print; closest in genre to the NSA messages |
| Arecibo message (1974) | 1679 bits, 73 × 23 | [bit string](https://www.fourmilab.ch/goldberg/setimsg.html) | fully explained |
| Cosmic Call primers, Dutil and Dumas (1999, 2003) | 23 pages of 127 × 127 bitmaps in 1999 | [page images](https://blog.plover.com/aliens/dd/intro.html) | authors' explanation and an independent page-by-page reading by M. J. Dominus; known errors |
| Busch and Reddick test message (2009) | about 114,000 base-4 digits | in the paper, [arXiv:0911.3976](https://arxiv.org/abs/0911.3976) | key and decoded text published; decoded blind once, by hand; machine-checked in [busch-reddick-seti-message](https://github.com/electr0sm0g/busch-reddick-seti-message), by the author of this repository |
| SETI Decrypt Challenge, R. Heller (2016) | 1,902,341 bits, 7 pages of 359 × 757 | [text file](https://www2.mps.mpg.de/homes/heller/downloads/files/SETI_message.txt) | fully solved, [arXiv:1706.00653](https://arxiv.org/abs/1706.00653) |
| "A Sign in Space", D. de Paulis (2023) | radio recording; extracted bitmap | [community repository](https://github.com/BatchDrake/ASignInSpace) | decoding announced in 2024; meaning left open by the organisers |
| CosmicOS, P. Fitzpatrick | stream over four symbols | [source](https://github.com/paulfitz/cosmicos) | generated by a program, so verified by construction |
| Lincos, H. Freudenthal (1960) | a logical language | no machine-readable corpus found | the book is its own explanation |

The Cosmic Call primers are the closest analogue with raw data and no machine-checked
solution that we know of. The Busch–Reddick message was in the same position until we checked
it in the repository linked above.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
