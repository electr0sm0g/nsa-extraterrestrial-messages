"""Callimahos's 30 transmissions in 32 symbols (NSA Technical Journal, 1966, Fig. 3).

The article sends the reader to "p. 109" for the solution. That page is a
one-page key: the 32 symbols, 15 code words and two sample questions. It
gives no reading of the transmissions. The compilation this work started from
stops at p. 86, so `KEY` and `WORDS` below were recovered from the cipher text
alone; they were compared with the author's page only afterwards
(`AUTHOR_KEY`, `AUTHOR_WORDS`) and agree with it on every symbol and word.

This module supplies what the key page does not: it parses every statement of
the 30 transmissions under the key and checks that each one is arithmetically
true (or false exactly where the message itself says "false").

The evaluator is driven by a table {symbol: role}. `KEY` is the solution;
`callimahos_blind` feeds the same evaluator with every other candidate table.

Run:  python -m etdecode.callimahos

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import argparse
import cmath
import math
import re
import sys
from fractions import Fraction

from . import corpus, prepare_output

# ---------------------------------------------------------------------------
# The key
# ---------------------------------------------------------------------------
KEY = {
    "A": "1", "B": "2", "C": "3", "D": "4", "E": "5", "F": "6", "G": "7", "H": "8", "I": "9",
    "J": "ten", "N": "0",
    "K": "add", "M": "sub", "O": "mul", "P": "div", "Y": "pow", "Z": "root",
    "L": "eq", "S": "ne", "T": "gt", "U": "lt", "V": "approx",
    "Q": "recip", "*": "fact", "R": "point",
    "W": "open", "X": "close", "¢": "open", "#": "close",
    "&": "pi", "$": "e", "@": "word",
}

MEANING = {
    "A": "1", "B": "2", "C": "3", "D": "4", "E": "5", "F": "6", "G": "7", "H": "8", "I": "9",
    "J": "10 as a single symbol (also written AN)",
    "K": "+  (plus; positive sign)", "L": "=", "M": "-  (minus; negative sign)", "N": "0",
    "O": "x  (times)", "P": "/  (divided by)", "Q": "1/...  (reciprocal)", "R": ".  (decimal point)",
    "S": "not equal", "T": ">", "U": "<", "V": "approximately equal",
    "W": "(", "X": ")", "Y": "^  (power)", "Z": "root  (x Z n = n-th root of x)",
    "*": "!  (factorial)", "&": "pi", "$": "e", "¢": "[", "#": "]",
    "@": "word indicator: @ + digits = dictionary word, @ + letter = variable",
}

# Dictionary words are numbered with the message's own digits (NNA = 001, NAN = 010 ...).
WORDS = {
    "NNA": "?", "NNB": "TRUE", "NNC": "FALSE", "NND": "prime number",
    "NNE": "circumference of the circle", "NNF": "area of the circle", "NNG": "radius",
    "NNH": "volume of the sphere", "NNI": "etc.",
    "NAN": "perimeter of the rectangle", "NAA": "area of the rectangle",
    "NAB": "perimeter", "NAC": "circle", "NAD": "area", "NAE": "rectangle",
}
WORD_NOTE = {
    "NNA": "the unknown: \"what is the answer?\"",
    "NNI": "\"and so on\": the rest of a series or of a list",
    "NAB": "length of the outline, of any figure", "NAD": "surface, of any figure",
}

# ---------------------------------------------------------------------------
# The author's solution, transcribed from journal p. 109 ("Solution to Mr.
# Callimahos' Space Communication"). It was not used to find KEY or WORDS.
# ---------------------------------------------------------------------------
AUTHOR_KEY = {
    "A": "1", "B": "2", "C": "3", "D": "4", "E": "5", "F": "6", "G": "7", "H": "8", "I": "9", "J": "10",
    "K": "+", "L": "=", "M": "−", "N": "ø", "O": "×", "P": "÷", "Q": "reciprocal", "R": "decimal point",
    "S": "≠", "T": ">", "U": "<", "V": "≈", "W": "(", "X": ")", "Y": "power", "Z": "root",
    "*": "factorial", "&": "π", "$": "e", "¢": "[", "#": "]", "@": "code",
}
AUTHOR_WORDS = {
    1: "question", 2: "true", 3: "false", 4: "prime", 5: "circum. of circle", 6: "area of circle",
    7: "radius", 8: "volume or sphere", 9: ". . . (ellipsis)", 10: "perimeter of rect.",
    11: "area of rectangle", 12: "perimeter", 13: "circle", 14: "area", 15: "rectangle",
}
# The author's answers to his own footnote 5, as printed on p. 109 (spacing normalised)
AUTHOR_FERMAT = ("¢ @A # Y ¢ @D # K ¢ @B # Y ¢ @D # L ¢ @C # Y ¢ @D #. ¢ @D # L B; ¢ @NNB #. "
                 "¢ @D # L C, D, E, ¢ @NNI #; ¢ @NNB NNA #.")
AUTHOR_GOLDBACH = ("B ¢ @A #. B ¢ @A # L ¢ @B #; ¢ @B # T B. ¢ @B # L ¢ @C # K ¢ @D #; "
                   "¢ @C # L ¢ @NND #, ¢ @D # L ¢ @NND #. ¢ @NNB NNA #.")
# How p. 109 prints each role of this module's KEY
ROLE_AS_PRINTED = {
    "ten": "10", "0": "ø", "add": "+", "eq": "=", "sub": "−", "mul": "×", "div": "÷", "recip": "reciprocal",
    "point": "decimal point", "ne": "≠", "gt": ">", "lt": "<", "approx": "≈", "pow": "power", "root": "root",
    "fact": "factorial", "pi": "π", "e": "e", "word": "code",
}

# ---------------------------------------------------------------------------
# Roles understood by the evaluator (the solution uses only some of them; the
# others exist so that wrong keys can be expressed and refuted)
# ---------------------------------------------------------------------------
DIGITS = {str(d): d for d in range(10)}
ADDITIVE = ("add", "sub", "rsub", "max", "min")
MULTIPLICATIVE = ("mul", "div", "rdiv", "mod")
POWER = ("pow", "rpow", "root", "rroot")
RELATIONS = ("eq", "ne", "lt", "gt", "le", "ge", "approx")
PREFIX = ("recip", "neg", "sqrt", "abs")
POSTFIX = ("fact", "square")
CONSTANTS = {"pi": math.pi, "e": math.e, "phi": (1 + 5 ** 0.5) / 2, "sqrt2": 2 ** 0.5, "i": 1j}

APPROX_TOLERANCE = 0.05        # "approximately equal": within 5 %
SECOND_BRACKETS = {"¢": "[", "#": "]"}
SYMBOL = {"add": "+", "sub": "-", "mul": "x", "div": "/", "pow": "^", "root": "root", "eq": "=",
          "ne": "≠", "gt": ">", "lt": "<", "approx": "≈", "recip": "1/", "fact": "!", "open": "(",
          "close": ")", "pi": "π", "e": "e", "pm": "±", "comma": ",", "point": "."}


class EvalError(Exception):
    """The statement cannot be parsed or evaluated under the given key."""


# ---------------------------------------------------------------------------
# Tokens
# ---------------------------------------------------------------------------
def _positional(digits, base):
    value = 0
    for d in digits:
        if d >= base:
            raise EvalError("digit %d does not exist in base %d" % (d, base))
        value = value * base + d
    return value


def tokenize(text, key=KEY, base=10):
    """Turn a statement into tokens ("num", value) / ("op", role, symbols) / ("word", name) / ("comma",).

    A group of adjacent symbols is a numeral when all of them are digits (with
    at most one decimal point), a word when it starts with the word indicator,
    and "plus-or-minus" when it is the two sign symbols together.
    """
    raw = []
    for group in text.replace(",", " , ").split():
        if group == ",":
            raw.append(("comma",))
            continue
        roles = [key.get(symbol) for symbol in group]
        if None in roles:
            raise EvalError("symbol without a role in %r" % group)
        if roles[0] == "word":
            raw.append(("word", group[1:]))
        elif roles == ["ten"]:
            raw.append(("num", Fraction(10), None))
        elif roles == ["point"]:
            raw.append(("op", "point", group))
        elif all(r in DIGITS or r == "point" for r in roles) and roles.count("point") <= 1:
            cut = roles.index("point") if "point" in roles else len(roles)
            whole = [DIGITS[r] for r in roles[:cut]]
            frac = [DIGITS[r] for r in roles[cut + 1:]]
            value = Fraction(_positional(whole, base))
            if frac:
                value += Fraction(_positional(frac, base), base ** len(frac))
            # the digit list is kept only for integers: they may still receive a fraction
            raw.append(("num", value, whole if cut == len(roles) else None))
        elif len(roles) == 1:
            raw.append(("op", roles[0], group))
        elif sorted(roles) == ["add", "sub"]:
            raw.append(("op", "pm", group))
        else:
            raise EvalError("group %r is neither a numeral nor an operator" % group)

    # a free-standing decimal point joins the integers around it:  A R E -> 1.5,  R E -> .5
    tokens = []
    i = 0
    while i < len(raw):
        tok = raw[i]
        if tok[:2] == ("op", "point"):
            if i + 1 >= len(raw) or raw[i + 1][0] != "num" or raw[i + 1][2] is None:
                raise EvalError("decimal point without digits after it")
            digits = raw[i + 1][2]
            value = Fraction(_positional(digits, base), base ** len(digits))
            if tokens and tokens[-1][0] == "num" and tokens[-1][2] is not None:
                value += tokens.pop()[1]
            tokens.append(("num", value, None))
            i += 2
            continue
        tokens.append(tok)
        i += 1
    return [tok[:2] if tok[0] == "num" else tok for tok in tokens]


# ---------------------------------------------------------------------------
# Values. A value is a number or a list of numbers ("plus or minus", even roots).
# ---------------------------------------------------------------------------
def _as_list(x):
    return x if isinstance(x, list) else [x]


def _pack(values):
    return values if len(values) > 1 else values[0]


def _lift2(function, a, b):
    return _pack([function(x, y) for x in _as_list(a) for y in _as_list(b)])


def _lift1(function, a):
    return _pack([function(x) for x in _as_list(a)])


def _real(x):
    z = complex(x)
    if abs(z.imag) > 1e-9:
        raise EvalError("an order relation needs real numbers")
    return z.real


def _power(x, y):
    if isinstance(x, Fraction) and isinstance(y, Fraction) and y.denominator == 1:
        if abs(y) > 64 or (x == 0 and y < 0):
            raise EvalError("exponent out of range")
        return x ** int(y)
    if x == 0:
        return 0
    result = cmath.exp(complex(y) * cmath.log(complex(x)))
    if abs(result) > 1e30:
        raise EvalError("overflow")
    return result


def _roots(x, n):
    """The n-th roots worth naming: both signs for even n, the real root for odd n."""
    if not (isinstance(n, Fraction) and n.denominator == 1 and 1 <= n <= 64):
        raise EvalError("root index must be a small positive integer")
    n = int(n)
    xr = _real(x)

    def tidy(r):
        return Fraction(int(round(r))) if abs(r - round(r)) < 1e-9 else r

    if xr >= 0:
        r = tidy(xr ** (1.0 / n))
        return [r, -r] if n % 2 == 0 else r
    r = tidy((-xr) ** (1.0 / n))
    if n % 2 == 1:
        return -r
    return [complex(0, r), complex(0, -r)]


def _root(x, n):
    return _pack([r for v in _as_list(x) for r in _as_list(_roots(v, _as_list(n)[0]))])


def _factorial(x):
    if not (isinstance(x, Fraction) and x.denominator == 1 and 0 <= x <= 170):
        raise EvalError("factorial needs a small natural number")
    return Fraction(math.factorial(int(x)))


def _divide(x, y):
    if y == 0:
        raise EvalError("division by zero")
    return x / y


def _modulo(x, y):
    if y == 0 or isinstance(x, complex) or isinstance(y, complex):
        raise EvalError("modulo undefined")
    return x % y


BINARY = {
    "add": lambda x, y: x + y, "sub": lambda x, y: x - y, "rsub": lambda x, y: y - x,
    "max": lambda x, y: max(_real(x), _real(y)), "min": lambda x, y: min(_real(x), _real(y)),
    "mul": lambda x, y: x * y, "div": _divide, "rdiv": lambda x, y: _divide(y, x), "mod": _modulo,
    "pow": _power, "rpow": lambda x, y: _power(y, x),
}
UNARY = {
    "recip": lambda x: _divide(1, x), "neg": lambda x: -x, "abs": lambda x: abs(x),
    "sqrt": lambda x: _roots(x, Fraction(2)), "fact": _factorial, "square": lambda x: x * x,
}


def _close(x, y):
    return abs(complex(x) - complex(y)) < 1e-9


def _equal(a, b):
    """A single number may be one of several values ("the square root of 25 is -5");
    two lists of values ("the square root of 25 is plus or minus 5") must be the same list."""
    xs, ys = _as_list(a), _as_list(b)
    if len(xs) > 1 and len(ys) > 1:
        return (all(any(_close(x, y) for y in ys) for x in xs)
                and all(any(_close(x, y) for x in xs) for y in ys))
    return any(_close(x, y) for x in xs for y in ys)


def _first_real(a):
    return _real(_as_list(a)[0])


def _approx(a, b):
    x, y = _first_real(a), _first_real(b)
    return abs(x - y) <= APPROX_TOLERANCE * abs(y)


RELATION = {
    "eq": _equal, "ne": lambda a, b: not _equal(a, b), "approx": _approx,
    "lt": lambda a, b: _first_real(a) < _first_real(b), "gt": lambda a, b: _first_real(a) > _first_real(b),
    "le": lambda a, b: _first_real(a) <= _first_real(b), "ge": lambda a, b: _first_real(a) >= _first_real(b),
}


# ---------------------------------------------------------------------------
# Parser: ordinary infix grammar, usual precedence, juxtaposition = product
# ---------------------------------------------------------------------------
class Parser(object):
    def __init__(self, tokens, env=None):
        self.tokens, self.pos, self.env = tokens, 0, env or {}
        self.open_ended = False        # the expression ends with a dangling + or -: "and so on"

    def peek(self, *roles):
        return (self.pos < len(self.tokens) and self.tokens[self.pos][0] == "op"
                and self.tokens[self.pos][1] in roles)

    def take(self):
        self.pos += 1
        return self.tokens[self.pos - 1][1]

    def sum(self):
        value = self.product()
        while self.peek(*ADDITIVE):
            after = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else None
            if after is None or (after[0] == "op" and after[1] in RELATIONS):
                self.pos += 1                       # dangling operator: the series goes on
                self.open_ended = True
                break
            value = _lift2(BINARY[self.take()], value, self.product())
        return value

    def starts_factor(self):
        if self.pos >= len(self.tokens):
            return False
        tok = self.tokens[self.pos]
        return tok[0] == "num" or (tok[0] == "op" and (tok[1] in ("open",) + PREFIX or tok[1] in CONSTANTS))

    def product(self):
        value = self.power()
        while True:
            if self.peek(*MULTIPLICATIVE):
                value = _lift2(BINARY[self.take()], value, self.power())
            elif self.starts_factor():
                value = _lift2(BINARY["mul"], value, self.power())
            else:
                return value

    def power(self):
        value = self.prefix()
        while self.peek(*POWER):
            role = self.take()
            other = self.prefix()
            if role == "root":
                value = _root(value, other)
            elif role == "rroot":
                value = _root(other, value)
            else:
                value = _lift2(BINARY[role], value, other)
        return value

    def prefix(self):
        if self.peek(*PREFIX):
            return _lift1(UNARY[self.take()], self.prefix())
        if self.peek("add"):                        # unary plus
            self.pos += 1
            return self.prefix()
        if self.peek("sub"):                        # unary minus
            self.pos += 1
            return _lift1(UNARY["neg"], self.prefix())
        if self.peek("pm"):
            self.pos += 1
            values = _as_list(self.prefix())
            return values + [-v for v in values]
        return self.postfix()

    def postfix(self):
        value = self.atom()
        while self.peek(*POSTFIX):
            value = _lift1(UNARY[self.take()], value)
        return value

    def atom(self):
        if self.pos >= len(self.tokens):
            raise EvalError("unexpected end of statement")
        tok = self.tokens[self.pos]
        if tok[0] == "num":
            self.pos += 1
            return tok[1]
        if tok[0] == "op" and tok[1] in CONSTANTS:
            self.pos += 1
            return CONSTANTS[tok[1]]
        if tok[:2] == ("op", "open"):
            self.pos += 1
            if self.pos < len(self.tokens) and self.tokens[self.pos][0] == "word":
                name = self.tokens[self.pos][1]
                self.pos += 1
                if name not in self.env:
                    raise EvalError("word %s has no value here" % name)
                value = self.env[name]
            else:
                value = self.sum()
            if not self.peek("close"):
                raise EvalError("bracket not closed")
            self.pos += 1
            return value
        raise EvalError("unexpected token %r" % (tok,))


def evaluate(statement, key=KEY, env=None, base=10):
    """Evaluate ``expr REL expr [REL expr ...]``.

    Returns (truth, values, open_ended). `open_ended` is True when an
    expression ends with a dangling operator, the message's way of writing
    an infinite series. Commas (pauses) inside a statement are ignored.
    """
    try:
        tokens = [t for t in tokenize(statement, key, base) if t[0] != "comma"]
        parser = Parser(tokens, env)
        values, relations = [parser.sum()], []
        while parser.pos < len(tokens):
            if not parser.peek(*RELATIONS):
                raise EvalError("relation expected at token %d" % parser.pos)
            relations.append(parser.take())
            values.append(parser.sum())
        if not relations:
            raise EvalError("no relation: not a statement")
        truth = all(RELATION[r](a, b) for r, a, b in zip(relations, values, values[1:]))
    except (ZeroDivisionError, OverflowError, ValueError, TypeError) as error:
        raise EvalError(str(error))
    return truth, values, parser.open_ended


def statements(text):
    """Split a transmission at its long pauses (';' and '.')."""
    return [part.strip() for part in re.split(r"[;.]", text) if part.strip()]


# ---------------------------------------------------------------------------
# Plain rendering
# ---------------------------------------------------------------------------
def show_number(value):
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return str(value.numerator)
        return ("%.6f" % float(value)).rstrip("0")
    return ("%.6g" % value) if not isinstance(value, complex) else str(value)


def translate(statement, key=KEY):
    """Readable rendering of a statement under the key."""
    statement = re.sub(r"(@\w+) (?!@)(\w+)", r"\1 @\2", statement)      # "@NNB NNA" is two code words
    out = []
    for tok in tokenize(statement, key):
        if tok[0] == "num":
            out.append(show_number(tok[1]))
        elif tok[0] == "word":
            out.append(WORDS.get(tok[1], tok[1].lower()))
        elif tok[0] == "comma":
            out.append(",")
        else:
            out.append(SECOND_BRACKETS.get(tok[2]) or SYMBOL.get(tok[1], tok[1]))
    text = " ".join(out)
    for old, new in (("( ", "("), (" )", ")"), ("[ ", "["), (" ]", "]"),
                     ("1/ ", "1/"), (" !", "!"), (" ,", ","), ("± ", "±")):
        text = text.replace(old, new)
    return re.sub(r"(^|[=(\[<>≈≠x/^,] ?)- ", r"\1-", text)


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def brackets_match(statement):
    """Is every "(" closed by ")" and every "[" by "]"? The evaluator itself knows only "open" and "close"."""
    waiting = []
    for symbol in statement:
        if symbol in "W¢":
            waiting.append({"W": "X", "¢": "#"}[symbol])
        elif symbol in "X#" and (not waiting or waiting.pop() != symbol):
            return False
    return not waiting


def rounds_to(statement, constant):
    """Is the decimal that ends `statement` the constant, correct to the last digit printed?"""
    decimal = statement.split()[-1]
    places = len(decimal.partition("R")[2])
    return places > 0 and abs(float(tokenize(decimal)[0][1]) - constant) <= 0.5 * 10.0 ** -places


# ---------------------------------------------------------------------------
# Verification, transmission by transmission
# ---------------------------------------------------------------------------
class Report(object):
    """Collects checks; prints them when `echo` is set."""

    def __init__(self, echo=True):
        self.echo, self.checks = echo, []

    def say(self, text=""):
        if self.echo:
            print(text)

    def record(self, transmission, what, passed):
        self.checks.append((transmission, what, bool(passed)))
        return passed

    def statement(self, transmission, statement, env=None, expect=True, note="", also=True):
        """Record one statement. `env` may be a list: the statement must then hold with each set of
        values. `also` is a further condition that the check has to meet."""
        outcomes = [evaluate(statement, KEY, values) for values in (env if isinstance(env, list) else [env])]
        truth, values, open_ended = outcomes[0]
        passed = self.record(transmission, statement,
                             also and brackets_match(statement)
                             and all(outcome[0] == expect for outcome in outcomes))
        self.say("   %-44s %-42s %s%s" % (statement, translate(statement), "ok" if passed else "FAILED",
                                          ("   " + note) if note else ""))
        return truth, values, open_ended

    @property
    def failures(self):
        return [(n, what) for n, what, passed in self.checks if not passed]


def verify(echo=True):
    """Check all 30 transmissions under KEY; returns the Report."""
    text = corpus.callimahos()
    report = Report(echo)
    say = report.say

    say("(1) the 32 symbols, sent twice")
    symbols = text[1].replace(".", " ").split()
    ok = report.record(1, "enumeration", symbols[:32] == symbols[32:] and len(set(symbols[:32])) == 32)
    say("   32 distinct symbols, the sequence repeated identically: %s" % ("ok" if ok else "FAILED"))

    say("\n(2) the integers defined by counting: n strokes, then the symbol")
    for item in statements(text[2]):
        strokes, symbol = [part.strip() for part in item.split(",")]
        count, value = len(strokes.split()), tokenize(symbol)[0][1]
        ok = report.record(2, item, count == value and set(strokes.split()) == {"A"})
        say("   %-24s %2d strokes -> %s = %d   %s" % (item, count, symbol, value, "ok" if ok else "FAILED"))

    titles = {3: "addition and equality", 4: "subtraction, negative numbers", 5: "zero",
              6: "decimal positional notation", 7: "multiplication", 8: "division",
              9: "reciprocal", 10: "decimal fractions", 11: "inequality", 12: "greater than, less than",
              13: "approximately equal", 14: "parentheses, distributivity", 15: "powers",
              16: "roots, both signs", 17: "factorial"}
    for n in range(3, 18):
        say("\n(%d) %s" % (n, titles[n]))
        for item in statements(text[n]):
            if n == 11 and "," in item:             # "G S C, C S G": two statements, short pause
                for part in item.split(","):
                    report.statement(n, part.strip())
            else:
                report.statement(n, item)

    say("\n(18) Leibniz's series and the value of pi")
    series, value = statements(text[18])
    _, values, open_ended = evaluate(series)
    announced, partial = _as_list(values[0])[0], _as_list(values[1])[0]
    first_five = partial == sum(Fraction((-1) ** k, 2 * k + 1) for k in range(5))
    limit = sum((-1) ** k / (2 * k + 1.0) for k in range(2000000))
    say("   %-44s %s ..." % (series, translate(series)))
    say("      the statement ends with an operator: the series CONTINUES (the five terms sent sum to %.5f)"
        % float(partial))
    say("      the terms sent are the first five of 1 - 1/3 + 1/5 - 1/7 + ...: %s" % ("yes" if first_five else "NO"))
    ok = report.record(18, series, open_ended and first_five and abs(limit - announced) < 1e-6)
    say("      1 - 1/3 + 1/5 - 1/7 + ... over 2,000,000 terms = %.7f; pi/4 = %.7f   %s"
        % (limit, math.pi / 4, "ok" if ok else "FAILED"))
    report.statement(18, value, note="(π to the last digit printed)", also=rounds_to(value, math.pi))

    say("\n(19) the series for e")
    series, value = statements(text[19])
    _, values, open_ended = evaluate(series)
    announced, partial = _as_list(values[0])[0], _as_list(values[1])[0]
    first_five = partial == sum(Fraction(1, math.factorial(k)) for k in range(5))
    limit = sum(1.0 / math.factorial(k) for k in range(30))
    say("   %s" % series)
    say("      %s ..." % translate(series))
    say("      the terms sent are the first five of 1 + 1/1! + 1/2! + ...: %s" % ("yes" if first_five else "NO"))
    ok = report.record(19, series, open_ended and first_five and brackets_match(series)
                       and abs(limit - announced) < 1e-9)
    say("      1 + 1/1! + 1/2! + 1/3! + 1/4! + ... = %.7f; e = %.7f   %s" % (limit, math.e, "ok" if ok else "FAILED"))
    report.statement(19, value, note="(e to the last digit printed)", also=rounds_to(value, math.e))

    say("\n(20) a second pair of brackets, ¢ ... #")
    for item in statements(text[20]):
        report.statement(20, item)

    say("\n(21) Euler's identity")
    item = statements(text[21])[0]
    _, values, _ = report.statement(21, item)
    say("      e^[pi x (-1 root 2)] + 1 evaluates to %s: zero to machine precision" % (_as_list(values[0])[0],))

    say("\n(22) word 001, the unknown: each question \"X = [001]\" is followed by its answer")
    items = statements(text[22])
    for question, answer in zip(items[0::2], items[1::2]):
        _, values, _ = evaluate(answer)
        say("   %-44s %s" % (question, translate(question)))
        report.statement(22, answer, note="-> here [001] stands for %s" % show_number(_as_list(values[1])[0]),
                         also=question == answer.rpartition(" L ")[0] + " L ¢ @NNA #")     # the same left side

    say("\n(23) words 002 and 003: each statement is followed by a verdict")
    items = statements(text[23])
    verdicts = {}
    for item, verdict in zip(items[0::2], items[1::2]):
        label = re.match(r"^¢ @(\w+) #$", verdict)
        word = label.group(1) if label else verdict
        truth, _, _ = evaluate(item)
        verdicts.setdefault(word, set()).add(truth)
        say("   %-26s %-28s computed: %-5s   message says: [%s]" % (item, translate(item), truth, WORDS.get(word, word)))
    ok = report.record(23, "verdicts", verdicts == {"NNB": {True}, "NNC": {False}})
    say("   002 always follows a true statement and 003 a false one: %s" % ("ok" if ok else "FAILED"))

    say("\n(24) word 004")
    bare = re.sub(r"¢ @\w+ #", " ", text[24])
    numbers = [int(tok[1]) for tok in tokenize(bare.replace(".", " ").replace("L", " ").replace(",", " "))]
    first_primes = [n for n in range(2, 100) if is_prime(n)][:len(numbers) - 1]
    labelled = all(re.match(r"^[^@]+ ¢ @NND #$", item) for item in statements(text[24]))
    ok = report.record(24, "primes", labelled and numbers[:-1] == first_primes and is_prime(numbers[-1]))
    say("   numbers called [004]: %s" % numbers)
    say("   the first %d primes in order, then one more prime, %d: %s"
        % (len(first_primes), numbers[-1], "ok" if ok else "FAILED"))

    # Two radii that make no two of the formulas coincide (with r = 3, for example, 4/3 πr³ = 4πr²)
    radii = (Fraction(7, 3), Fraction(11, 5))

    def circle(variable, r):
        return {variable: r, "NNG": r, "NNE": 2 * math.pi * r, "NNF": math.pi * r ** 2,
                "NNH": 4.0 / 3 * math.pi * r ** 3}

    say("\n(25)-(26) words 005 to 008: the formulas hold numerically (checked with radius 7/3 and 11/5)")
    env = [circle("A", r) for r in radii]
    for item in statements(text[25]) + statements(text[26]):
        report.statement(25, item, env)

    say("\n(27) word 009")
    partial, whole = statements(text[27])
    five_terms = _as_list(evaluate(partial)[1][0])[0]
    _, values, _ = report.statement(27, partial, note="(the five terms sum to %s)" % five_terms)
    rest = 1 - _as_list(values[0])[0]
    report.statement(27, whole, {"NNI": rest}, note="-> [009] must equal %s" % rest)
    tail = sum(Fraction(1, 2 ** k) for k in range(6, 200))
    ok = report.record(27, "tail", abs(float(tail) - float(rest)) < 1e-12)
    say("      and 1/64 + 1/128 + ... = %s exactly: [009] is \"the rest of the series\"   %s"
        % (rest, "ok" if ok else "FAILED"))

    say("\n(28) @A, @B, @C: variables")
    items = statements(text[28])
    for equation, solution in zip(items[0:6:2], items[1:6:2]):
        name, value = re.search(r"@(\w+)", equation).group(1), tokenize(solution)[-1][1]
        report.statement(28, equation, {name: value}, note="with the announced value [a] = %s" % show_number(value),
                         also=solution.startswith("¢ @%s # L " % name))        # the same variable
    for item in items[6:]:
        say("   %s\n      %s" % (item, translate(item)))
    lists = [re.match(r"^¢ @(\w) # L (.*)$", item).groups() for item in items[6:]]
    entries = [entry.strip() for entry in lists[0][1].split(",")]
    sample = [_as_list(evaluate("%s L %s" % (entry, entry))[1][0])[0] for entry in entries[:5]]
    ok = report.record(28, "lists", [name for name, _ in lists] == ["A", "B", "C"]
                       and len(set(body for _, body in lists)) == 1
                       and sample == [1, Fraction(77, 100), Fraction(-77, 100), Fraction(10, 3), math.pi]
                       and entries[5:] == ["K", "M", "¢ @NNI #"])
    say("      -> a variable may be 1, .77, -.77, 10/3, pi, positive, negative, and so on")
    say("      the three lists are the same, and name exactly these values, both signs and \"etc.\": %s"
        % ("ok" if ok else "FAILED"))

    say("\n(29) the same formulas with another variable, then the rectangle (checked with two sets of values)")
    env = [dict(circle("B", r), C=c, D=d, NAN=2 * (c + d), NAA=c * d)
           for r, c, d in zip(radii, (Fraction(3), Fraction(13, 7)), (Fraction(5), Fraction(8, 3)))]
    for item in statements(text[29]):
        report.statement(29, item, env)

    say("\n(30) definitions in words: genus, species")
    read = set()
    for item in statements(text[30]):
        say("   %-44s %s" % (item, translate(item)))
        names = re.match(r"^¢ @(\w+) # L ¢ @(\w+) #, ¢ @(\w+) #$", item)
        read.add((names.group(1), names.groups()[1:]) if names else item)
    grid = {("NNE", ("NAB", "NAC")), ("NNF", ("NAD", "NAC")), ("NAN", ("NAB", "NAE")), ("NAA", ("NAD", "NAE"))}
    ok = report.record(30, "grid", read == grid)
    say("      the 2 x 2 grid {perimeter, area} x {circle, rectangle} agrees with (25) and (29): %s"
        % ("ok" if ok else "FAILED"))
    return report


def swap_test():
    """Exchange the roles of two symbols and count the statements of (3)-(17) that stay true."""
    text = corpus.callimahos()
    base = [item for n in range(3, 18) for item in statements(text[n]) if "," not in item]

    def score(key):
        total = 0
        for item in base:
            try:
                total += bool(evaluate(item, key)[0])
            except EvalError:
                pass
        return total

    rows = [("the key", score(KEY))]
    for a, b in (("K", "M"), ("K", "O"), ("O", "P"), ("T", "U"), ("L", "S"), ("Y", "Z"), ("L", "V")):
        swapped = dict(KEY)
        swapped[a], swapped[b] = KEY[b], KEY[a]
        rows.append(("%s <-> %s  (%s and %s exchanged)" % (a, b, SYMBOL[KEY[a]], SYMBOL[KEY[b]]), score(swapped)))
    return rows, len(base)


# ---------------------------------------------------------------------------
# The exercise of footnote 5: Fermat and Goldbach "for transmission to them"
# ---------------------------------------------------------------------------
def _domain(variable, first):
    """[v] = first, first+1, first+2, etc.   (the idiom of transmission 28)"""
    return "¢ @%s # L %s, ¢ @NNI #" % (variable, ", ".join("ABCDEFGHI"[first - 1 + k] for k in range(3)))


FERMAT_DOMAINS = [_domain("A", 1), _domain("B", 1), _domain("C", 1), _domain("D", 3)]
FERMAT = "¢ @A # Y ¢ @D # K ¢ @B # Y ¢ @D # S ¢ @C # Y ¢ @D #"
GOLDBACH_DOMAINS = [_domain("A", 2)]
GOLDBACH = ["B O ¢ @A # L ¢ @B # K ¢ @C #", "¢ @B # L ¢ @NND #", "¢ @C # L ¢ @NND #"]
QUESTION = "¢ @NNA #"


def fermat_goldbach(echo=True):
    """Print the two questions in the message's own notation and sanity-check them numerically."""
    say = print if echo else (lambda *a: None)
    say("Fermat's Last Theorem, as a question:")
    say("   " + ". ".join(FERMAT_DOMAINS) + ".")
    say("   " + FERMAT + "; " + QUESTION + ".")
    for item in FERMAT_DOMAINS:
        say("      " + translate(item))
    say("      " + translate(FERMAT) + " ; [?]")
    trials = failures = 0
    for d in range(3, 7):
        for a in range(1, 25):
            for b in range(a, 25):
                for c in range(1, 40):
                    trials += 1
                    failures += not evaluate(FERMAT, KEY, {"A": Fraction(a), "B": Fraction(b),
                                                           "C": Fraction(c), "D": Fraction(d)})[0]
    pythagoras = evaluate(FERMAT, KEY, {"A": Fraction(3), "B": Fraction(4), "C": Fraction(5), "D": Fraction(2)})[0]
    say("   finite sanity check, not a proof: the coded statement, evaluated by this program, is true in")
    say("   %d of %d cases (a <= b <= 24, c <= 39, d = 3..6) and false for d = 2 at (3, 4, 5): %s"
        % (trials - failures, trials, "ok" if failures == 0 and not pythagoras else "FAILED"))

    say("\nGoldbach's conjecture, as a question:")
    say("   " + ". ".join(GOLDBACH_DOMAINS) + ".")
    say("   " + "; ".join(GOLDBACH) + "; " + QUESTION + ".")
    for item in GOLDBACH_DOMAINS:
        say("      " + translate(item))
    say("      " + " ; ".join(translate(item) for item in GOLDBACH) + " ; [?]")
    exceptions = []
    for n in range(2, 2001):
        found = False
        for q in range(2, n + 1):
            if is_prime(q) and is_prime(2 * n - q):
                found = evaluate(GOLDBACH[0], KEY, {"A": Fraction(n), "B": Fraction(q), "C": Fraction(2 * n - q)})[0]
                break
        if not found:
            exceptions.append(n)
    say("   finite sanity check: for a = 2..2000 the coded equation has a solution in primes b, c;")
    say("   exceptions: %s" % (exceptions or "none"))
    return failures == 0 and not pythagoras and not exceptions


