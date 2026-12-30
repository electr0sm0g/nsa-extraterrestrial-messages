"""Command-line entry point.

    python -m etdecode pictogram [--svg PATH]
    python -m etdecode callimahos
    python -m etdecode callimahos-blind
    python -m etdecode campaigne [--no-repairs]
    python -m etdecode campaigne-blind
    python -m etdecode all

The exit status is 0 when all is well, 1 when a check of `callimahos` or
`campaigne-blind` or `callimahos-blind` does not come out as published, and 2
for a wrong command line. The statements that `campaigne` finds false are
results of the analysis, not failures of the program.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import sys

from . import __author__, __email__, __version__, prepare_output
from . import callimahos, callimahos_blind, campaigne, campaigne_blind, pictogram

COMMANDS = {
    "pictogram": pictogram.main,
    "callimahos": callimahos.main,
    "callimahos-blind": callimahos_blind.main,
    "campaigne": campaigne.main,
    "campaigne-blind": campaigne_blind.main,
}
ORDER = ("pictogram", "callimahos", "callimahos-blind", "campaigne", "campaigne-blind")
# printed as the last line of every report, so that saved output stays signed
SIGNATURE = "etdecode %s -- %s <%s>" % (__version__, __author__, __email__)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    prepare_output()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    command, rest = argv[0], argv[1:]
    if command == "all":
        if rest:
            print("\"all\" takes no arguments\n%s" % __doc__)
            return 2
        status = 0
        for name in ORDER:
            print("\n" + "#" * 110 + "\n# python -m etdecode %s\n" % name + "#" * 110 + "\n")
            status = max(status, COMMANDS[name]([]) or 0)
        print("\n" + SIGNATURE)
        return status
    if command not in COMMANDS:
        print("unknown command %r\n%s" % (command, __doc__))
        return 2
    status = COMMANDS[command](rest) or 0
    print("\n" + SIGNATURE)
    return status


if __name__ == "__main__":
    sys.exit(main())
