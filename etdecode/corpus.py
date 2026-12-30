"""Loaders for the transcribed messages stored as plain text in ``data/``.

The text files are the single source of truth; nothing in the code duplicates
their content. Lines starting with ``#`` are comments.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import io
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def _lines(name):
    with io.open(os.path.join(DATA_DIR, name), encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip() and not line.startswith("#")]


def _numbered(name):
    table = {}
    for line in _lines(name):
        number, _, text = line.partition(":")
        table[int(number)] = text.strip()
    return table


def oliver_printed_lines():
    """Fig. 1 as printed: 31 lines of 40 bits and a final line of 31 bits."""
    return _lines("oliver_fig1_bits.txt")


def oliver_bits():
    """The 1271-bit string of Fig. 1 (with its printing errors)."""
    return "".join(oliver_printed_lines())


def oliver_raster():
    """Fig. 2 as drawn: 31 rows of 41 cells ('1' = dot)."""
    return _lines("oliver_fig2_raster.txt")


def callimahos():
    """{transmission number: text} for the 30 transmissions of Fig. 3."""
    return _numbered("callimahos_fig3.txt")


def campaigne():
    """{series number: [statement, ...]} for Campaigne's 31 series."""
    return {number: text.split() for number, text in _numbered("campaigne_series.txt").items()}
