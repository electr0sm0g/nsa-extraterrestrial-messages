"""Campaigne's 31 message series (NSA Technical Journal, 1966 and 1969).

The language is prefix (Polish) notation written without any separator, so
even the division into words is ambiguous. This module

1. enumerates EVERY syntactic reading of each statement,
2. model-checks each reading: exact rationals, a few square roots, booleans
   and small sets are substituted for the variables, under every assignment
   of types to variables; a true reading holds under all those that fit,
3. keeps the reading that makes the statement true, or reports the statement
   as false with a counterexample and, when one exists, the one-symbol
   correction that would make it true. A statement that the source garbles by
   one symbol (`GARBLES`, and two in series 31) is judged after correction and
   counted apart; the one statement whose meaning cannot be known is counted
   as undetermined, not as true,
4. settles by counting the meanings that the 1969 key leaves open
   (direction of H, strictness of U, the set words JNV / UV / TV, whether
   zero is a natural number, the number base).

The meaning of every operator is taken from a table (`BASELINE`), so the same
machinery can evaluate the corpus under any other table; `campaigne_blind`
uses this to show that the table is forced.

Run:  python -m etdecode.campaigne [--no-repairs]

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import argparse
import functools
import itertools
import math
import re
import sys
from fractions import Fraction

from . import corpus, prepare_output

sys.setrecursionlimit(10000)

# ---------------------------------------------------------------------------
# The key
# ---------------------------------------------------------------------------
FIXED_DIGITS = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "G": 7}     # given by counting (series 2)
NUMBER_SETS = ("JAV", "JOV", "JEV")
SEQUENCES = ("JBV", "JCV")
BINARY_WORDS = ("NKV", "JNV", "UV", "TV", "HV")
RESERVED = NUMBER_SETS + SEQUENCES + ("NKV", "JNV", "NLV", "STV")

# Binary truth functions are written as their table for (T,T), (T,F), (F,T), (F,F).
IMPLIES, CONVERSE, IFF, AND, OR = "TFTT", "TTFT", "TFFT", "TFFF", "TTTF"

NUMERIC = ("add", "sub", "rsub", "mul", "div", "rdiv", "pow", "rpow", "max", "min", "mod")
ORDER = ("eq", "ne", "lt", "gt", "le", "ge")
UNARY_LOGIC = ("not", "id")

BASELINE = {
    # values
    "N": 0, "J": 8,
    # single letters
    "L": "eq", "K": "add", "M": "sub", "O": "mul", "P": "div", "R": "pow", "U": "lt",
    "Q": "not", "S": "id", "H": IMPLIES,
    # words
    "UV": OR, "TV": AND, "HV": IFF, "NKV": "member", "JNV": "within",
    # parameters
    "base": 8,                                        # numerals end in T and are octal
    "sets": ("subset", "intersection", "union"),      # JNV, UV, TV when applied to sets
    "zero_is_natural": True,                          # is 0 in JAV?
}

MEANING = [
    ("A B C D E F G", "the digits 1 to 7"),
    ("N", "0"),
    ("J", "8, a number outside the digit set"),
    ("L x y", "x = y (also: equivalent statements, equal sets)"),
    ("K x y", "x + y"), ("M x y", "x - y"), ("O x y", "x * y"), ("P x y", "x / y"), ("R x y", "x to the power y"),
    ("U x y", "x < y (strict)"),
    ("Q p", "not p; on a set, its complement"),
    ("S p", "it is true that p"),
    ("H p q", "p implies q"),
    ("digits + T", "a numeral in base 8"),
    ("letters + V", "a word: variable or name"),
    ("UV p q", "p or q; on sets, the INTERSECTION"),
    ("TV p q", "p and q; on sets, the UNION; on numbers, \"x and y\" named together"),
    ("HV p q", "p if and only if q"),
    ("NKV x s", "x is a member of s (also: s contains the number set x)"),
    ("JNV x s", "x is contained in s (subset; member when x is a single object)"),
    ("JAV, JOV, JEV", "the natural numbers (0 included), the rationals, the reals"),
    ("JBV, JCV", "names of sequences"),
    ("NLV s", "the limit of the sequence s"),
    ("digits + STV", "the set whose members are those digits"),
    ("CHAV", "the periodic table"),
    ("JRn V, JOn V, BLn V", "period n, column n, element of atomic number n (n in octal)"),
    ("KSPV", "unknown: occurs once"),
]


def arity(role):
    if isinstance(role, int):
        return 0
    return 1 if role in UNARY_LOGIC else 2


# ---------------------------------------------------------------------------
# Values
# ---------------------------------------------------------------------------
class Skip(Exception):
    """This assignment lies outside what can be computed exactly (0/0, √2 + √3, 2^(1/2) ...)."""


class TypeMismatch(Exception):
    """The reading is ill-typed: it has no meaning."""


class Undefined(object):
    def __repr__(self):
        return "undefined"


UNDEFINED = Undefined()


class Surd(object):
    """a + b√k with a, b rational, b not 0 and k one of 2, 3, 5 (irrational) or -1 (imaginary).

    Sums, products and quotients within one k are exact; two different k are not mixed.
    """

    def __init__(self, k, b=1, a=0):
        self.k, self.b, self.a = k, Fraction(b), Fraction(a)
        self.hash = hash((self.k, self.b, self.a))

    def __eq__(self, other):
        return isinstance(other, Surd) and (self.k, self.b, self.a) == (other.k, other.b, other.a)

    def __hash__(self):
        return self.hash

    def __float__(self):
        return float(self.a) + float(self.b) * self.k ** 0.5

    def __repr__(self):
        root = "%s√(%s)" % ({1: "", -1: "-"}.get(self.b, "%s×" % self.b), self.k)
        return root if self.a == 0 else "%s + %s" % (self.a, root)


class Listing(frozenset):
    """Several objects named together: "x and y" (TV applied to numbers)."""


class NumberSet(object):
    def __init__(self, name, rank):
        self.name, self.rank = name, rank

    def contains(self, x, sem):
        if x is UNDEFINED:
            return False
        if isinstance(x, Surd):
            return self.name == "JEV" and x.k > 0
        if self.name == "JAV":
            return x.denominator == 1 and (x >= 0 if sem["zero_is_natural"] else x >= 1)
        return True                                  # JOV (rationals), JEV (reals)


SETS = {"JAV": NumberSet("JAV", 0), "JOV": NumberSet("JOV", 1), "JEV": NumberSet("JEV", 2)}
# Set variables range over the subsets of a universe with one natural, one other rational and one
# irrational member, so that no set variable is contained in ℕ or in ℚ by accident.
MEMBERS = (Fraction(1), Fraction(1, 2), Surd(2))
UNIVERSE = frozenset(MEMBERS)
SUBSETS = [frozenset(c) for r in range(4) for c in itertools.combinations(MEMBERS, r)]
DOMAIN = {
    "num": [Fraction(x) for x in (-3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9)] + [Fraction(1, 2), Fraction(-1, 2)]
           + [Surd(2), Surd(3), Surd(5), Surd(-1)],
    "bool": [True, False],
    "set": SUBSETS,
}
SMALL = {"num": [Fraction(x) for x in (-2, -1, 0, 1, 2, 3, 4)] + [Fraction(1, 2)], "bool": [True, False],
         "set": SUBSETS}
POSITIVE = {"num": [Fraction(x) for x in (1, 2, 3, 4, 7)] + [Fraction(1, 2), Fraction(3, 2)],
            "bool": [True, False], "set": SUBSETS}
TYPE_ORDER = ("num", "bool", "set")


def is_number(x):
    return isinstance(x, (Fraction, Surd, Undefined))


@functools.lru_cache(maxsize=1 << 16)
def _surd_arithmetic(role, a, b):
    """add, sub, mul, div and natural powers in the field of the numbers x + y√k, for one k."""
    if role == "pow":
        if isinstance(b, Surd) or b.denominator != 1 or not 0 <= b <= 64:
            raise Skip()
        power = Fraction(1)
        for _ in range(int(b)):
            power = arithmetic("mul", power, a)
        return power
    if isinstance(a, Surd) and isinstance(b, Surd) and a.k != b.k:
        raise Skip()
    k = a.k if isinstance(a, Surd) else b.k
    (p, q), (r, s) = [(x.a, x.b) if isinstance(x, Surd) else (x, Fraction(0)) for x in (a, b)]
    if role == "div":                                 # multiply by the conjugate of the divisor
        norm = r * r - k * s * s
        if norm == 0:
            return UNDEFINED
        role, r, s = "mul", r / norm, -s / norm
    if role == "add":
        x, y = p + r, q + s
    elif role == "sub":
        x, y = p - r, q - s
    elif role == "mul":
        x, y = p * r + k * q * s, p * s + q * r
    else:
        raise Skip()
    return Surd(k, y, x) if y else x


def _sign(x):
    """The sign of a real number x + y√k, computed exactly."""
    if isinstance(x, Surd):
        if x.k < 0:
            raise Skip()                              # imaginary numbers are not ordered
        if x.a * x.b >= 0:
            return 1 if x.b > 0 else -1
        larger = x.a if x.a * x.a > x.k * x.b * x.b else x.b
        return 1 if larger > 0 else -1
    return (x > 0) - (x < 0)


def arithmetic(role, a, b):
    if not (is_number(a) and is_number(b)):
        raise TypeMismatch()
    if a is UNDEFINED or b is UNDEFINED:
        return UNDEFINED
    if role in ("rsub", "rdiv", "rpow"):
        role, a, b = role[1:], b, a
    if isinstance(a, Surd) or isinstance(b, Surd):
        return _surd_arithmetic(role, a, b)
    if role == "add":
        return a + b
    if role == "sub":
        return a - b
    if role == "mul":
        return a * b
    if role == "div":
        return UNDEFINED if b == 0 else a / b
    if role == "mod":
        return UNDEFINED if b == 0 else a % b
    if role == "max":
        return max(a, b)
    if role == "min":
        return min(a, b)
    if role == "pow":
        if b.denominator != 1:
            raise Skip()
        exponent = int(b)
        if a == 0 and exponent < 0:
            return UNDEFINED
        if abs(exponent) > 4096:
            raise Skip()
        return a ** exponent
    raise TypeMismatch()


def compare(role, a, b):
    if is_number(a) and is_number(b):
        if a is UNDEFINED or b is UNDEFINED:
            raise Skip()
        if role in ("eq", "ne"):
            return (a == b) == (role == "eq")
        difference = _sign(arithmetic("sub", a, b))
        return {"lt": difference < 0, "gt": difference > 0, "le": difference <= 0, "ge": difference >= 0}[role]
    if role in ("eq", "ne") and ((isinstance(a, bool) and isinstance(b, bool))
                                 or (isinstance(a, frozenset) and isinstance(b, frozenset))):
        return (a == b) == (role == "eq")
    raise TypeMismatch()


def evaluate(node, env, sem=BASELINE):
    kind = node[0]
    if kind == "num":
        return node[1]
    if kind == "var":
        return env[node[1]]
    if kind == "const":
        if node[1] in SETS:
            return SETS[node[1]]
        raise TypeMismatch()                          # a sequence name; see series 29
    if kind == "set":
        return frozenset(evaluate(item, env, sem) for item in node[1])

    token = node[1]
    role = sem[token]
    args = [evaluate(arg, env, sem) for arg in node[2:]]

    if role in NUMERIC:
        return arithmetic(role, args[0], args[1])
    if role in ORDER:
        return compare(role, args[0], args[1])
    if role == "not":
        a = args[0]
        if isinstance(a, bool):
            return not a
        if isinstance(a, frozenset) and not isinstance(a, Listing):
            if not a <= UNIVERSE:
                raise Skip()
            return UNIVERSE - a
        raise TypeMismatch()
    if role == "id":
        if not isinstance(args[0], bool):
            raise TypeMismatch()
        return args[0]
    if role == "member":
        return _member(args[0], args[1], sem)
    if role == "within":
        return _within(args[0], args[1], sem)

    # a binary truth function, possibly overloaded on sets (UV, TV) and on numbers (TV)
    a, b = args
    if isinstance(a, bool) and isinstance(b, bool):
        return role[(0 if a else 2) + (0 if b else 1)] == "T"
    if token == "TV" and (is_number(a) or isinstance(a, Listing)) and (is_number(b) or isinstance(b, Listing)):
        left = a if isinstance(a, Listing) else Listing([a])
        right = b if isinstance(b, Listing) else Listing([b])
        return Listing(left | right)
    if token in ("UV", "TV") and isinstance(a, frozenset) and isinstance(b, frozenset) \
            and not isinstance(a, Listing) and not isinstance(b, Listing):
        operation = sem["sets"][1] if token == "UV" else sem["sets"][2]
        return (a & b) if operation == "intersection" else (a | b)
    raise TypeMismatch()


def _member(a, b, sem):
    if not isinstance(b, NumberSet):
        raise TypeMismatch()
    if is_number(a):
        return b.contains(a, sem)
    if isinstance(a, Listing):
        return all(b.contains(x, sem) for x in a)
    if isinstance(a, NumberSet):
        return a.rank <= b.rank
    raise TypeMismatch()


def _within(a, b, sem):
    subset = sem["sets"][0] == "subset"               # otherwise JNV is read "contains"
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(b, Listing):
        raise TypeMismatch()
    if isinstance(a, Listing):
        if isinstance(b, NumberSet):
            return subset and all(b.contains(x, sem) for x in a)
        if isinstance(b, frozenset):
            return subset and all(x in b for x in a)
        raise TypeMismatch()
    if isinstance(a, frozenset) and isinstance(b, frozenset):
        return a <= b if subset else a >= b
    if isinstance(b, NumberSet) and (is_number(a) or isinstance(a, frozenset)):
        if not subset:
            return False                              # a finite object does not contain an infinite set
        return all(b.contains(x, sem) for x in (a if isinstance(a, frozenset) else [a]))
    if is_number(a) and isinstance(b, frozenset):
        return (a in b) if subset else False
    raise TypeMismatch()


# ---------------------------------------------------------------------------
# Exhaustive parsing
# ---------------------------------------------------------------------------
def symbol_value(symbol, sem):
    if symbol in FIXED_DIGITS:
        return FIXED_DIGITS[symbol]
    role = sem.get(symbol)
    return role if isinstance(role, int) else None


def readings(text, sem=BASELINE, limit=4000):
    """All complete parses of `text`, as trees."""
    n, base = len(text), sem["base"]

    @functools.lru_cache(maxsize=None)
    def parse(i):
        if i >= n:
            return ()
        out = []
        symbol = text[i]
        for word in BINARY_WORDS:
            if text.startswith(word, i):
                for left, j in parse(i + len(word)):
                    for right, k in parse(j):
                        out.append((("op", word, left, right), k))
        for name in NUMBER_SETS + SEQUENCES:
            if text.startswith(name, i):
                out.append((("const", name), i + 3))
        role = sem.get(symbol)
        if role is not None and not isinstance(role, int) and len(symbol) == 1:
            if arity(role) == 2:
                for left, j in parse(i + 1):
                    for right, k in parse(j):
                        out.append((("op", symbol, left, right), k))
            else:
                for operand, j in parse(i + 1):
                    out.append((("op", symbol, operand), j))
        value = symbol_value(symbol, sem)
        if value is not None:
            k = i
            while k < n and symbol_value(text[k], sem) is not None and symbol_value(text[k], sem) < base:
                k += 1
            if k > i and k < n and text[k] == "T":                  # numeral: digits + T
                number = 0
                for digit in text[i:k]:
                    number = number * base + symbol_value(digit, sem)
                out.append((("num", Fraction(number), text[i:k + 1]), k + 1))
            if k > i and text.startswith("STV", k):                 # set: digits + STV
                items = tuple(("num", Fraction(symbol_value(d, sem)), d) for d in text[i:k])
                out.append((("set", items), k + 3))
            out.append((("num", Fraction(value), symbol), i + 1))
        end = text.find("V", i)                                     # word: the letters up to the next V
        if end > i and text[i:end + 1] not in RESERVED:
            out.append((("var", text[i:end + 1]), end + 1))
        return tuple(out[:limit])

    return [tree for tree, end in parse(0) if end == n]


def variables(node, found=None):
    found = [] if found is None else found
    if node[0] == "var":
        if node[1] not in found:
            found.append(node[1])
    elif node[0] == "set":
        for item in node[1]:
            variables(item, found)
    elif node[0] in ("op", "given"):
        for child in node[2:] if node[0] == "op" else node[1:]:
            variables(child, found)
    return found


def size(node):
    if node[0] in ("num", "var", "const"):
        return 1
    if node[0] == "set":
        return 1 + len(node[1])
    return 1 + sum(size(child) for child in (node[2:] if node[0] == "op" else node[1:]))


def _core(tree):
    """The statement proper, without a side condition or an outer "it is true that"."""
    if tree[0] == "given":
        tree = tree[2]
    if tree[0] == "op" and tree[1] == "S":
        tree = tree[2]
    return tree


def _evaluate_statement(tree, env, sem):
    if tree[0] == "given":                            # ("given", condition, statement)
        condition = evaluate(tree[1], env, sem)
        value = evaluate(tree[2], env, sem)
        if not (isinstance(condition, bool) and isinstance(value, bool)):
            raise TypeMismatch()
        return (not condition) or value
    return evaluate(tree, env, sem)


def written_sets(node):
    """The sets of numbers that a reading writes out, such as {1, 2, 3}."""
    if node[0] == "set" and not variables(node):
        return [evaluate(node, {})]
    children = node[2:] if node[0] == "op" else node[1:] if node[0] == "given" else ()
    return [found for child in children for found in written_sets(child)]


def domain_of(tree, domain=None):
    """The values tried for the variables of a reading."""
    if domain is None:                                # keep five-variable statements tractable
        domain = SMALL if len(variables(tree)) > 4 else DOMAIN
    written = [found for found in dict.fromkeys(written_sets(tree)) if found not in domain["set"]]
    return dict(domain, set=domain["set"] + written) if written else domain


def verify(tree, sem=BASELINE, domain=None, order=TYPE_ORDER):
    """Model-check one reading. It is true if it holds for every type of value that fits its variables.

    Returns a dict: valid, true, evaluated, holds, counterexample, types, premise_met, typings. The
    figures are those of the first typing that fits or, if some typing refutes the reading, of the
    one that comes closest to holding; `typings` lists every typing that fits.
    """
    domain = domain_of(tree, domain)
    names = variables(tree)
    core = _core(tree)
    implication = core[0] == "op" and core[1] == "H"
    outcomes = []
    for types in itertools.product(order, repeat=len(names)):
        evaluated = holds = premise_met = 0
        counterexample = None
        well_typed = True
        for values in itertools.product(*[domain[t] for t in types]):
            env = dict(zip(names, values))
            try:
                result = _evaluate_statement(tree, env, sem)
            except TypeMismatch:
                well_typed = False
                break
            except Skip:
                continue
            if not isinstance(result, bool):
                well_typed = False
                break
            evaluated += 1
            if result:
                holds += 1
            elif counterexample is None:
                counterexample = env
            if implication:
                try:
                    premise_met += evaluate(core[2], env, sem) is True
                except (Skip, TypeMismatch):
                    pass
        if well_typed and evaluated:
            outcomes.append(dict(valid=True, true=(holds == evaluated), evaluated=evaluated, holds=holds,
                                 counterexample=counterexample, types=dict(zip(names, types)),
                                 premise_met=premise_met))
    if not outcomes:
        return dict(valid=False, true=False, evaluated=0, holds=0, counterexample=None, types={}, premise_met=0,
                    typings=[])
    refuted = [outcome for outcome in outcomes if not outcome["true"]]
    shown = max(refuted, key=lambda outcome: Fraction(outcome["holds"], outcome["evaluated"])) \
        if refuted else outcomes[0]
    return dict(shown, typings=[outcome["types"] for outcome in outcomes])


def best_reading(text, sem=BASELINE, order=TYPE_ORDER, condition=None):
    """Among all readings, the true one (failing that, the best-typed one).

    Returns (tree, outcome, stats) with stats = (readings, well-typed readings, true readings).
    """
    candidates = []
    trees = readings(text, sem)
    for tree in trees:
        if condition is not None:
            tree = ("given", condition, tree)
        outcome = verify(tree, sem, order=order)
        if outcome["valid"]:
            names = variables(tree)
            rank = (not outcome["true"], len(names), sum(len(name) for name in names), size(tree))
            candidates.append((rank, tree, outcome))
    if not candidates:
        return None, None, (len(trees), 0, 0)
    candidates.sort(key=lambda item: item[0])
    true_trees = set(repr(tree) for _, tree, outcome in candidates if outcome["true"])
    return candidates[0][1], candidates[0][2], (len(trees), len(candidates), len(true_trees))


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
SET_NAME = {"JAV": "ℕ", "JOV": "ℚ", "JEV": "ℝ", "JBV": "sequence JB", "JCV": "sequence JC"}
INFIX = {"add": "+", "sub": "−", "mul": "×", "div": "÷", "eq": "=", "lt": "<", "le": "≤", "gt": ">", "ge": "≥",
         "ne": "≠"}


def show_number(value):
    if isinstance(value, Fraction):
        return str(value.numerator) if value.denominator == 1 else "%d/%d" % (value.numerator, value.denominator)
    return repr(value)


def plain(node, types=None, sem=BASELINE):
    """Readable infix rendering of a tree."""
    types = types or {}
    kind = node[0]
    if kind == "num":
        return show_number(node[1])
    if kind == "var":
        return node[1][:-1].lower()
    if kind == "const":
        return SET_NAME[node[1]]
    if kind == "set":
        return "{" + ", ".join(plain(item) for item in node[1]) + "}"
    if kind == "given":
        return "%s   [given %s]" % (plain(node[2], types, sem), plain(node[1], types, sem))

    def sort_of(x):
        if x[0] == "var":
            return types.get(x[1], "num")
        if x[0] == "set":
            return "set"
        if x[0] == "op":
            role = sem[x[1]]
            if x[1] in ("UV", "TV") or role == "not":
                return sort_of(x[2])
            if role in NUMERIC:
                return "num"
            return "bool"
        return "num"

    def wrap(x):
        text = plain(x, types, sem)
        simple = x[0] in ("num", "var", "const", "set") or (x[0] == "op" and sem[x[1]] == "not")
        return text if simple else "(" + text + ")"

    token, role, args = node[1], sem[node[1]], node[2:]
    if role == "pow":
        return "%s^%s" % (wrap(args[0]), wrap(args[1]))
    if role == "eq" and sort_of(args[0]) == "bool":
        return "%s ⇔ %s" % (wrap(args[0]), wrap(args[1]))
    if role in INFIX:
        return "%s %s %s" % (wrap(args[0]), INFIX[role], wrap(args[1]))
    if role == "not":
        if sort_of(args[0]) == "set":
            return "∁" + wrap(args[0])
        return "not(" + plain(args[0], types, sem) + ")"
    if role == "id":
        return "TRUE: " + plain(args[0], types, sem)
    if role == "member":
        return "%s %s %s" % (wrap(args[0]), "⊂" if args[0][0] == "const" else "∈", wrap(args[1]))
    if role == "within":
        return "%s %s %s" % (wrap(args[0]), "⊆" if sort_of(args[0]) == "set" else "∈", wrap(args[1]))
    if token in ("UV", "TV"):
        sort = sort_of(args[0])
        if sort == "set":
            operation = sem["sets"][1] if token == "UV" else sem["sets"][2]
            return "%s %s %s" % (wrap(args[0]), "∩" if operation == "intersection" else "∪", wrap(args[1]))
        if sort == "num":
            return "%s and %s" % (plain(args[0], types, sem), plain(args[1], types, sem))
    connective = {IMPLIES: "⇒", IFF: "⇔", AND: "and", OR: "or", CONVERSE: "⇐"}.get(role, "<%s>" % role)
    return "%s %s %s" % (wrap(args[0]), connective, wrap(args[1]))


def polish(node):
    """The tree rewritten with blanks, to show how the string was divided."""
    kind = node[0]
    if kind == "num":
        return node[2]
    if kind in ("var", "const"):
        return node[1]
    if kind == "set":
        return "".join(item[2] for item in node[1]) + "·STV"
    if kind == "given":
        return polish(node[2]) + " , " + polish(node[1])
    return node[1] + " " + " ".join(polish(child) for child in node[2:])


def show_env(env):
    def one(value):
        if isinstance(value, frozenset):
            return "{" + ",".join(show_number(x) for x in sorted(value, key=float)) + "}"
        if isinstance(value, bool):
            return "true" if value else "false"
        return show_number(value)
    return ", ".join("%s=%s" % (name[:-1].lower(), one(value)) for name, value in sorted(env.items()))


# ---------------------------------------------------------------------------
# Repairing a garbled statement: the smallest edit that makes it true
# ---------------------------------------------------------------------------
ALPHABET = "ABCDEFGHJKLMNOPQRSTUV"


def neighbours(text):
    """Every string one keying error away from `text`, with a description of the edit."""
    seen, out = set([text]), []
    edits = [(text[:i] + text[i + 1:], "delete %s at position %d" % (text[i], i + 1)) for i in range(len(text))]
    edits += [(text[:i] + c + text[i + 1:], "%s -> %s at position %d" % (text[i], c, i + 1))
              for i in range(len(text)) for c in ALPHABET if c != text[i]]
    edits += [(text[:i] + c + text[i:], "insert %s at position %d" % (c, i + 1))
              for i in range(len(text) + 1) for c in ALPHABET]
    for candidate, edit in edits:
        if candidate not in seen:
            seen.add(candidate)
            out.append((candidate, edit))
    return out


def repairs(text, sem=BASELINE, condition=None, allowed_variables=None, limit=3):
    """One-symbol corrections that make the statement true.

    Returns (true for all values, true for positive numbers only). Corrections that
    are true only because their premise can never hold are not counted.
    """
    everywhere, positive_only = [], []
    for candidate, edit in neighbours(text):
        for tree in readings(candidate, sem, limit=300):
            names = variables(tree)
            if len(names) > 4 or (allowed_variables is not None and not set(names) <= allowed_variables):
                continue
            full = ("given", condition, tree) if condition is not None else tree
            core = _core(full)
            implication = core[0] == "op" and core[1] == "H"
            quick = verify(full, sem, SMALL)
            if quick["valid"] and quick["true"] and quick["evaluated"] > 1:
                thorough = verify(full, sem)
                if thorough["true"] and (not implication or thorough["premise_met"] > 0):
                    everywhere.append((candidate, edit, full))
                    break
            elif quick["valid"] and not everywhere:
                restricted = verify(full, sem, POSITIVE)
                if restricted["valid"] and restricted["true"] and restricted["evaluated"] > 1 \
                        and (not implication or restricted["premise_met"] > 0):
                    positive_only.append((candidate, edit, full))
                    break
        if len(everywhere) >= limit:
            break
    return everywhere, positive_only[:1]


# ---------------------------------------------------------------------------
# Series 29: sequences and limits
# ---------------------------------------------------------------------------
def _to_float(node, env):
    if node[0] == "num":
        return float(node[1])
    if node[0] == "var":
        return float(env[node[1]])
    x, y = _to_float(node[2], env), _to_float(node[3], env)
    return {"add": x + y, "sub": x - y, "mul": x * y, "div": x / y, "pow": x ** y}[BASELINE[node[1]]]


def _is_instance(general, term):
    """Is `term` the general term with the variable replaced by one expression throughout?"""
    bound = {}

    def unify(g, t):
        if g[0] == "var":
            if "n" in bound:
                return bound["n"] == t
            bound["n"] = t
            return True
        if g[0] != t[0] or len(g) != len(t):
            return False
        if g[0] == "num":
            return g[1] == t[1]
        return g[1] == t[1] and all(unify(a, b) for a, b in zip(g[2:], t[2:]))

    return unify(general, term)


def series_29(statements, say=print):
    """Each sequence is given by sample terms and a general term; the announced limit is recomputed."""
    results = []                                      # [statement, verdict]; a term is judged when its limit comes
    terms, general, closed = {}, {}, {}
    for text in statements:
        match = re.match(r"^NKV(.+)(JBV|JCV)$", text)
        if match and not text.startswith("NKVNLV"):
            body, name = match.group(1), match.group(2)
            trees = [tree for tree in readings(body) if tree[0] in ("op", "num") and set(variables(tree)) <= {"NV"}]
            tree = sorted(trees, key=size)[0]
            if closed.get(name):                      # the name is reused for a new sequence
                terms[name], closed[name] = [], False
                general.pop(name, None)
            terms.setdefault(name, []).append((len(results), tree))
            if variables(tree):
                general[name] = tree
                say("   %-28s %s is in %s   <- general term" % (text, plain(tree), SET_NAME[name]))
            else:
                try:
                    value = " = " + show_number(evaluate(tree, {}))
                except Skip:
                    value = ""
                say("   %-28s %s%s is in %s" % (text, plain(tree), value, SET_NAME[name]))
            results.append([text, False])
            continue
        name = re.search(r"NLV(JBV|JCV)", text).group(1)
        formula = general[name]
        closed[name] = True
        conforming = True
        for index, term in terms[name]:               # the general term defines the sequence; the others must fit it
            results[index][1] = bool(variables(term)) or _is_instance(formula, term)
            conforming = conforming and results[index][1]
        samples = [_to_float(formula, {"NV": 10.0 ** k}) for k in (2, 4, 6)]
        if text.startswith("L"):
            announced = symbol_value(text[-1], BASELINE)
            ok = abs(samples[-1] - announced) < 1e-3 and conforming
            say("   %-28s lim %s = %d   [general term at n = 10^2, 10^4, 10^6: %.6f, %.6f, %.6f]   %s"
                % (text, SET_NAME[name], announced, samples[0], samples[1], samples[2], "ok" if ok else "FAILED"))
        else:
            ok = abs(samples[2] - samples[1]) < 1e-3 and conforming
            limit = "1/e = %.6f" % math.exp(-1) if abs(samples[2] - math.exp(-1)) < 1e-6 else "not identified"
            say("   %-28s (lim %s) ∈ ℝ   [n = 10^2, 10^4, 10^6: %.6f, %.6f, %.6f -> %s]   %s"
                % (text, SET_NAME[name], samples[0], samples[1], samples[2], limit, "ok" if ok else "FAILED"))
        say("   %28s   all sample terms are instances of the general term: %s" % ("", "yes" if conforming else "NO"))
        results.append([text, ok])
    return [tuple(row) for row in results]


# ---------------------------------------------------------------------------
# Series 31: the periodic table
# ---------------------------------------------------------------------------
ELEMENTS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr "
            "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu "
            "Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf").split()
PERIOD_ENDS = (2, 10, 18, 36, 54, 86, 118)
# message column (JO1 ... JO18) -> IUPAC group: the main groups first, then the transition groups
COLUMN_TO_GROUP = {1: 1, 2: 2, 3: 13, 4: 14, 5: 15, 6: 16, 7: 17, 8: 18, 9: 3, 10: 4, 11: 5, 12: 6,
                   13: 7, 14: 8, 15: 9, 16: 10, 17: 11, 18: 12}
COLUMN_NAME = {1: "IA: H and the alkali metals", 2: "IIA: He and the alkaline earths", 3: "IIIA", 4: "IVA",
               5: "VA", 6: "VIA", 7: "VIIA: halogens", 8: "noble gases Ne to Rn",
               9: "IIIB with the lanthanides and actinides", 10: "IVB", 11: "VB", 12: "VIB", 13: "VIIB",
               14: "VIII (Fe)", 15: "VIII (Co)", 16: "VIII (Ni)", 17: "IB", 18: "IIB"}


def period_of(z):
    return next(p for p, end in enumerate(PERIOD_ENDS, 1) if z <= end)


def group_of(z):
    """IUPAC group (1-18); lanthanides and actinides are counted in group 3."""
    if z == 1:
        return 1
    if z == 2:
        return 18
    if 57 <= z <= 71 or 89 <= z <= 103:
        return 3
    period = period_of(z)
    rank = z - PERIOD_ENDS[period - 2]               # position within the period
    if period in (2, 3):
        return rank if rank <= 2 else rank + 10
    if period in (4, 5):
        return rank
    return rank if rank <= 2 else (3 if rank == 3 else rank - 14)


def octal(text):
    value = 0
    for digit in text:
        value = value * 8 + symbol_value(digit, BASELINE)
    return value


def _indexed_words(text):
    """Split a run of JRnV / JOnV / BLnV words; report a word whose final V is missing."""
    words, i, garbled = [], 0, None
    while i < len(text):
        match = re.match(r"(JR|JO|BL)((?:(?!BL|JR|JO)[A-GN])+)(V?)", text[i:])
        if not match:
            break
        if match.group(3) == "":
            garbled = match.group(0)
        words.append((match.group(1), match.group(2)))
        i += len(match.group(0))
    return words, text[i:], garbled


def series_31(statements, say=print):
    """Check every statement of series 31 against the real periodic table.

    Returns ([(statement, verdict, note), ...], {atomic number: column}). The verdict
    is None for the one statement whose meaning cannot be determined.
    """
    results, placed, twice = [], {}, []
    size_of = {"JR": len(PERIOD_ENDS), "JO": len(COLUMN_TO_GROUP)}      # 7 periods, 18 columns
    for text in statements:
        ok, reading, note = None, "", ""
        if text == "JNVCHAVKSPV":
            reading = "CHA ∈ KSP   (KSP occurs nowhere else: its meaning cannot be determined)"
        elif re.match(r"^JNV(JR|JO)[A-GN]+VCHAV$", text):
            match = re.match(r"^JNV(JR|JO)([A-GN]+)VCHAV$", text)
            ok = 1 <= octal(match.group(2)) <= size_of[match.group(1)]
            reading = "%s%d ∈ CHA" % (match.group(1), octal(match.group(2)))
        elif text.startswith("JNVJ") and text.endswith("STVCHAV"):
            words, rest, _ = _indexed_words(text[3:-7])
            numbers = [octal(index) for _, index in words]
            ok = rest == "" and numbers == list(range(1, size_of[words[0][0]] + 1))
            reading = "{%s%d ... %s%d} ⊆ CHA   (%d words, numbered 1 to %d without a gap)" % (
                words[0][0], numbers[0], words[0][0], numbers[-1], len(numbers), numbers[-1])
        elif re.match(r"^HTVU[A-GN]AVUAV[A-GN]+TJNVJOAVVCHAV$", text):
            match = re.match(r"^HTVU([A-GN])AVUAV([A-GN]+)TJNVJOAVVCHAV$", text)
            low, high = octal(match.group(1)), octal(match.group(2))
            covered = [a for a in range(1, 100) if low < a < high]
            ok = bool(covered) and all(1 <= a <= size_of["JO"] for a in covered)
            reading = "(%d < a and a < %d) ⇒ JO[a] ∈ CHA   (a variable index inside a word: JO·AV·V)" % (low, high)
            note = "strict bound: the rule covers JO1 to JO17; JO18 is asserted separately (JNVJOBBVCHAV)"
        elif text.startswith("HVTV"):
            match = re.match(r"^HVTVQ(U?)AV([A-GN]+?)(T?)QU([A-GN]+)TAVJNVBLAVVJR([A-G])V$", text)
            low, high, period = octal(match.group(2)), octal(match.group(4)), octal(match.group(5))
            real = [z for z in range(1, 99) if period_of(z) == period]
            ok = (real[0], real[-1]) == (low, high)
            reading = "(not(a < %d) and not(%d < a)) ⇔ BL[a] ∈ JR%d   [period %d really is Z = %d to %d]" % (
                low, high, period, period, real[0], real[-1])
            if match.group(1) == "":
                note = "GARBLE: a U is missing (QAV... instead of QUAV...)"
        elif re.match(r"^JNVBL[A-GN]+VJR[A-G]V$", text):
            match = re.match(r"^JNVBL([A-GN]+)VJR([A-G])V$", text)
            z, period = octal(match.group(1)), octal(match.group(2))
            ok = period_of(z) == period
            reading = "BL%d ∈ JR%d   [%s, Z = %d, period %d]" % (z, period, ELEMENTS[z - 1], z, period_of(z))
        elif text.startswith("JNV") and re.search(r"JO[A-GN]+V$", text):
            match = re.match(r"^JNV((?:TV)*)(.*?)(STV)?JO([A-GN]+)V$", text)
            column = octal(match.group(4))
            words, rest, garbled = _indexed_words(match.group(2))
            numbers = [octal(index) for _, index in words]
            corrected = list(numbers)
            if garbled:
                # a word without its final V: the smallest repair reads its last symbol as the missing V
                i = [index for _, index in words].index(garbled[2:])
                corrected[i] = octal(garbled[2:-1])
                note = ("GARBLE: %s has no final V (its last symbol was keyed instead of V); as it stands it is "
                        "BL%d = %s, already in JO9; read %sV = BL%d = %s"
                        % (garbled, numbers[i], ELEMENTS[numbers[i] - 1], garbled[:-1], corrected[i],
                           ELEMENTS[corrected[i] - 1]))
            if match.group(1) and match.group(3):
                note = (note + "; " if note else "") + "mixed syntax: both TV...TV and STV are used (redundant)"
            group = COLUMN_TO_GROUP[column]
            again = [z for z in corrected if z in placed or corrected.count(z) > 1]
            twice += again
            ok = rest == "" and not again and all(group_of(z) == group or (group == 2 and z == 2) for z in corrected)
            for z in corrected:
                placed[z] = column
            reading = "{%s} ⊆ JO%d   [%s]" % (", ".join(ELEMENTS[z - 1] for z in corrected), column,
                                              COLUMN_NAME[column])
        results.append((text, ok if ok is None else bool(ok), note))
        short = text if len(text) <= 44 else text[:20] + "…" + text[-20:]
        say("   %-45s %s   %s" % (short, reading, "undetermined" if ok is None else "ok" if ok else "FAILED"))
        if note:
            say("   %45s   note: %s" % ("", note))

    missing = [z for z in range(1, 99) if z not in placed]
    say("\n   Elements placed in a column: %d of 98; missing: %s; placed twice: %s"
        % (len(placed), missing or "none", sorted(set(twice)) or "none"))
    say("\n   The table rebuilt from the message (rows = periods JR1 to JR7; columns in MESSAGE order):")
    say("        " + "".join("%-4s" % ("JO%d" % column) for column in range(1, 19)))
    for period in range(1, 8):
        row = ""
        for column in range(1, 19):
            cell = [z for z in sorted(placed) if placed[z] == column and period_of(z) == period]
            row += "%-4s" % ((ELEMENTS[cell[0] - 1] + ("…" if len(cell) > 1 else "")) if cell else "·")
        say("   JR%d  %s" % (period, row))
    say("   (JO9, periods 6 and 7: La to Lu, Z = 57-71, and Ac to Cf, Z = 89-98, share one cell each)")
    return results, placed


# ---------------------------------------------------------------------------
# The whole corpus
# ---------------------------------------------------------------------------
TITLES = {
    3: "L = \"is equal to\"", 4: "K = addition", 5: "associativity of +", 6: "M = subtraction",
    7: "N = zero", 8: "O = multiplication", 9: "associativity of ×", 10: "R = power",
    11: "checks", 12: "checks", 13: "J = 8, a number outside the digit set", 14: "P = division",
    15: "U = \"is less than\"", 16: "Q = \"it is false that\"", 17: "S = \"it is true that\"; H = implication",
    18: "T = end of a numeral in base 8", 19: "octal positional notation",
    20: "V = end of a word; variables; algebra", 21: "UV = \"or\"", 22: "TV = \"and\"",
    23: "sets: JNV, UV, TV", 24: "NKV = membership; JAV = the natural numbers",
    25: "properties of ℕ", 26: "JOV = the rationals", 27: "HV = logical equivalence",
    28: "JEV = the reals (irrationals; no imaginary numbers)", 30: "STV = \"the set of\"",
}


# Statements that the source prints with one wrong symbol, where the author's key gives the intended one.
# {(series, statement as printed): (statement as intended, note)}
GARBLES = {
    (30, "LUVABGDESTVDEFGSTVDESTV"): (
        "LUVABCDESTVDEFGSTVDESTV",
        "GARBLE: G is printed for C in the first set, which makes the statement false; section 30 of the 1969 key "
        "reads \"12345\", so read ABCDE"),
}
STATUSES = ("true", "corrected", "false", "undetermined")


def status_of(verdict, note=""):
    """One of STATUSES, from a verdict (True, False or None) and the note that goes with it."""
    if verdict is None:
        return "undetermined"
    if not verdict:
        return "false"
    return "corrected" if "GARBLE" in note else "true"


def tally(checked):
    """How many statements of `checked` have each status."""
    counts = dict((status, 0) for status in STATUSES)
    for rows in checked.values():
        for _, _, outcome in rows:
            counts[outcome["status"]] += 1
    return counts


def type_order(series, text):
    """Which type to try first for the variables (it only affects how a statement is displayed)."""
    if series == 23:
        return ("set", "num", "bool")
    if series == 27 or (series == 22 and text[:3] in ("LTV", "LUV")):
        return ("bool", "num", "set")
    return TYPE_ORDER


def analyse(say=None, with_series_31=True):
    """Parse and model-check series 3-31. Returns a dict of results (used by the report and the tests).

    result["checked"][series] lists (statement as printed, reading, outcome); outcome["status"]
    is one of STATUSES, and the reading of a garbled statement is that of its correction.
    """
    say = say or (lambda *a: None)
    text = corpus.campaigne()
    checked, anomalies, ambiguity = {}, [], []
    for series in range(3, 31):
        if series == 29:
            say("\n-- Series 29 -- sequences given by their terms; NLV = \"the limit of\"")
            checked[29] = [(t, None, {"true": ok, "status": status_of(ok), "note": ""})
                           for t, ok in series_29(text[29], say)]
            continue
        say("\n-- Series %d -- %s" % (series, TITLES[series]))
        checked[series] = []
        for printed in text[series]:
            statement, note = GARBLES.get((series, printed), (printed, ""))
            if note:
                tree, outcome, _ = best_reading(printed, BASELINE, type_order(series, printed))
                say("   %-34s %-44s %s   %s" % (printed, polish(tree), plain(tree, outcome["types"]),
                                                "ok" if outcome["true"] else "FALSE as printed"))
                say("   %34s   note: %s" % ("", note))
            body, _, side = statement.partition(",")
            condition = best_reading(side)[0] if side else None
            tree, outcome, stats = best_reading(body, BASELINE, type_order(series, statement), condition)
            ambiguity.append((series, printed) + stats)
            if tree is None:
                say("   %-34s NO READING   FAILED" % statement)
                anomalies.append((series, statement, None, None, condition))
                checked[series].append((statement, None, {"true": False, "status": "false", "note": ""}))
                continue
            outcome["status"], outcome["note"] = status_of(outcome["true"], note), note
            extra = ""
            core = _core(tree)
            if outcome["true"] and core[0] == "op" and core[1] == "H" and outcome["premise_met"] == 0:
                extra = "   (premise never met in the tested domain)"
            if note:
                extra += "   (after correction)"
            say("   %-34s %-44s %s   %s%s" % (statement, polish(tree), plain(tree, outcome["types"]),
                                              "ok" if outcome["true"] else "FALSE", extra))
            if not outcome["true"]:
                say("   %34s   counterexample: %s   (true in %d of %d cases)"
                    % ("", show_env(outcome["counterexample"]), outcome["holds"], outcome["evaluated"]))
                anomalies.append((series, statement, tree, outcome, condition))
            checked[series].append((printed, tree, outcome))
    results_31, placed = ([], {})
    if with_series_31:
        say("\n-- Series 31 -- CHAV: the periodic table (98 elements, H to Cf)")
        results_31, placed = series_31(text[31], say)
        checked[31] = [(t, None, {"true": bool(ok), "status": status_of(ok, note), "note": note})
                       for t, ok, note in results_31]
    return {"checked": checked, "anomalies": anomalies, "ambiguity": ambiguity,
            "series_31": results_31, "placed": placed}


def score(checked, sem, series_list):
    """How many of the stored readings of `series_list` are true under the semantics `sem`."""
    true = total = 0
    false = []
    for series in series_list:
        for statement, tree, _ in checked[series]:
            if tree is None:
                continue
            total += 1
            outcome = verify(tree, sem)
            if outcome["valid"] and outcome["true"]:
                true += 1
            else:
                false.append("%d:%s" % (series, statement))
    return true, total, false


LOGIC_SERIES = list(range(15, 29)) + [30]


def has_numeral(tree):
    """Does the reading contain a numeral ending in T? (The letter T also occurs in the word TV.)"""
    if tree[0] == "num":
        return tree[2].endswith("T")
    return any(has_numeral(child) for child in tree[1:] if isinstance(child, tuple))


def base_test(base):
    """Statements with a T-numeral (series 18-20, 24, 25) that are true when numerals are read in `base`.

    Returns (true statements, statements with a T-numeral).
    """
    text = corpus.campaigne()
    sem = dict(BASELINE, base=base)
    using = [statement for series in (18, 19, 20, 24, 25) for statement in text[series]
             if "T" in statement and has_numeral(best_reading(statement)[0])]
    outcomes = [best_reading(statement, sem)[1] for statement in using]
    return sum(1 for outcome in outcomes if outcome and outcome["true"]), len(using)


def report(with_repairs=True):
    line = "=" * 110
    text = corpus.campaigne()
    print(line + "\nKEY\n" + line)
    for symbol, meaning in MEANING:
        print("   %-20s %s" % (symbol, meaning))

    print("\n" + line)
    print("VERIFICATION OF THE 31 SERIES")
    print("cipher | division into words | plain | verdict (true for every tested value of the variables)")
    print(line)
    print("\n-- Series 1 -- the alphabet: %d symbols, in the order %s" % (len(text[1][0]), text[1][0]))
    print("\n-- Series 2 -- counting: n strokes, then the digit")
    for item in text[2]:
        strokes, digit = item.split(",")
        print("   %-12s %d strokes -> %s = %d   %s" % (item, len(strokes), digit, FIXED_DIGITS[digit],
                                                      "ok" if len(strokes) == FIXED_DIGITS[digit] else "FAILED"))
    result = analyse(print)
    checked, anomalies = result["checked"], result["anomalies"]

    # ------------------------------------------------------------------ ambiguity
    several = [row for row in result["ambiguity"] if row[2] > 1]
    several_true = [row for row in result["ambiguity"] if row[4] > 1]
    print("\n" + line + "\nSYNTACTIC AMBIGUITY (series 3-28 and 30)\n" + line)
    print("   statements: %d; with more than one syntactic reading: %d; with more than one TRUE reading: %d"
          % (len(result["ambiguity"]), len(several), len(several_true)))
    print("   largest number of readings for one statement: %d" % max(row[2] for row in result["ambiguity"]))
    for series, statement, total, typed, true in several_true:
        print("   %d: %s   %d readings, %d well-typed, %d true (the simplest is shown above)"
              % (series, statement, total, typed, true))

    # ------------------------------------------------------------------ anomalies
    print("\n" + line + "\nANOMALIES: statements that are false or garbled\n" + line)
    for series, statement, tree, outcome, condition in anomalies:
        print("\n* Series %d: %s" % (series, statement))
        body = statement.partition(",")[0]
        allowed = None
        if tree is not None:
            print("    as written:      %s" % plain(tree, outcome["types"]))
            print("    counterexample:  %s   (true in %d of %d cases)"
                  % (show_env(outcome["counterexample"]), outcome["holds"], outcome["evaluated"]))
            names = variables(tree)
            # a variable longer than the others is suspect: a stray letter in front of it
            allowed = set(name for name in names if len(name) == min(len(other) for other in names))
            for label, numbers in (("integers >= 1", [Fraction(x) for x in (1, 2, 3, 4, 5, 7)]),
                                   ("numbers > 0", POSITIVE["num"])):
                restricted = verify(tree, BASELINE, dict(DOMAIN, num=numbers))
                verdict = "true" if restricted["true"] else (
                    "still false, e.g. " + show_env(restricted["counterexample"]))
                print("    restricted to %-14s %s" % (label + ":", verdict))
        if not with_repairs:
            continue
        everywhere, positive_only = repairs(body, BASELINE, condition, allowed)
        if everywhere:
            print("    one-symbol corrections that make it true for all values:")
            for candidate, edit, fixed in everywhere:
                print("       %-28s %-34s %s" % (edit, candidate, plain(fixed, verify(fixed)["types"])))
        else:
            print("    no one-symbol correction makes it true for all values")
        for candidate, edit, fixed in positive_only:
            outcome_fixed = verify(fixed)
            print("    one-symbol correction that makes it true for POSITIVE numbers only:")
            print("       %-28s %-34s %s" % (edit, candidate, plain(fixed, outcome_fixed["types"])))
            print("       %28s still false in general, e.g. %s" % ("", show_env(outcome_fixed["counterexample"])))
    for series in sorted(checked):
        for statement, _, outcome in checked[series]:
            if outcome["note"]:
                print("\n* Series %d: %s\n    %s" % (
                    series, statement if len(statement) < 60 else statement[:57] + "…", outcome["note"]))

    # ------------------------------------------------------------------ open points of the 1969 key
    print("\n" + line + "\nPOINTS THE 1969 KEY LEAVES OPEN, SETTLED BY COUNTING TRUE STATEMENTS\n" + line)

    print("\n(a) H p q: \"p implies q\", \"p is a consequence of q\", or \"p is equivalent to q\"?")
    for table, label in ((IMPLIES, "p ⇒ q"), (CONVERSE, "q ⇒ p"), (IFF, "p ⇔ q")):
        true, total, false = score(checked, dict(BASELINE, H=table), LOGIC_SERIES)
        listed = ", ".join(false[:6]) + (" …" if len(false) > 6 else "")
        print("    %-8s %3d / %d true   false: %s" % (label, true, total, listed))

    print("\n(b) U x y: strict \"x < y\" or \"x ≤ y\"?")
    for role, label in (("lt", "x < y"), ("le", "x ≤ y")):
        true, total, false = score(checked, dict(BASELINE, U=role), LOGIC_SERIES)
        print("    %-8s %3d / %d true   false: %s" % (label, true, total, ", ".join(false[:6])))

    print("\n(c) JNV, UV and TV applied to SETS (series 23, 25, 30):")
    for sets, label in ((("subset", "intersection", "union"), "JNV = ⊆, UV = ∩, TV = ∪"),
                        (("superset", "union", "intersection"),
                         "JNV = ⊇, UV = ∪, TV = ∩   <- the 1969 key, §23"),
                        (("subset", "union", "intersection"), "JNV = ⊆, UV = ∪, TV = ∩"),
                        (("superset", "intersection", "union"), "JNV = ⊇, UV = ∩, TV = ∪")):
        true, total, false = score(checked, dict(BASELINE, sets=sets), [23, 25, 30])
        print("    %-48s %2d / %d   false: %s" % (label, true, total, ", ".join(
            item.split(":")[0] + ":" + item.split(":")[1][:14] for item in false[:6])))

    print("\n(d) Is zero a member of JAV?")
    for flag, label in ((True, "ℕ = {0, 1, 2, …}"), (False, "ℕ = {1, 2, 3, …}")):
        true, total, false = score(checked, dict(BASELINE, zero_is_natural=flag), [24, 25, 26, 30])
        print("    %-18s %2d / %d   false: %s" % (label, true, total, ", ".join(false[:5])))

    print("\n(e) The base of numerals ending in T (statements of series 18-20, 24, 25 that contain one):")
    print("    " + "   ".join("base %d: %d/%d" % ((base,) + base_test(base)) for base in range(8, 17)))
    print("    (bases below 8 are excluded outright: the digit G = 7 occurs in numerals)")

    # ------------------------------------------------------------------ result
    counts = tally(checked)
    print("\n" + line)
    print("RESULT: %d statements (series 3 to 31)" % sum(counts.values()))
    print("   %3d true as printed" % counts["true"])
    for status, label in (("corrected", "true after correcting a one-symbol garble"), ("false", "false as printed"),
                          ("undetermined", "undetermined, because a word is unknown")):
        print("   %3d %s: %s" % (counts[status], label, "; ".join(
            "%d: %s" % (series, statement if len(statement) < 40 else statement[:37] + "…")
            for series in sorted(checked) for statement, _, outcome in checked[series] if outcome["status"] == status)))
    print(line)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m etdecode campaigne", description=__doc__.split("\n")[0])
    parser.add_argument("--no-repairs", action="store_true",
                        help="skip the search for one-symbol corrections (the slowest part)")
    args = parser.parse_args(argv)
    prepare_output()
    report(with_repairs=not args.no_repairs)


if __name__ == "__main__":
    main()