def compare_with_author():
    """Set this module's key beside the author's (p. 109).

    Returns (symbol rows, word rows). A symbol row is (symbol, ours, author's, agree);
    a word row is (number, ours, author's), for the reader to compare.
    """
    symbols = []
    for symbol in "ABCDEFGHIJKLMNOPQRSTUVWXYZ*&$¢#@":
        role = KEY[symbol]
        if role in ("open", "close"):
            ours = SECOND_BRACKETS.get(symbol, "(" if role == "open" else ")")
        else:
            ours = ROLE_AS_PRINTED.get(role, role)
        symbols.append((symbol, ours, AUTHOR_KEY[symbol], ours == AUTHOR_KEY[symbol]))
    words = [(int(tokenize(name)[0][1]), WORDS[name], AUTHOR_WORDS[int(tokenize(name)[0][1])])
             for name in sorted(WORDS, key=lambda w: tokenize(w)[0][1])]
    return symbols, words


def author_formulations(echo=True):
    """Read the author's two questions (p. 109) with the key and check their arithmetic."""
    say = print if echo else (lambda *a: None)
    ok = True
    for title, text in (("Fermat's Last Theorem", AUTHOR_FERMAT), ("Goldbach's conjecture", AUTHOR_GOLDBACH)):
        say("%s, as printed on p. 109:" % title)
        say("   " + text)
        say("      " + " ; ".join(translate(item) for item in statements(text)))
    equation, exponent = statements(AUTHOR_FERMAT)[:2]
    pythagoras = {"A": Fraction(3), "B": Fraction(4), "C": Fraction(5), "D": Fraction(2)}
    solvable = evaluate(equation, KEY, pythagoras)[0] and evaluate(exponent, KEY, pythagoras)[0]
    solutions = sum(evaluate(equation, KEY, {"A": Fraction(a), "B": Fraction(b), "C": Fraction(c),
                                              "D": Fraction(d)})[0]
                    for d in range(3, 7) for a in range(1, 25) for b in range(a, 25) for c in range(1, 40))
    ok = ok and solvable and solutions == 0
    say("   check: with [d] = 2 the equation holds at (3, 4, 5), as the verdict [TRUE] says: %s;"
        % ("yes" if solvable else "NO"))
    say("          for [d] = 3..6 it has %d solutions with a <= b <= 24, c <= 39 (the open question)" % solutions)
    double, bound, split = statements(AUTHOR_GOLDBACH)[1:4]
    exceptions = []
    for n in range(2, 2001):
        q = next((q for q in range(2, n + 1) if is_prime(q) and is_prime(2 * n - q)), None)
        env = {"A": Fraction(n), "B": Fraction(2 * n), "C": Fraction(q or 0), "D": Fraction(2 * n - (q or 0))}
        if q is None or not all(evaluate(item, KEY, env)[0] for item in (double, bound, split)):
            exceptions.append(n)
    ok = ok and not exceptions
    say("   check: for [a] = 2..2000 the three equations hold with primes [c], [d]; exceptions: %s"
        % (exceptions or "none"))
    return ok


