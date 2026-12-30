"""Is Campaigne's key forced by his messages? Three exhaustive searches.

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
model-checked again. No choice makes every statement of the corpus true
(three are false as printed, see `campaigne`), so the criterion is the number
of true statements, not their unanimity.

Part 3: the connectives together
--------------------------------
Part 2 varies one connective while the other three keep their published
meaning. Part 3 drops that assumption: all four vary at once, over the
statements in which at least one of them joins two statements. The division
into words is that of the published reading, and the variables take every type
that fits it.

Run:  python -m etdecode.campaigne_blind

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import argparse
import itertools
import sys

from . import corpus, prepare_output
from .campaigne import (AND, BASELINE, FIXED_DIGITS, IFF, IMPLIES, NUMERIC, OR, ORDER, Skip, TypeMismatch,
                        UNARY_LOGIC, analyse, domain_of, evaluate, readings, variables, verify)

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

    Returns (number of statements, [(true statements, table), ...] best first, number of
    statements that depend on the choice, being true under some functions and false under others).
    """
    using = [tree for series in sorted(checked) if series not in (29, 31)
             for _, tree, _ in checked[series] if tree is not None and _contains(tree, token)]
    verdicts = []                                     # one row per truth function, one column per statement
    for table in TRUTH_TABLES:
        sem = dict(BASELINE)
        sem[token] = table
        outcomes = [verify(tree, sem) for tree in using]
        verdicts.append([bool(outcome["valid"] and outcome["true"]) for outcome in outcomes])
    scores = sorted(((sum(row), table) for row, table in zip(verdicts, TRUTH_TABLES)), key=lambda item: -item[0])
    return len(using), scores, sum(1 for column in zip(*verdicts) if len(set(column)) > 1)


# ---------------------------------------------------------------------------
# Part 3
# ---------------------------------------------------------------------------
CONNECTIVES = ("H", "UV", "TV", "HV")
COMBINATIONS = tuple(itertools.product(TRUTH_TABLES, repeat=len(CONNECTIVES)))
# A set of combinations is an integer with one bit per combination, so that one pass over the
# values of the variables judges a statement under all 65,536 combinations.
EVERY = (1 << len(COMBINATIONS)) - 1


def _combinations_where(position, row):
    """The combinations in which the connective at `position` is true in that row of its table."""
    return int("".join("1" if tables[position][row] == "T" else "0" for tables in reversed(COMBINATIONS)), 2)


def _true_under(node, env, rows, used):
    """The set of combinations under which `node` is true; for a node that is not a statement, its value."""
    token = node[1] if node[0] == "op" else None
    if token in CONNECTIVES or token in ("Q", "S", "L"):
        parts = [_true_under(child, env, rows, used) for child in node[2:]]
        if all(type(part) is int for part in parts):
            if token == "Q":
                return EVERY ^ parts[0]
            if token == "S":
                return parts[0]
            p, q = parts
            if token == "L":
                return EVERY ^ p ^ q
            used.add(token)
            tt, tf, ft, ff = rows[token]
            not_p, not_q = EVERY ^ p, EVERY ^ q
            return (p & q & tt) | (p & not_q & tf) | (not_p & q & ft) | (not_p & not_q & ff)
    value = evaluate(node, env)
    return (EVERY if value else 0) if isinstance(value, bool) else value


def joint_scores(checked):
    """All four connectives varied together.

    Returns (number of statements, {(table of H, of UV, of TV, of HV): true statements}).
    """
    rows = dict((token, [_combinations_where(position, row) for row in range(4)])
                for position, token in enumerate(CONNECTIVES))
    count, totals = 0, [0] * len(COMBINATIONS)
    for series in sorted(checked):
        if series in (29, 31):
            continue
        for _, tree, outcome in checked[series]:
            condition, body = tree[1:] if tree[0] == "given" else (None, tree)
            if not any(_contains(body, token) for token in CONNECTIVES):
                continue
            names, used, true, seen = variables(tree), set(), EVERY, set()
            domain = domain_of(tree)
            for values in itertools.chain.from_iterable(
                    itertools.product(*[domain[types[name]] for name in names]) for types in outcome["typings"]):
                env = dict(zip(names, values))
                try:
                    if condition is None or evaluate(condition, env):
                        seen.add(_true_under(body, env, rows, used))
                except Skip:
                    continue
            if not used:                              # the connective only joins sets or numbers here
                continue
            for combinations in seen:
                true &= combinations
            count += 1
            for index, bit in enumerate(reversed(bin(true)[2:])):
                totals[index] += bit == "1"
    return count, dict(zip(COMBINATIONS, totals))


def main(argv=None):
    """Print the report; the exit status is 1 unless every search returns the published meanings alone."""
    argparse.ArgumentParser(prog="python -m etdecode campaigne-blind",
                            description=__doc__.split("\n")[0]).parse_args(argv)
    prepare_output()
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
        total, scores, dependent = connective_scores(checked, token)
        allowed = allowed_for_h if token == "H" else set(TRUTH_TABLES)
        print("\n   %-3s in %d statements, of which %d are true under some functions and false under others"
              % (token, total, dependent))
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
        same = same and best == [published]

    print("\nPART 3. H, UV, TV and HV varied together")
    total, totals = joint_scores(checked)
    admissible = dict((tables, true) for tables, true in totals.items() if tables[0] in allowed_for_h)
    print("(the %d statements in which at least one of them joins two statements; %d x 16 x 16 x 16 = %d combinations)"
          % (total, len(allowed_for_h), len(admissible)))
    ranking = sorted(admissible.items(), key=lambda item: -item[1])
    for tables, true in ranking[:5]:
        print("    %3d / %d   %s" % (true, total, "; ".join(
            "%s: %s" % (token, TABLE_NAME[table]) for token, table in zip(CONNECTIVES, tables))))
    best = [tables for tables, true in ranking if true == ranking[0][1]]
    published = tuple(BASELINE[token] for token in CONNECTIVES)
    print("    best: %d combination%s; it is the published one: %s; runner-up: %d true"
          % (len(best), "" if len(best) == 1 else "s", "yes" if best == [published] else "NO",
             max([true for _, true in ranking if true < ranking[0][1]])))
    return 0 if same and best == [published] else 1


if __name__ == "__main__":
    sys.exit(main())
