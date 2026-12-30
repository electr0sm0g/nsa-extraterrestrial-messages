"""Is Campaigne's key forced by his messages? Two exhaustive searches.

Part 1: the single letters
--------------------------
Series 3 to 17 use twelve letters besides the digits A to G and contain no
variables, so every statement is a closed formula with exactly one parse once
the number of arguments of each letter is fixed. Each of the twelve letters is
tried in each of 41 roles:

* six numbers (0, 8, 9, 10, 12, 16),
* eleven binary operations on numbers,
* six relations (=, not equal, <, >, <=, >=),
* the two non-constant unary truth functions (negation, identity),
* all sixteen binary truth functions.

A key survives when every statement of series 3 to 17 parses completely and
evaluates to "true". The search extends partial keys one letter at a time,
always choosing the letter that completes the most statements, and keeps every
survivor, so the result is the complete list of consistent keys.

Part 2: the connectives
-----------------------
Series 3 to 17 contain only three statements with H, which cannot separate
"implies" from "and" or "if and only if". The later series use H and the
words UV, TV, HV with variables. Each of the four is tried as each of the
sixteen binary truth functions, and the statements that contain it are
model-checked again. Three statements of the corpus are false under any
sensible key (see `campaigne`), so the criterion is the number of true
statements, not their unanimity.

Run:  python -m etdecode.campaigne_blind

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import itertools
import sys

from . import corpus
from .campaigne import (AND, BASELINE, FIXED_DIGITS, IFF, IMPLIES, NUMERIC, OR, ORDER, Skip, TypeMismatch,
                        UNARY_LOGIC, analyse, evaluate, readings, verify)

VALUES = (0, 8, 9, 10, 12, 16)
TRUTH_TABLES = tuple("".join(bits) for bits in itertools.product("TF", repeat=4))
MENU = VALUES + NUMERIC + ORDER + UNARY_LOGIC + TRUTH_TABLES

TABLE_NAME = {
    "TTTT": "always true", "TTTF": "p or q", "TTFT": "q implies p", "TTFF": "p (ignores q)",
    "TFTT": "p implies q", "TFTF": "q (ignores p)", "TFFT": "p if and only if q", "TFFF": "p and q",
    "FTTT": "not both", "FTTF": "exclusive or", "FTFT": "not q", "FTFF": "p and not q",
    "FFTT": "not p", "FFTF": "q and not p", "FFFT": "neither", "FFFF": "always false",
}
ROLE_NAME = {"eq": "=", "ne": "not equal", "lt": "<", "gt": ">", "le": "<=", "ge": ">=", "add": "x + y",
             "sub": "x - y", "rsub": "y - x", "mul": "x * y", "div": "x / y", "rdiv": "y / x", "pow": "x ^ y",
             "rpow": "y ^ x", "max": "max", "min": "min", "mod": "x mod y", "not": "not", "id": "it is true that"}


def describe(role):
    if isinstance(role, int):
        return str(role)
    return TABLE_NAME.get(role) or ROLE_NAME[role]


# ---------------------------------------------------------------------------
# Part 1
# ---------------------------------------------------------------------------
def closed_statements(first=3, last=17):
    text = corpus.campaigne()
    return [(series, statement) for series in range(first, last + 1) for statement in text[series]]


def is_true(statement, sem):
    """True when `statement` has a complete parse that evaluates to True under `sem`."""
    for tree in readings(statement, sem):
        try:
            if evaluate(tree, {}, sem) is True:
                return True
        except (Skip, TypeMismatch, KeyError, OverflowError, ZeroDivisionError):
            continue
    return False


def letter_search(echo=True):
    """Enumerate every assignment of roles to the unknown letters of series 3-17.

    Returns (survivors, history); a survivor is a dict letter -> role.
    """
    say = print if echo else (lambda *a: None)
    statements = closed_statements()
    unknown = []
    for _, statement in statements:
        for letter in statement:
            if letter not in FIXED_DIGITS and letter not in unknown:
                unknown.append(letter)
    frame = dict((name, value) for name, value in BASELINE.items() if name not in unknown)
    needs = dict((statement, frozenset(l for l in statement if l in unknown)) for _, statement in statements)

    say("statements: %d (series 3 to 17); unknown letters: %s; roles tried for each: %d"
        % (len(statements), " ".join(unknown), len(MENU)))
    say("\n%-6s %8s %8s %10s   %s"
        % ("letter", "tried", "checked", "survivors", "roles still possible for this letter"))
    survivors, history, assigned, pending = [{}], [], set(), set(needs)
    while len(assigned) < len(unknown):
        # the letter that completes the most statements; ties go to the one met first
        def completed(letter):
            return [s for s in pending if needs[s] <= assigned | {letter}]
        letter = max((l for l in unknown if l not in assigned), key=lambda l: (len(completed(l)), -unknown.index(l)))
        ready = completed(letter)
        tried, kept = 0, []
        for key in survivors:
            for role in MENU:
                tried += 1
                candidate = dict(key)
                candidate[letter] = role
                sem = dict(frame)
                sem.update(candidate)
                if all(is_true(statement, sem) for statement in ready):
                    kept.append(candidate)
        survivors = kept
        assigned.add(letter)
        pending -= set(ready)
        history.append((letter, tried, len(ready), len(survivors)))
        say("%-6s %8d %8d %10d   %s" % (letter, tried, len(ready), len(survivors),
                                       "; ".join(sorted(set(describe(key[letter]) for key in survivors)))))
        if not survivors:
            raise RuntimeError("no key survives the statements completed by %s" % letter)
    return survivors, history


# ---------------------------------------------------------------------------
# Part 2
# ---------------------------------------------------------------------------
def _contains(tree, token):
    if tree[0] == "op":
        return tree[1] == token or any(_contains(child, token) for child in tree[2:])
    if tree[0] == "given":
        return any(_contains(child, token) for child in tree[1:])
    return False


def connective_scores(checked, token):
    """For each of the 16 truth functions: how many statements containing `token` are true.

    Returns (number of statements, [(true statements, table), ...] best first).
    """
    using = [tree for series in sorted(checked) if series not in (29, 31)
             for _, tree, _ in checked[series] if tree is not None and _contains(tree, token)]
    scores = []
    for table in TRUTH_TABLES:
        sem = dict(BASELINE)
        sem[token] = table
        true = 0
        for tree in using:
            outcome = verify(tree, sem)
            true += bool(outcome["valid"] and outcome["true"])
        scores.append((true, table))
    scores.sort(key=lambda item: -item[0])
    return len(using), scores


def main():
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except AttributeError:
        pass
    print("BLIND SEARCH FOR THE CAMPAIGNE KEY\n")
    print("PART 1. The twelve letters of series 3 to 17")
    survivors, _ = letter_search()
    letters = sorted(survivors[0])
    fixed = [l for l in letters if len(set(key[l] for key in survivors)) == 1]
    open_letters = [l for l in letters if l not in fixed]
    print("\nconsistent keys: %d" % len(survivors))
    print("letters with a single possible role (%d): %s" % (len(fixed), ", ".join(
        "%s = %s" % (l, describe(survivors[0][l])) for l in fixed)))
    for letter in open_letters:
        print("still open: %s in {%s}" % (letter, "; ".join(sorted(set(describe(key[letter]) for key in survivors)))))
    same = all(BASELINE[l] == survivors[0][l] for l in fixed)
    print("the forced roles are those of campaigne.BASELINE: %s" % ("yes" if same else "NO"))

    print("\nPART 2. H, UV, TV and HV as each of the 16 binary truth functions")
    print("(statements of series 3 to 28 and 30 that contain the symbol; true statements out of the total)")
    checked = analyse(with_series_31=False)["checked"]
    # truth functions that Part 1 still allows for H ("=" between truth values is "if and only if")
    allowed_for_h = set(IFF if key["H"] == "eq" else key["H"] for key in survivors)
    for token, published in (("H", IMPLIES), ("UV", OR), ("TV", AND), ("HV", IFF)):
        total, scores = connective_scores(checked, token)
        allowed = allowed_for_h if token == "H" else set(TRUTH_TABLES)
        print("\n   %-3s in %d statements" % (token, total))
        for true, table in scores[:5]:
            print("       %3d / %-3d  %s  %-20s%s%s" % (
                true, total, table, TABLE_NAME[table], "   <- campaigne.BASELINE" if table == published else "",
                "" if table in allowed else
                "   (excluded by Part 1: series 16 needs H false for a true p and a false q)"))
        top = max(true for true, table in scores if table in allowed)
        best = [table for true, table in scores if true == top and table in allowed]
        print("       best of the %d admissible functions: %s; unique: %s; it is the meaning in BASELINE: %s"
              % (len(allowed), " and ".join(TABLE_NAME[table] for table in best), "yes" if len(best) == 1 else "NO",
                 "yes" if best == [published] else "NO"))


if __name__ == "__main__":
    main()