def main(argv=None):
    """Print the report; the exit status is 1 when a check fails."""
    argparse.ArgumentParser(prog="python -m etdecode callimahos",
                            description=__doc__.split("\n")[0]).parse_args(argv)
    prepare_output()
    line = "=" * 100
    print(line + "\nKEY TO THE 32 SYMBOLS\n" + line)
    for symbol in "ABCDEFGHIJKLMNOPQRSTUVWXYZ*&$¢#@":
        print("   %s   %s" % (symbol, MEANING[symbol]))
    print("\nDICTIONARY (words are numbered with the message's own digits: NNA = 001)")
    for name in sorted(WORDS, key=lambda w: tokenize(w)[0][1]):
        note = "   (%s)" % WORD_NOTE[name] if name in WORD_NOTE else ""
        print("   @%s   word %03d   %s%s" % (name, tokenize(name)[0][1], WORDS[name], note))

    print("\n" + line + "\nVERIFICATION OF THE 30 TRANSMISSIONS   (cipher | plain | check)\n" + line + "\n")
    report = verify()
    passed = sum(1 for _, _, ok in report.checks if ok)
    print("\n" + line)
    print("RESULT: %d of %d checks passed; failures: %s" % (passed, len(report.checks), report.failures or "none"))
    print(line)

    print("\nSWAP TEST: exchange the meaning of two symbols and recount (transmissions 3 to 17)")
    rows, total = swap_test()
    for label, score in rows:
        print("   %-44s %3d / %d statements true" % (label, score, total))

    print("\n" + line + "\nCOMPARISON WITH THE AUTHOR'S SOLUTION (journal p. 109)\n" + line)
    print("The key above was recovered from the cipher text before p. 109 was consulted.")
    symbols, words = compare_with_author()
    agreement = all(row[3] for row in symbols)
    print("   symbol   this key          p. 109")
    for symbol, ours, theirs, agree in symbols:
        print("   %-8s %-17s %-17s %s" % (symbol, ours, theirs, "same" if agree else "DIFFERENT"))
    print("   symbols in agreement: %d of %d" % (sum(1 for row in symbols if row[3]), len(symbols)))
    print("\n   word     this key                      p. 109")
    for number, ours, theirs in words:
        print("   %03d      %-29s %s" % (number, ours, theirs))
    print("   (p. 109 prints \"volume or sphere\" for 008, and adds: code values 1, 2, 3 ... 99 are")
    print("   unknowns or variables, which is how @A, @B, @C behave in transmission 28)")

    print("\n" + line + "\nFOOTNOTE 5 OF THE ARTICLE: two questions \"for transmission to them\"\n" + line)
    print("A. The author's formulations\n")
    author = author_formulations()
    print("\nB. Ours, written before p. 109 was consulted. They use only idioms taught by the message:")
    print("a variable's range as a list ending in \"etc.\" (transmission 28), \"X = [004]\" for")
    print("\"X is prime\" (24), and a final [001] asking for the answer (22-23).\n")
    ours = fermat_goldbach()
    return 0 if not report.failures and agreement and author and ours else 1


if __name__ == "__main__":
    sys.exit(main())
