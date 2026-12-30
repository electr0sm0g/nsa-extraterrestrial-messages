"""Regression tests: every number quoted in the README is asserted here.

Run from the repository root:  python -m unittest discover -s tests -v

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from etdecode import callimahos, callimahos_blind, campaigne, campaigne_blind, corpus, pictogram  # noqa: E402


class CorpusTest(unittest.TestCase):
    def test_oliver(self):
        bits, raster = corpus.oliver_bits(), corpus.oliver_raster()
        self.assertEqual(len(bits), 1271)
        self.assertEqual(set(bits), set("01"))
        self.assertEqual(len(raster), 31)
        self.assertTrue(all(len(row) == 41 for row in raster))
        self.assertEqual(bits.count("1"), 261)
        self.assertEqual(sum(row.count("1") for row in raster), 250)

    def test_callimahos(self):
        text = corpus.callimahos()
        self.assertEqual(sorted(text), list(range(1, 31)))
        alphabet = [item.strip() for item in text[1].split(".") if item.strip()]
        self.assertEqual(len(alphabet), 64)                     # the alphabet is sent twice
        self.assertEqual(alphabet[:32], alphabet[32:])
        self.assertEqual(len(set(alphabet)), 32)
        used = set("".join(text.values())) - set(" ,;.()")
        self.assertEqual(used, set(alphabet))

    def test_campaigne(self):
        text = corpus.campaigne()
        self.assertEqual(sorted(text), list(range(1, 32)))
        self.assertEqual(text[1], ["ABCDEFGHJKLMNOPQRSTUV"])    # 21 letters, no I
        self.assertEqual(sum(len(text[n]) for n in range(3, 32)), 260)
        self.assertTrue(set("".join("".join(items) for items in text.values())) <= set(text[1][0] + ","))


class PictogramTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = pictogram.analyse()

    def test_raster_choice(self):
        facts = self.facts
        self.assertEqual(facts["factor_pairs"], [(31, 41), (41, 31)])
        self.assertEqual(sum(facts["corners"][41]), 4)
        self.assertEqual(sum(facts["corners"][31]), 3)
        self.assertGreater(facts["links"][41], facts["links"][31])
        self.assertLess(facts["isolated"][41], facts["isolated"][31])

    def test_misprints(self):
        differences = self.facts["differences"]
        self.assertEqual([d["bit"] for d in differences],
                         [344, 345, 400, 401, 406, 407, 412, 413, 418, 424, 430])
        self.assertTrue(all(d["fig1"] == "1" and d["fig2"] == "0" for d in differences))
        self.assertEqual(self.facts["ones_fig2"], pictogram.INDEPENDENT_PULSE_COUNT)

    def test_content(self):
        facts = self.facts
        self.assertEqual([value for _, value, _ in facts["planets"]], [1, 2, 3, 4, 5, 6, 7, 8])
        self.assertTrue(all(dot for _, _, dot in facts["planets"]))
        self.assertEqual(facts["hand_numeral"][0], 6)
        self.assertEqual(facts["height_numeral"][0], 11)
        self.assertEqual(facts["bracket_rows"], (15, 30))
        self.assertTrue(facts["pointing_arm"])
        self.assertEqual([count for _, count in facts["electrons"]], [1, 6, 8])


class CallimahosTest(unittest.TestCase):
    def test_every_check_passes(self):
        report = callimahos.verify(echo=False)
        self.assertEqual(report.failures, [])
        self.assertEqual(len(report.checks), 119)

    def test_swapping_two_symbols_breaks_statements(self):
        rows, total = callimahos.swap_test()
        self.assertEqual(rows[0][1], total)
        self.assertTrue(all(score < total for _, score in rows[1:]))

    def test_fermat_and_goldbach(self):
        self.assertTrue(callimahos.fermat_goldbach(echo=False))

    def test_agreement_with_the_author(self):
        symbols, words = callimahos.compare_with_author()
        self.assertEqual(len(symbols), 32)
        self.assertTrue(all(agree for _, _, _, agree in symbols))
        self.assertEqual([number for number, _, _ in words], list(range(1, 16)))
        self.assertTrue(callimahos.author_formulations(echo=False))

    def test_euler_identity(self):
        truth, _, _ = callimahos.evaluate("$ Y ¢ & O W M A X Z B # K A L N")
        self.assertTrue(truth)


class CallimahosBlindTest(unittest.TestCase):
    def test_search_returns_the_published_key(self):
        survivors, _ = callimahos_blind.search(echo=False)
        self.assertEqual(len(survivors), 12)
        varying = sorted(s for s in survivors[0] if len(set(str(k[s]) for k in survivors)) > 1)
        self.assertEqual(varying, ["P", "T", "U"])
        canonical, variants = callimahos_blind.notational_variants(survivors)
        self.assertEqual((len(canonical), len(variants)), (6, 6))
        best = callimahos_blind.strongest(canonical)
        self.assertEqual(len(best), 1)
        self.assertEqual(best[0]["base"], 10)
        self.assertEqual(best[0]["TRUE"], "NNB")
        for symbol, role in callimahos.KEY.items():
            if symbol != "@":
                self.assertEqual(best[0][symbol], role, symbol)


class CampaigneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = campaigne.analyse()
        cls.checked = cls.result["checked"]

    def test_totals(self):
        total = sum(len(rows) for rows in self.checked.values())
        true = sum(1 for rows in self.checked.values() for _, _, outcome in rows if outcome["true"])
        self.assertEqual((total, true), (260, 257))

    def test_false_statements(self):
        self.assertEqual([(series, text) for series, text, _, _, _ in self.result["anomalies"]],
                         [(20, "HQLAVBVQLRAVBVRBVAV"), (21, "SUVUAVBVUBVAV"),
                          (26, "SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN")])

    def test_no_statement_has_two_true_readings(self):
        self.assertEqual([row for row in self.result["ambiguity"] if row[4] > 1], [])

    def test_open_points(self):
        score = lambda **change: campaigne.score(self.checked, dict(campaigne.BASELINE, **change),
                                                 campaigne.LOGIC_SERIES)[:2]
        self.assertEqual(score(), (125, 128))
        self.assertEqual(score(H=campaigne.CONVERSE), (112, 128))
        self.assertEqual(score(H=campaigne.IFF), (112, 128))
        self.assertEqual(score(U="le"), (124, 128))
        sets = lambda triple: campaigne.score(self.checked, dict(campaigne.BASELINE, sets=triple), [23, 25, 30])[:2]
        self.assertEqual(sets(("subset", "intersection", "union")), (37, 37))
        self.assertEqual(sets(("superset", "union", "intersection")), (31, 37))
        zero = lambda flag: campaigne.score(self.checked, dict(campaigne.BASELINE, zero_is_natural=flag),
                                            [24, 25, 26, 30])[:2]
        self.assertEqual(zero(True), (49, 50))
        self.assertEqual(zero(False), (48, 50))

    def test_base(self):
        self.assertEqual(campaigne.base_test(8), (26, 26))
        self.assertEqual(campaigne.base_test(10), (20, 26))

    def test_periodic_table(self):
        placed = self.result["placed"]
        self.assertEqual(sorted(placed), list(range(1, 99)))
        self.assertTrue(all(ok for _, ok, _ in self.result["series_31"]))
        self.assertEqual(sum(1 for _, _, note in self.result["series_31"] if "GARBLE" in note), 2)
        self.assertEqual(placed[2], 2)                          # helium stands in the second column
        self.assertEqual(placed[8], 6)                          # oxygen, after the garble is corrected


class CampaigneBlindTest(unittest.TestCase):
    def test_letters_are_forced(self):
        survivors, _ = campaigne_blind.letter_search(echo=False)
        self.assertEqual(len(survivors), 5)
        for letter in "LKMNORJPUQS":
            self.assertEqual(set(key[letter] for key in survivors), set([campaigne.BASELINE[letter]]), letter)
        self.assertEqual(set(key["H"] for key in survivors),
                         set(["eq", campaigne.IMPLIES, campaigne.IFF, campaigne.AND, "TFTF"]))

    def test_connectives(self):
        checked = campaigne.analyse(with_series_31=False)["checked"]
        for token, published in (("UV", campaigne.OR), ("TV", campaigne.AND), ("HV", campaigne.IFF)):
            _, scores = campaigne_blind.connective_scores(checked, token)
            self.assertEqual(scores[0][1], published)
            self.assertGreater(scores[0][0], scores[1][0])
        total, scores = campaigne_blind.connective_scores(checked, "H")
        by_table = dict((table, true) for true, table in scores)
        self.assertEqual((by_table[campaigne.IMPLIES], total), (42, 44))
        for table in (campaigne.IFF, campaigne.AND, "TFTF"):
            self.assertLess(by_table[table], by_table[campaigne.IMPLIES])


if __name__ == "__main__":
    unittest.main()
