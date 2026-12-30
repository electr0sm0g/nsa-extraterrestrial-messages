"""Command-line entry point.

    python -m etdecode pictogram [--svg PATH]
    python -m etdecode callimahos
    python -m etdecode callimahos-blind
    python -m etdecode campaigne [--no-repairs]
    python -m etdecode campaigne-blind
    python -m etdecode all

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import sys

from . import __author__, __email__, __version__
from . import callimahos, callimahos_blind, campaigne, campaigne_blind, pictogram

COMMANDS = {
    "pictogram": lambda argv: pictogram.main(argv),
    "callimahos": lambda argv: callimahos.main(),
    "callimahos-blind": lambda argv: callimahos_blind.main(),
    "campaigne": lambda argv: campaigne.main(argv),
    "campaigne-blind": lambda argv: campaigne_blind.main(),
}
ORDER = ("pictogram", "callimahos", "callimahos-blind", "campaigne", "campaigne-blind")
# printed as the last line of every report, so that saved output stays signed
SIGNATURE = "etdecode %s -- %s <%s>" % (__version__, __author__, __email__)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    command, rest = argv[0], argv[1:]
    if command == "all":
        for name in ORDER:
            print("\n" + "#" * 110 + "\n# python -m etdecode %s\n" % name + "#" * 110 + "\n")
            COMMANDS[name]([])
        print("\n" + SIGNATURE)
        return 0
    if command not in COMMANDS:
        print("unknown command %r\n%s" % (command, __doc__))
        return 2
    COMMANDS[command](rest)
    print("\n" + SIGNATURE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
