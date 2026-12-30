"""The README must embed the solutions exactly as the programs produce them.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from etdecode import solutions  # noqa: E402


class ReadmeSolutionsTest(unittest.TestCase):
    def test_readme_embeds_the_current_solutions(self):
        with io.open(solutions.README, encoding="utf-8") as handle:
            embedded = solutions.embedded(handle.read())
        self.assertIsNotNone(embedded, "the solutions markers are missing from README.md")
        self.assertEqual(embedded, solutions.section(),
                         "README.md is stale: run python -m etdecode.solutions --write")


if __name__ == "__main__":
    unittest.main()
