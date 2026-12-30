"""Recover the Callimahos key by exhaustive search, with no key given.

`callimahos.KEY` was found by hand and agrees with the author's own key
(journal p. 109). This module asks whether a program that knows nothing but
the cipher text and a menu of candidate roles arrives at the same key, and
whether any other key is equally consistent.

What the program is given
-------------------------
* The cipher text, cut into statements at the long pauses.
* Transmission (2), which defines ten symbols by counting strokes.
* A menu of 34 roles that an unknown symbol may play (five additive and four
  multiplicative operators, four power operators, seven relations, four
  prefix and two postfix functions, five constants, two brackets, the
  fractional point), plus the digit zero; and the number bases 2 to 16.
* The convention that "@" introduces a dictionary word, and that an item
  consisting of a bracketed word alone is a label on the statement before it.
  Transmission (23) labels seven statements with two different words, which
  can only be verdicts: one of the two words must mean "true", the other
  "false". Which is which is left to the search.

What it requires of a key
-------------------------
* Every word-free statement of transmissions (3) to (30) parses and is true.
  A statement that ends in a dangling additive operator is an unfinished
  series: its partial sum only has to agree with the other side to within
  10 per cent.
* The seven labelled statements of (23) are true or false as labelled.

The search assigns the unknown symbols in order of first appearance and
abandons a partial key as soon as one statement whose symbols are all
assigned fails, so it enumerates EVERY consistent key.

Result
------
Twelve keys are consistent. They agree on the base (10), on which word means
"true", and on 18 of the 21 unknown symbols. They differ in three places:

* P, the division sign, can also be parsed as a prefix reciprocal sign,
  because "x times the reciprocal of y" is "x divided by y". This is the
  same operation written two ways, not a second meaning.
* T can be ">", ">=" or "not equal"; U can be "<" or "<=". Truth alone
  cannot separate a relation from a weaker one that holds in every example.

Setting the notational variant aside leaves six keys, and exactly one of them
is at least as strong as the other five: `callimahos.KEY`.

That L is "=" and not "<=" or "approximately equal" rests on one statement,
"the square root of 25 is -5", where an order relation compares the principal
root, 5. `search(without=["BE Z B L M E"])` (about two minutes) shows what
happens without it: 11,172 keys, none of them the strongest.

Run:  python -m etdecode.callimahos_blind

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import argparse
import re
import sys

from . import corpus, prepare_output
from .callimahos import (ADDITIVE, CONSTANTS, DIGITS, EvalError, KEY, MULTIPLICATIVE, POSTFIX, POWER,
                         PREFIX, RELATIONS, WORDS, evaluate, statements)

MENU = ADDITIVE + MULTIPLICATIVE + POWER + RELATIONS + PREFIX + POSTFIX + tuple(sorted(CONSTANTS)) + (
    "open", "close", "point")
BASES = tuple(range(2, 17))
SERIES_TOLERANCE = 0.10

# (stronger, weaker): the weaker relation holds whenever the stronger one does
WEAKENINGS = {("eq", "le"), ("eq", "ge"), ("eq", "approx"), ("lt", "le"), ("lt", "ne"),
              ("gt", "ge"), ("gt", "ne")}

LABEL = re.compile(r"^\S @(\w+) \S$")


def digits_from_counting(text):
    """Read transmission (2): n strokes, a pause, the symbol for n."""
    key = {}
    for item in statements(text):
        strokes, symbol = [part.strip() for part in item.split(",")]
        strokes = strokes.split()
        if len(set(strokes)) != 1:
            raise ValueError("strokes are not all the same symbol: %r" % item)
        key[strokes[0]] = "1"
        key[symbol] = str(len(strokes)) if len(strokes) < 10 else "ten"
    return key


def constraints(text):
    """Split the corpus into word-free statements and labelled statements.

    Returns (plain, labelled): plain is a list of (transmission, statement);
    labelled is a list of (transmission, statement, label word).
    """
    plain, labelled = [], []
    for n in sorted(text):
        if n < 3:
            continue
        items = statements(text[n])
        for i, item in enumerate(items):
            if LABEL.match(item):
                continue
            following = LABEL.match(items[i + 1]) if i + 1 < len(items) else None
            if following:
                labelled.append((n, item, following.group(1)))
            elif "@" not in item:
                plain.append((n, item))
    return plain, labelled


def holds(item, key, base):
    """True when some reading of `item` is a true statement under `key`."""
    try:
        truth, values, open_ended = evaluate(item, key, base=base)
        if truth:
            return True
        if open_ended and key.get(item[-1]) in ADDITIVE and len(values) == 2:
            left, right = [complex(v[0] if isinstance(v, list) else v) for v in values]
            if abs(left - right) <= SERIES_TOLERANCE * max(abs(left), abs(right)):
                return True
    except EvalError:
        pass
    if "," in item:                                 # the pause may separate two statements
        try:
            return all(evaluate(part, key, base=base)[0] for part in item.split(","))
        except EvalError:
            return False
    return False


def violations(key, base=10):
    """The statements that rule `key` out; its two verdict words are those of `callimahos.WORDS`."""
    plain, labelled = constraints(corpus.callimahos())
    return ([item for _, item in plain if not holds(item, key, base)]
            + [item for _, item, word in labelled if judged(item, key, base) != (WORDS[word] == "TRUE")])


def judged(item, key, base):
    """Truth value of a labelled statement, or None when it does not parse."""
    try:
        return bool(evaluate(item, key, base=base)[0])
    except EvalError:
        return None


def plan(plain, labelled, known):
    """Order the unknowns and attach each constraint to the unknown that completes it."""
    order = []
    for _, item in plain:
        for symbol in item:
            if symbol not in " ," and symbol not in known and symbol not in order:
                order.append(symbol)

    def needs_base(item):
        return any(len(group) > 1 for group in item.replace(",", " ").split())

    # the base becomes an unknown right after the symbols of the first statement with a multi-symbol group
    first = next(item for _, item in plain if needs_base(item))
    after = max(order.index(symbol) for symbol in first if symbol in order)
    order.insert(after + 1, "base")
    order.insert(0, "TRUE")

    def last_needed(item, is_labelled):
        indices = [order.index(symbol) for symbol in item if symbol in order]
        if needs_base(item):
            indices.append(order.index("base"))
        if is_labelled:
            indices.append(0)
        return max(indices) if indices else 0

    schedule = dict((name, ([], [])) for name in order)
    for n, item in plain:
        schedule[order[last_needed(item, False)]][0].append(item)
    for n, item, word in labelled:
        schedule[order[last_needed(item, True)]][1].append((item, word))
    return order, schedule


def search(echo=True, without=()):
    """Enumerate every consistent key. Returns (survivors, history).

    `without` lists statements to leave out, to see what they contribute.
    """
    text = corpus.callimahos()
    say = print if echo else (lambda *a: None)
    known = digits_from_counting(text[2])
    plain, labelled = constraints(text)
    plain = [(n, item) for n, item in plain if item not in without]
    words = sorted(set(word for _, _, word in labelled))
    order, schedule = plan(plain, labelled, known)
    say("given by counting in (2): %s" % ", ".join(
        "%s=%s" % (s, r.replace("ten", "10")) for s, r in sorted(known.items())))
    say("unknowns, in order of first appearance: %s" % " ".join(order[1:]))
    say("constraints: %d word-free statements that must be true, %d statements labelled %s\n"
        % (len(plain), len(labelled), " or ".join(words)))
    say("%-6s %8s %8s %10s   %s" % ("symbol", "tried", "checked", "survivors", "values still possible for this symbol"))

    survivors, history = [dict(known)], []
    for name in order:
        must_hold, must_match = schedule[name]
        tried, kept = 0, []
        for key in survivors:
            if name == "TRUE":
                options = words
            elif name == "base":
                options = BASES
            else:
                used = set(role for symbol, role in key.items() if len(symbol) == 1 and role in DIGITS)
                options = tuple(d for d in sorted(DIGITS) if d not in used) + MENU
            for option in options:
                tried += 1
                candidate = dict(key)
                candidate[name] = option
                base = candidate.get("base", 10)
                if all(holds(item, candidate, base) for item in must_hold) and all(
                        judged(item, candidate, base) == (word == candidate["TRUE"]) for item, word in must_match):
                    kept.append(candidate)
        survivors = kept
        history.append((name, tried, len(must_hold) + len(must_match), len(survivors)))
        say("%-6s %8d %8d %10d   %s" % (name, tried, len(must_hold) + len(must_match), len(survivors),
                                       ", ".join(sorted(set(str(key[name]) for key in survivors)))))
        if not survivors:
            raise RuntimeError("no key survives the statements completed by %s" % name)
    return survivors, history


def at_least_as_strong(first, second):
    return all(first[s] == second[s] or (first[s], second[s]) in WEAKENINGS for s in first)


# (variant, canonical): two ways of writing one operation
SAME_OPERATION = (("recip", "div"),)


def notational_variants(survivors):
    """Split the survivors into (canonical keys, notational variants of a canonical key)."""
    index = set(frozenset(key.items()) for key in survivors)
    canonical, variants = [], []
    for key in survivors:
        twin = False
        for symbol, role in key.items():
            for variant_role, canonical_role in SAME_OPERATION:
                if role == variant_role:
                    other = dict(key)
                    other[symbol] = canonical_role
                    twin = twin or frozenset(other.items()) in index
        (variants if twin else canonical).append(key)
    return canonical, variants


def strongest(survivors):
    """Keys that are at least as strong as every other survivor."""
    return [key for key in survivors if all(at_least_as_strong(key, other) for other in survivors)]


def main(argv=None):
    """Print the report; the exit status is 1 unless the search returns `callimahos.KEY` alone."""
    argparse.ArgumentParser(prog="python -m etdecode callimahos-blind",
                            description=__doc__.split("\n")[0]).parse_args(argv)
    prepare_output()
    print("BLIND SEARCH FOR THE CALLIMAHOS KEY")
    print("menu: %d roles per unknown symbol, plus the digit 0; bases %d to %d\n" % (len(MENU), BASES[0], BASES[-1]))
    survivors, _ = search()
    varying = [s for s in survivors[0] if len(set(str(k[s]) for k in survivors)) > 1]
    print("\nKeys consistent with every statement and every verdict: %d" % len(survivors))
    if varying:
        print("They differ only in: %s" % "; ".join(
            "%s in {%s}" % (s, ", ".join(sorted(set(str(k[s]) for k in survivors)))) for s in varying))
    canonical, variants = notational_variants(survivors)
    print("Notational variants set aside: %d  (a prefix reciprocal sign after an operand: \"x times 1/y\" is \"x / y\")"
          % len(variants))
    print("Keys with distinct meanings: %d" % len(canonical))
    best = strongest(canonical)
    print("Keys at least as strong as all the others: %d" % len(best))
    agreed = len(best) == 1
    for found in best:
        reference = dict((s, r) for s, r in KEY.items() if s != "@")
        same = all(found.get(s) == r for s, r in reference.items())
        agreed = agreed and same
        print("   base %s; the word meaning \"true\" is %s" % (found["base"], found["TRUE"]))
        print("   identical to callimahos.KEY, and so to the author's key (p. 109), on all %d symbols: %s"
              % (len(reference), "yes" if same else "NO"))
        if not same:
            print("   differences: %s" % ", ".join("%s: %s (KEY has %s)" % (s, found.get(s), r)
                                                   for s, r in sorted(reference.items()) if found.get(s) != r))
    return 0 if agreed else 1


if __name__ == "__main__":
    sys.exit(main())
