"""Regression tests: the main results quoted in the README and in docs/ are asserted here.

Running times are not asserted.

Run from the repository root:  python -m unittest discover -s tests -v

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import contextlib
import hashlib
import io
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from etdecode import __main__ as command_line  # noqa: E402
from etdecode import callimahos, callimahos_blind, campaigne, campaigne_blind, corpus, pictogram  # noqa: E402


def fingerprint(corpus_part):
    """SHA-256 of a transcription, without its comments and whatever the line endings."""
    if isinstance(corpus_part, dict):
        lines = ["%d: %s" % (n, " ".join(text) if isinstance(text, list) else text)
                 for n, text in sorted(corpus_part.items())]
    else:
        lines = list(corpus_part)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


class CommandLineTest(unittest.TestCase):
    def test_output_is_utf8_whatever_the_locale(self):
        environment = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
        for command in (["etdecode", "pictogram"], ["etdecode", "callimahos"]):
            run = subprocess.run([sys.executable, "-m"] + command, cwd=ROOT, env=environment,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("Etienne Lacoche", run.stdout.decode("utf-8"))

    def test_wrong_command_lines_are_refused(self):
        for arguments in (["callimahos", "--bogus"], ["callimahos-blind", "--bogus"], ["campaigne", "--bogus"],
                          ["campaigne-blind", "--bogus"], ["pictogram", "--bogus"], ["all", "--bogus"], ["nonsense"]):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    status = command_line.main(arguments)
                except SystemExit as error:
                    status = error.code
            self.assertEqual(status, 2, arguments)

    def test_exit_status_tells_a_failure(self):
        changed = dict(corpus.callimahos())
        changed[3] = changed[3].replace("A K A L B", "A K A L C", 1)
        with mock.patch.object(corpus, "callimahos", lambda: changed), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(command_line.main(["callimahos"]), 1)


class CorpusTest(unittest.TestCase):
    def test_transcriptions_are_unchanged(self):
        """The files were compared with the scans; a single changed symbol must not go unnoticed.

        After a deliberate correction, check the symbol against the source and update the value.
        """
        for load, expected in (
                (corpus.oliver_printed_lines, "e69a5effb7f9e71addaa9ea8b780ba47f463c06f350bacbfc375fb27004b13d2"),
                (corpus.oliver_raster, "55dad3eeb5e240448633a32d1fe4953da8d09a6fbd5bd1e96abe18c5a18df8b1"),
                (corpus.callimahos, "4b9f0c5e8ae65fff79078e2eeb82607f270e60a1a90f12133b5e9f15d8f54246"),
                (corpus.campaigne, "aeeddbdf2fc637eea0b01c66f11265df9c95b47faa0a6b12188768171f73f824")):
            self.assertEqual(fingerprint(load()), expected, load.__name__)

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
        self.assertEqual([len(text[n]) for n in range(1, 32)],
                         [1, 6, 7, 15, 5, 10, 7, 10, 4, 5, 4, 2, 4, 4, 7, 9, 7, 6, 3, 13, 5, 10, 8, 10, 22, 11, 3, 7,
                          16, 7, 39])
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
        self.assertEqual(facts["first_row_ones"], {41: 2, 31: 1})
        self.assertEqual(facts["links"], {41: 208, 31: 163})
        self.assertEqual(facts["isolated"], {41: 24, 31: 39})

    def test_misprints(self):
        differences = self.facts["differences"]
        self.assertEqual([d["bit"] for d in differences],
                         [344, 345, 400, 401, 406, 407, 412, 413, 418, 424, 430])
        self.assertTrue(all(d["fig1"] == "1" and d["fig2"] == "0" for d in differences))
        self.assertEqual(self.facts["ones_fig2"], pictogram.INDEPENDENT_PULSE_COUNT)
        columns = [d["printed"][1] for d in differences if d["printed"][0] == 11]
        self.assertEqual(columns, [1, 2, 7, 8, 13, 14, 19, 25, 31])      # a step of six, the period of the wave
        self.assertEqual([d["printed"] for d in differences][:2], [(9, 25), (9, 26)])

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
        self.assertEqual(len(report.checks), 120)
        groups = [(1, 2), (3, 17), (18, 21), (22, 24), (25, 25), (29, 29), (27, 28), (30, 30)]
        counts = [sum(1 for n, _, _ in report.checks if first <= n <= last) for first, last in groups]
        # the report files transmission 26 under 25
        self.assertEqual(counts, [10, 78, 9, 5, 6, 4, 7, 1])

    def test_a_wrong_term_is_noticed(self):
        """Changes that leave each transmission well formed but make it say something else."""
        text = corpus.callimahos()
        for number, right, wrong in ((2, "A A A A, D", "A B C D, D"), (2, "A A A A, D", "B B B B, D"),
                                     (16, "KM E", "KM D"),
                                     (18, "CRADAEI", "CRADAEH"), (19, "BRGAHBH", "BRGAHBG"),
                                     (23, "¢ @NNB #", "$ @NNB #"), (22, "B K C L ¢", "B K D L ¢"), (22, "@NNA", "@NNB"),
                                     (24, "@NND", "@NNC"), (25, "Y B", "O C"),
                                     (25, "¢ @A #; ¢", "¢ @A X; ¢"), (14, "L B O F", "L B Q F"),
                                     (26, "D O Q C O & ¢ @NNG # Y C", "D O & ¢ @NNG # Y B"),
                                     (28, "¢ @A # L D", "¢ @B # L D"), (28, "J P C, &", "J P C, $"),
                                     (29, "K B ¢ @D #", "O B ¢ @D #"), (30, "@NAB #, ¢", "@NAB # K ¢"),
                                     (18, "Q C", "Q D"), (18, "M Q G", "K Q G"), (18, "& P D", "& P C"),
                                     (19, "W C *", "W E *"), (19, "Q W D * X", "Q W E * X"),
                                     (24, "AC", "AI"), (24, "ANA", "ANB"),
                                     (28, "M R GG", "M R GF"), (28, "J P C, &", "J P B, &"),
                                     (30, "@NAC", "@NAE")):
            self.assertIn(right, text[number])
            changed = dict(text)
            changed[number] = text[number].replace(right, wrong, 1)
            with mock.patch.object(corpus, "callimahos", lambda: changed):
                failures = callimahos.verify(echo=False).failures
            self.assertTrue(failures, "transmission %d: %r -> %r" % (number, right, wrong))

    def test_swapping_two_symbols_breaks_statements(self):
        rows, total = callimahos.swap_test()
        self.assertEqual(total, 75)
        self.assertEqual([(label[:7], score) for label, score in rows],
                         [("the key", 75), ("K <-> M", 46), ("K <-> O", 40), ("O <-> P", 58), ("T <-> U", 67),
                          ("L <-> S", 11), ("Y <-> Z", 63), ("L <-> V", 71)])

    def test_fermat_and_goldbach(self):
        self.assertTrue(callimahos.fermat_goldbach(echo=False))

    def test_agreement_with_the_author(self):
        symbols, words = callimahos.compare_with_author()
        self.assertEqual(len(symbols), 32)
        self.assertTrue(all(agree for _, _, _, agree in symbols))
        self.assertEqual([number for number, _, _ in words], list(range(1, 16)))
        self.assertTrue(callimahos.author_formulations(echo=False))

    def test_equality_of_roots(self):
        """"±5" states both roots; a single number states that it is one of them."""
        true = lambda statement: callimahos.evaluate(statement)[0]
        self.assertTrue(true("BE Z B L E") and true("BE Z B L M E") and true("BE Z B L KM E"))
        self.assertFalse(true("BE Z B L KM D") or true("BE Z B L D"))

    def test_euler_identity(self):
        truth, _, _ = callimahos.evaluate("$ Y ¢ & O W M A X Z B # K A L N")
        self.assertTrue(truth)


class CallimahosBlindTest(unittest.TestCase):
    def test_search_returns_the_published_key(self):
        survivors, history = callimahos_blind.search(echo=False)
        self.assertEqual(len(callimahos_blind.MENU) + 1, 35)             # 34 roles and the digit 0
        self.assertEqual((callimahos_blind.BASES[0], callimahos_blind.BASES[-1]), (2, 16))
        plain, labelled = callimahos_blind.constraints(corpus.callimahos())
        self.assertEqual((len(plain), len(labelled)), (90, 7))
        self.assertEqual([(name, left) for name, _, _, left in history],
                         [("TRUE", 2), ("K", 70), ("L", 3), ("M", 5), ("N", 4), ("base", 16), ("O", 242), ("P", 1912),
                          ("Q", 11262), ("R", 494), ("S", 494), ("T", 1482), ("U", 2964), ("V", 456), ("W", 15504),
                          ("X", 4896), ("Y", 6456), ("Z", 48), ("*", 48), ("&", 24), ("$", 24), ("¢", 816), ("#", 12)])
        self.assertEqual(sum(tried for _, tried, _, _ in history), 1605551)     # "about 1.6 million partial keys"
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

    def test_what_separates_equality_from_weaker_relations(self):
        """L as "<=" or "approximately equal" fails at one statement only, "the square root of 25 is -5"."""
        key = dict((symbol, role) for symbol, role in callimahos.KEY.items() if symbol != "@")
        self.assertEqual(callimahos_blind.violations(key), [])
        for weaker in ("le", "approx"):
            self.assertEqual(callimahos_blind.violations(dict(key, L=weaker)), ["BE Z B L M E"], weaker)
        self.assertEqual(callimahos_blind.violations(dict(key, L="ge")), ["B K D L E", "F Y B L C E"])


class CampaigneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = []
        cls.result = campaigne.analyse(lambda text="": cls.lines.append(text))
        cls.checked = cls.result["checked"]

    def test_totals(self):
        self.assertEqual(campaigne.tally(self.checked),
                         {"true": 253, "corrected": 3, "false": 3, "undetermined": 1})
        listed = dict((status, [(series, text[:18]) for series in sorted(self.checked)
                                for text, _, outcome in self.checked[series] if outcome["status"] == status])
                      for status in ("corrected", "undetermined"))
        self.assertEqual(listed["corrected"], [(30, "LUVABGDESTVDEFGSTV"), (31, "HVTVQAVDETQUFFTAVJ"),
                                               (31, "JNVBLANNBLBNVBLDBV")])
        self.assertEqual(listed["undetermined"], [(31, "JNVCHAVKSPV")])

    def test_garbled_statement_of_series_30(self):
        ((series, printed), (intended, _)), = campaigne.GARBLES.items()
        self.assertIn(printed, corpus.campaigne()[series])               # the data file keeps the misprint
        self.assertFalse(campaigne.best_reading(printed)[1]["true"])
        self.assertTrue(campaigne.best_reading(intended)[1]["true"])

    def test_false_statements(self):
        self.assertEqual([(series, text) for series, text, _, _, _ in self.result["anomalies"]],
                         [(20, "HQLAVBVQLRAVBVRBVAV"), (21, "SUVUAVBVUBVAV"),
                          (26, "SHUOAVDVOBVCVUPAVBVPACVDV,QLOBVDVN")])

    def test_no_statement_has_two_true_readings(self):
        rows = self.result["ambiguity"]
        self.assertEqual([row for row in rows if row[4] > 1], [])
        self.assertEqual(len(rows), 205)
        self.assertEqual(sum(1 for row in rows if row[2] > 1), 38)
        self.assertEqual(max(row[2] for row in rows), 28)
        self.assertEqual(len(campaigne.readings("HUVLADVLMNADVLARDVB")), 26)

    def test_words_of_any_length_are_tried(self):
        """"a ∈ {1, 2, 3}" can also be cut into JNV, the long word ABCSTV and JAV; that reading is false."""
        verdicts = dict((campaigne.polish(tree), campaigne.verify(tree)["true"])
                        for tree in campaigne.readings("JNVABCSTVJAV"))
        self.assertEqual(verdicts, {"JNV ABC·STV JAV": True, "JNV ABCSTV JAV": False})

    def test_arithmetic_with_square_roots(self):
        root, half = campaigne.Surd(2), Fraction(1, 2)
        compute = campaigne.arithmetic
        self.assertEqual(compute("mul", root, root), 2)
        self.assertEqual(compute("pow", campaigne.Surd(-1), Fraction(2)), -1)
        self.assertEqual(compute("sub", compute("add", root, half), root), half)
        self.assertEqual(compute("mul", compute("div", Fraction(1), compute("add", root, half)),
                                 compute("add", root, half)), 1)
        for lower, higher in ((1, root), (root, Fraction(3, 2)), (campaigne.Surd(2, -1), -1),
                              (campaigne.Surd(2, -1, 1), 0), (0, campaigne.Surd(2, 1, -1))):
            self.assertTrue(campaigne.compare("lt", *[x if isinstance(x, campaigne.Surd) else Fraction(x)
                                                      for x in (lower, higher)]))
        self.assertRaises(campaigne.Skip, compute, "add", root, campaigne.Surd(3))
        self.assertRaises(campaigne.Skip, campaigne.compare, "lt", campaigne.Surd(-1), Fraction(1))

    def test_false_statements_about_number_sets_are_refuted(self):
        """a + b is not always rational: an irrational value must reach the test of membership."""
        for false in ("NKVKAVAJOV", "HTVNKVTVAVBVJOVQLNBVNKVPSVBVJOV", "NKVOAVBVJOV", "NKVKAVAJEV"):
            self.assertFalse(campaigne.best_reading(false)[1]["true"], false)
        self.assertTrue(campaigne.best_reading("HNKVAVJEVNKVKAVAJEV")[1]["true"])

    def test_a_statement_must_hold_for_every_type_that_fits(self):
        """"a ∈ {1, 2, 3, 4} ⇒ a ∈ ℕ" is true, its converse is not, although small sets would satisfy it."""
        tree, outcome, _ = campaigne.best_reading("HJNVAVABCDSTVJNVAVJAV")
        self.assertTrue(outcome["true"])
        self.assertEqual([types["AV"] for types in outcome["typings"]], ["num", "set"])
        converse = campaigne.verify(tree, dict(campaigne.BASELINE, H=campaigne.CONVERSE))
        self.assertEqual((converse["true"], converse["types"]), (False, {"AV": "num"}))
        # "contains", as in the 1969 key: {1, 2, 3, 4} itself, which the statement writes out, refutes it
        contains = campaigne.verify(tree, dict(campaigne.BASELINE, sets=("superset", "union", "intersection")))
        self.assertEqual((contains["true"], contains["counterexample"]), (False, {"AV": frozenset([1, 2, 3, 4])}))

    def test_open_points(self):
        score = lambda **change: campaigne.score(self.checked, dict(campaigne.BASELINE, **change),
                                                 campaigne.LOGIC_SERIES)[:2]
        self.assertEqual(score(), (125, 128))
        self.assertEqual(score(H=campaigne.CONVERSE), (109, 128))
        self.assertEqual(score(H=campaigne.IFF), (109, 128))
        self.assertEqual(score(U="le"), (124, 128))
        sets = lambda triple: campaigne.score(self.checked, dict(campaigne.BASELINE, sets=triple), [23, 25, 30])[:2]
        self.assertEqual(sets(("subset", "intersection", "union")), (37, 37))
        self.assertEqual(sets(("superset", "union", "intersection")), (30, 37))
        self.assertEqual(sets(("subset", "union", "intersection")), (30, 37))
        self.assertEqual(sets(("superset", "intersection", "union")), (27, 37))
        zero = lambda flag: campaigne.score(self.checked, dict(campaigne.BASELINE, zero_is_natural=flag),
                                            [24, 25, 26, 30])[:2]
        self.assertEqual(zero(True), (49, 50))
        self.assertEqual(zero(False), (48, 50))

    def test_base(self):
        self.assertEqual(campaigne.base_test(8), (19, 19))
        for base in range(9, 17):
            self.assertEqual(campaigne.base_test(base), (13, 19), base)
        self.assertFalse(campaigne.has_numeral(campaigne.best_reading("NKVTVABJAV")[0]))     # TV, not a numeral

    def test_limits(self):
        self.assertEqual([outcome["true"] for _, _, outcome in self.checked[29]], [True] * 16)
        self.assertTrue(any("1/e = 0.367879" in line and line.endswith("ok") for line in self.lines))
        # a term that does not fit the general term is false, and so is the limit
        terms = ["NKVPABJCV", "NKVPACBTJCV", "NKVPBCJCV", "NKVPANVJCV", "LNLVJCVN"]
        self.assertEqual([ok for _, ok in campaigne.series_29(terms, lambda *a: None)],
                         [True, True, False, True, False])

    def test_limit_of_the_other_sequence(self):
        """The message only says that the limit is a real number; that it is 1/e is computed, not assumed."""
        for old, new, name in (("", "", "1/e = 0.367879"), ("RMA", "RKA", "not identified")):
            lines = []
            statements = [text.replace(old, new) for text in corpus.campaigne()[29] if "JBV" in text]
            campaigne.series_29(statements, lambda *a: lines.append(" ".join(a)))
            self.assertTrue(any("∈ ℝ" in line and name in line for line in lines), lines)

    def test_rule_for_the_columns(self):
        """(0 < a and a < 18) ⇒ JO[a] ∈ CHA is judged by computing it, not by comparing strings."""
        silent = lambda *a: None
        for text, expected in (("HTVUNAVUAVBBTJNVJOAVVCHAV", True), ("HTVUNAVUAVBATJNVJOAVVCHAV", True),
                               ("HTVUNAVUAVBETJNVJOAVVCHAV", False)):
            (_, ok, _), = campaigne.series_31([text], silent)[0]
            self.assertIs(ok, expected, text)

    def test_periodic_table(self):
        placed = self.result["placed"]
        self.assertEqual(sorted(placed), list(range(1, 99)))
        self.assertEqual([text for text, ok, _ in self.result["series_31"] if not ok], ["JNVCHAVKSPV"])
        self.assertEqual(sum(1 for _, _, note in self.result["series_31"] if "GARBLE" in note), 2)
        self.assertEqual(sorted(set(placed.values())), list(range(1, 19)))                   # 18 columns
        self.assertEqual(sorted(set(campaigne.period_of(z) for z in placed)), list(range(1, 8)))    # 7 periods
        self.assertEqual(placed[2], 2)                          # helium stands in the second column
        self.assertEqual(placed[8], 6)                          # oxygen, after the garble is corrected

    def test_wrong_periodic_table_is_noticed(self):
        """Lithium placed twice; an eighth period; a nineteenth column."""
        silent = lambda *a: None
        column_1 = next(text for text in corpus.campaigne()[31] if text.endswith("JOAV") and "BL" in text)
        for wrong in (column_1.replace("BLCV", "BLCVBLCV"), "JNVJRANVCHAV", "JNVJOBCVCHAV"):
            (_, ok, _), = campaigne.series_31([wrong], silent)[0]
            self.assertIs(ok, False, wrong)
        (_, ok, _), = campaigne.series_31([column_1], silent)[0]
        self.assertIs(ok, True)


class CampaigneBlindTest(unittest.TestCase):
    def test_letters_are_forced(self):
        survivors, _ = campaigne_blind.letter_search(echo=False)
        self.assertEqual(len(campaigne_blind.MENU), 41)
        self.assertEqual(len(campaigne_blind.closed_statements()), 100)
        self.assertEqual(len(survivors), 5)
        for letter in "LKMNORJPUQS":
            self.assertEqual(set(key[letter] for key in survivors), set([campaigne.BASELINE[letter]]), letter)
        self.assertEqual(set(key["H"] for key in survivors),
                         set(["eq", campaigne.IMPLIES, campaigne.IFF, campaigne.AND, "TFTF"]))

    def test_connectives(self):
        checked = campaigne.analyse(with_series_31=False)["checked"]
        for token, published, statements, best, second, dependent in (
                ("UV", campaigne.OR, 15, 14, 12, 11), ("TV", campaigne.AND, 27, 27, 22, 15),
                ("HV", campaigne.IFF, 3, 3, 2, 3)):
            total, scores, depend = campaigne_blind.connective_scores(checked, token)
            self.assertEqual(scores[0][1], published)
            self.assertEqual((total, scores[0][0], scores[1][0], depend), (statements, best, second, dependent), token)
        total, scores, _ = campaigne_blind.connective_scores(checked, "H")
        by_table = dict((table, true) for true, table in scores)
        self.assertEqual((by_table[campaigne.IMPLIES], total), (42, 44))
        self.assertEqual(by_table[campaigne.IFF], 26)
        for table in (campaigne.AND, "TFTF"):
            self.assertLess(by_table[table], by_table[campaigne.IFF])

        # all four at once, H being one of the functions that series 3 to 17 allow
        total, totals = campaigne_blind.joint_scores(checked)
        self.assertEqual((total, len(totals)), (52, 16 ** 4))
        allowed = (campaigne.IMPLIES, campaigne.IFF, campaigne.AND, "TFTF")
        ranking = sorted(((true, tables) for tables, true in totals.items() if tables[0] in allowed), reverse=True)
        self.assertEqual(ranking[0], (49, (campaigne.IMPLIES, campaigne.OR, campaigne.AND, campaigne.IFF)))
        self.assertEqual(ranking[1][0], 48)


if __name__ == "__main__":
    unittest.main()
