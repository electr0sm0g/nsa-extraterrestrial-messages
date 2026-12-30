"""Machine-checked decipherment of the "extraterrestrial" practice messages
published in the NSA Technical Journal (1966-1969).

Modules
-------
corpus            loaders for the transcribed messages in ``data/``
pictogram         Oliver's 1271-bit raster message (Callimahos 1966, Figs. 1-2)
callimahos        Callimahos's 30 transmissions in 32 symbols (1966, Fig. 3)
callimahos_blind  key recovery by exhaustive search over a role menu
campaigne         Campaigne's 31 message series (1966, 1969)
campaigne_blind   exhaustive searches showing the Campaigne key is forced
solutions         the keys and every decoded statement as Markdown (embedded in the README)

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import sys

__version__ = "1.0.0"
__author__ = "Etienne Lacoche"
__email__ = "etienne.lacoche@pm.me"


def prepare_output():
    """Write UTF-8, line by line, whatever the locale.

    The reports contain signs such as "≠" and "⇒", which a redirected output
    encoded in, for example, cp1252 cannot represent.
    """
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", line_buffering=True)
