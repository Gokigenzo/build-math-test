"""Pure-Python KaTeX / LaTeX to Typst markup & math converter."""
import argparse
import json
import re
import sys
from dataclasses import dataclass

try:
    from . import __name__ as _pkg_name  # noqa: F401
except ImportError:
    pass


class LatexParseError(ValueError):
    """Raised when KaTeX/LaTeX math syntax cannot be parsed cleanly."""


# ---------------------------------------------------------------------------
# Symbol, command, delimiter, and color tables
# ---------------------------------------------------------------------------

GREEK_LOWER = {
    'alpha': 'alpha', 'beta': 'beta', 'gamma': 'gamma', 'delta': 'delta',
    'epsilon': 'epsilon.alt', 'varepsilon': 'epsilon', 'zeta': 'zeta', 'eta': 'eta',
    'theta': 'theta', 'vartheta': 'theta.alt', 'iota': 'iota', 'kappa': 'kappa',
    'varkappa': 'kappa.alt', 'lambda': 'lambda', 'mu': 'mu', 'nu': 'nu',
    'xi': 'xi', 'omicron': 'omicron', 'pi': 'pi', 'varpi': 'pi.alt',
    'rho': 'rho', 'varrho': 'rho.alt', 'sigma': 'sigma', 'varsigma': 'sigma.alt',
    'tau': 'tau', 'upsilon': 'upsilon', 'phi': 'phi.alt', 'varphi': 'phi',
    'chi': 'chi', 'psi': 'psi', 'omega': 'omega',
    'aleph': 'aleph', 'beth': 'beth', 'gimel': 'gimel', 'daleth': 'daleth',
    'imath': 'dotless.i', 'jmath': 'dotless.j', 'ell': 'ell',
    'wp': '℘', 'Re': 'Re', 'Im': 'Im', 'hbar': 'ℏ', 'hslash': 'ℏ',
}

GREEK_UPPER = {
    'Alpha': 'Alpha', 'Beta': 'Beta', 'Gamma': 'Gamma', 'Delta': 'Delta',
    'Epsilon': 'Epsilon', 'Zeta': 'Zeta', 'Eta': 'Eta', 'Theta': 'Theta',
    'Iota': 'Iota', 'Kappa': 'Kappa', 'Lambda': 'Lambda', 'Mu': 'Mu',
    'Nu': 'Nu', 'Xi': 'Xi', 'Omicron': 'Omicron', 'Pi': 'Pi',
    'Rho': 'Rho', 'Sigma': 'Sigma', 'Tau': 'Tau', 'Upsilon': 'Upsilon',
    'Phi': 'Phi', 'Chi': 'Chi', 'Psi': 'Psi', 'Omega': 'Omega',
    'varGamma': 'Gamma', 'varDelta': 'Delta', 'varTheta': 'Theta', 'varLambda': 'Lambda',
    'varXi': 'Xi', 'varPi': 'Pi', 'varSigma': 'Sigma', 'varUpsilon': 'Upsilon',
    'varPhi': 'Phi', 'varPsi': 'Psi', 'varOmega': 'Omega',
}

MATH_SYMBOLS = {
    **GREEK_LOWER,
    **GREEK_UPPER,
    # Relations & comparisons
    'le': '<=', 'leq': '<=', 'leqslant': 'lt.eq.slant', 'leqq': 'lt.eq',
    'ge': '>=', 'geq': '>=', 'geqslant': 'gt.eq.slant', 'geqq': 'gt.eq',
    'ne': '!=', 'neq': '!=', 'lt': '<', 'gt': '>',
    'll': 'lt.double', 'gg': 'gt.double', 'lll': 'lt.triple', 'ggg': 'gt.triple',
    'approx': 'approx', 'approxeq': 'approx.eq', 'cong': 'tilde.equiv', 'equiv': 'equiv',
    'sim': 'tilde.op', 'simeq': 'tilde.eq', 'asymp': 'asymp', 'propto': 'prop',
    'doteq': 'eq.dot', 'triangleq': 'eq.delta', 'coloneqq': ':=', 'eqqcolon': '=:',
    'prec': 'prec', 'succ': 'succ', 'preceq': 'prec.eq', 'succeq': 'succ.eq',
    'parallel': 'parallel', 'perp': 'perp', 'mid': 'divides', 'nmid': 'divides.not',
    'models': 'models', 'vdash': 'tack.r', 'dashv': 'tack.l',
    'notin': 'in.not', 'in': 'in', 'ni': 'in.rev', 'owns': 'in.rev',
    'subset': 'subset', 'supset': 'supset', 'subseteq': 'subset.eq', 'supseteq': 'supset.eq',
    'subsetneq': 'subset.neq', 'supsetneq': 'supset.neq',
    'nsubseteq': 'subset.eq.not', 'nsupseteq': 'supset.eq.not',
    'sqsubset': 'subset.sq', 'sqsupset': 'supset.sq',
    'sqsubseteq': 'subset.sq.eq', 'sqsupseteq': 'supset.sq.eq',
    'smile': 'smile', 'frown': 'frown', 'bowtie': 'bowtie',
    # Binary operators
    'times': 'times', 'div': 'div', 'cdot': 'dot.c', 'centerdot': 'dot.c',
    'ast': 'ast.op', 'star': 'star.op', 'circ': 'circle.small', 'bullet': 'bullet',
    'pm': 'plus.minus', 'mp': 'minus.plus', 'oplus': 'plus.o', 'ominus': 'minus.o',
    'otimes': 'times.o', 'oslash': 'slash.o', 'odot': 'dot.o',
    'cup': 'union', 'cap': 'inter', 'uplus': 'union.plus', 'sqcup': 'union.sq', 'sqcap': 'inter.sq',
    'setminus': 'without', 'smallsetminus': 'without', 'wr': 'wreath',
    'vee': 'or', 'lor': 'or', 'wedge': 'and', 'land': 'and',
    'dagger': 'dagger', 'ddagger': 'dagger.double', 'amalg': 'product.co',
    'triangle': 'triangle.t', 'bigtriangleup': 'triangle.t', 'bigtriangledown': 'triangle.b',
    'diamond': 'diamond.stroked.small',
    # Arrows
    'to': '->', 'rightarrow': '->', 'gets': '<-', 'leftarrow': '<-',
    'leftrightarrow': '<->', 'mapsto': '|->', 'longmapsto': 'arrow.r.long.bar',
    'longrightarrow': '-->', 'longleftarrow': '<--', 'longleftrightarrow': '<-->',
    'Rightarrow': '=>', 'implies': '=>', 'Leftarrow': '<==',
    'Leftrightarrow': '<=>', 'iff': '<=>',
    'Longrightarrow': '==>', 'Longleftarrow': '<==', 'Longleftrightarrow': '<==>',
    'uparrow': 'arrow.t', 'downarrow': 'arrow.b', 'updownarrow': 'arrow.t.b',
    'Uparrow': 'arrow.t.double', 'Downarrow': 'arrow.b.double', 'Updownarrow': 'arrow.t.b.double',
    'nearrow': 'arrow.tr', 'searrow': 'arrow.br', 'swarrow': 'arrow.bl', 'nwarrow': 'arrow.tl',
    'hookrightarrow': 'arrow.r.hook', 'hookleftarrow': 'arrow.l.hook',
    'rightharpoonup': 'harpoon.rt', 'rightharpoondown': 'harpoon.rb',
    'leftharpoonup': 'harpoon.lt', 'leftharpoondown': 'harpoon.lb',
    'rightleftharpoons': 'harpoons.rtlb',
    # Logic, sets, calculus, geometry, misc
    'forall': 'forall', 'exists': 'exists', 'nexists': 'exists.not',
    'neg': 'not', 'lnot': 'not', 'emptyset': 'emptyset', 'varnothing': 'emptyset',
    'infty': 'infinity', 'partial': 'partial', 'nabla': 'nabla',
    'therefore': 'therefore', 'because': 'because', 'qed': 'qed', 'blacksquare': 'square.filled',
    'square': 'square.stroked', 'Box': 'square.stroked', 'angle': 'angle', 'measuredangle': 'angle.arc',
    'top': 'top', 'bot': 'bot', 'prime': 'prime', 'backprime': 'prime.rev',
    'surd': 'sqrt', 'degree': 'degree', 'checkmark': '"✓"',
    'dots': 'dots.h', 'ldots': 'dots.h', 'cdots': 'dots.c', 'vdots': 'dots.v', 'ddots': 'dots.down',
    'dotsb': 'dots.c', 'dotsc': 'dots.h', 'dotsi': 'dots.c', 'dotsm': 'dots.c', 'dotso': 'dots.h',
    'colon': ':', 'vert': 'bar.v', 'Vert': '‖', 'lvert': 'bar.v', 'rvert': 'bar.v',
    'lVert': '‖', 'rVert': '‖', '|': '‖',
    'backslash': '\\',
    'langle': 'chevron.l', 'rangle': 'chevron.r', 'lceil': 'ceil.l', 'rceil': 'ceil.r',
    'lfloor': 'floor.l', 'rfloor': 'floor.r',
    # Blackboard shortcuts
    'R': 'RR', 'N': 'NN', 'Z': 'ZZ', 'Q': 'QQ', 'C': 'CC',
    # Escaped punctuation
    '%': '%', '&': '&', '#': '\\#', '_': '\\_', '$': '\\$', '{': '\\{', '}': '\\}',
}

TEXT_ESCAPES = {
    '%': '%', '&': '&', '#': '#', '_': '_', '$': '$', '{': '{', '}': '}',
    '\\': '\\', ' ': ' ', ',': '\u2009', ':': '\u205f', ';': '\u2004', '!': '',
}

SPACING_COMMANDS = {
    ',': 'thin',
    'thinspace': 'thin',
    ':': 'med',
    'medspace': 'med',
    ';': 'thick',
    'thickspace': 'thick',
    '!': '',
    'negthinspace': '',
    ' ': 'space',
    'quad': 'quad',
    'qquad': 'wide',
    'enspace': 'med',
    'enskip': 'med',
    'space': 'space',
}

UPRIGHT_FUNCTIONS = {
    'sin', 'cos', 'tan', 'cot', 'sec', 'csc',
    'arcsin', 'arccos', 'arctan', 'arccot', 'arcsec', 'arccsc',
    'sinh', 'cosh', 'tanh', 'coth', 'sech', 'csch',
    'ln', 'log', 'lg', 'exp', 'det', 'dim', 'gcd', 'lcm',
    'hom', 'ker', 'deg', 'arg', 'Pr', 'sgn', 'tr', 'rank',
    'mod', 'bmod',
}

LIMIT_FUNCTIONS = {
    'lim': 'lim',
    'limsup': 'limsup',
    'liminf': 'liminf',
    'sup': 'sup',
    'inf': 'inf',
    'max': 'max',
    'min': 'min',
    'argmax': 'op("arg max", limits: #true)',
    'argmin': 'op("arg min", limits: #true)',
}

NARY_OPERATORS = {
    'sum': 'sum',
    'prod': 'product',
    'coprod': 'product.co',
    'int': 'integral',
    'iint': 'integral.double',
    'iiint': 'integral.triple',
    'oint': 'integral.cont',
    'oiint': 'integral.surf',
    'bigcup': 'union.big',
    'bigcap': 'inter.big',
    'bigoplus': 'plus.o.big',
    'bigotimes': 'times.o.big',
    'bigsqcup': 'union.sq.big',
    'bigvee': 'or.big',
    'bigwedge': 'and.big',
    'biguplus': 'union.plus.big',
}

ACCENT_WRAPPERS = {
    'hat': 'hat',
    'widehat': 'hat',
    'tilde': 'tilde',
    'widetilde': 'tilde',
    'bar': 'macron',
    'vec': 'arrow',
    'overrightarrow': 'arrow',
    'overleftarrow': 'arrow.l',
    'dot': 'dot',
    'ddot': 'dot.double',
    'dddot': 'dot.triple',
    'acute': 'acute',
    'grave': 'grave',
    'breve': 'breve',
    'check': 'caron',
    'mathring': 'circle',
}

NOT_CHAR_MAP = {
    '=': '!=',
    '<': 'lt.not',
    '>': 'gt.not',
}

NOT_CMD_MAP = {
    'in': 'in.not',
    'ni': 'in.rev.not',
    'subset': 'subset.not',
    'supset': 'supset.not',
    'subseteq': 'subset.eq.not',
    'supseteq': 'supset.eq.not',
    'equiv': 'equiv.not',
    'approx': 'approx.not',
    'sim': 'tilde.not',
    'simeq': 'tilde.eq.not',
    'cong': 'tilde.equiv.not',
    'parallel': 'parallel.not',
    'mid': 'divides.not',
    'le': 'lt.eq.not',
    'leq': 'lt.eq.not',
    'ge': 'gt.eq.not',
    'geq': 'gt.eq.not',
    'prec': 'prec.not',
    'succ': 'succ.not',
    'exists': 'exists.not',
    '=': '!=',
}

BLACKBOARD_CHARS = {
    'C': 'CC', 'H': 'HH', 'N': 'NN', 'P': 'PP',
    'Q': 'QQ', 'R': 'RR', 'Z': 'ZZ',
}

DELIM_CHARS = {
    '(': '(', ')': ')', '[': '[', ']': ']', '|': 'bar.v', '/': '\\/', '.': '',
    '{': '\\{', '}': '\\}',
    'lbrace': '\\{', 'rbrace': '\\}',
    'lvert': 'bar.v', 'rvert': 'bar.v', 'vert': 'bar.v',
    'lVert': '‖', 'rVert': '‖', 'Vert': '‖',
    'langle': 'chevron.l', 'rangle': 'chevron.r',
    'lfloor': 'floor.l', 'rfloor': 'floor.r',
    'lceil': 'ceil.l', 'rceil': 'ceil.r',
    'backslash': '\\',
}

SIZING_PREFIXES = {
    'big', 'Big', 'bigg', 'Bigg',
    'bigl', 'bigr', 'bigm', 'Bigl', 'Bigr', 'Bigm',
    'biggl', 'biggr', 'biggm', 'Biggl', 'Biggr', 'Biggm',
}

MATRIX_DELIMS = {
    'matrix': '#none',
    'smallmatrix': '#none',
    'pmatrix': '"("',
    'bmatrix': '"["',
    'Bmatrix': '"{"',
    'vmatrix': '"|"',
    'Vmatrix': '"||"',
}

CASE_ENVS = {'cases', 'dcases', 'rcases'}

ALIGN_ENVS = {
    'aligned', 'align', 'align*', 'gathered', 'gather', 'gather*',
    'split', 'equation', 'equation*', 'multline', 'multline*',
}

TEXT_STYLE_CMDS = {'text', 'textrm', 'mbox', 'hbox', 'textbf', 'textit'}
MATH_FONT_CMDS = {
    'mathrm', 'operatorname', 'operatorname*', 'mathbf', 'boldsymbol',
    'bm', 'mathit', 'mathbb', 'mathcal', 'mathfrak', 'mathsf', 'mathtt',
}

COLOR_NAMES = {
    'black', 'white', 'red', 'blue', 'green', 'gray', 'grey',
    'orange', 'purple', 'teal', 'navy', 'maroon', 'brown', 'cyan', 'magenta',
}

BINARY_STOP_SYMBOLS = {
    '+', '-', '=', '<', '>', ',', ';',
    'le', 'leq', 'leqslant', 'ge', 'geq', 'geqslant',
    'ne', 'neq', 'approx', 'equiv', 'sim', 'simeq', 'cong', 'propto',
    'to', 'rightarrow', 'leftarrow', 'leftrightarrow', 'Rightarrow', 'implies', 'iff',
    'pm', 'mp', 'lt', 'gt', 'in', 'notin', 'subset', 'subseteq', 'supset', 'supseteq',
}

_TAG_RE = re.compile(r'\\tag\*?\{([^{}]*)\}')


# ---------------------------------------------------------------------------
# Delimiter splitting & helper utilities
# ---------------------------------------------------------------------------

def _is_escaped(text, pos):
    backslashes = 0
    idx = pos - 1
    while idx >= 0 and text[idx] == '\\':
        backslashes += 1
        idx -= 1
    return (backslashes % 2) == 1


def _find_closing_dollar(text, start):
    """Find matching single '$' closing delimiter using currency-safe rules."""
    n = len(text)
    i = start
    while i < n:
        ch = text[i]
        if ch == '\\' and i + 1 < n:
            i += 2
            continue
        if ch == '$' and (i + 1 >= n or text[i + 1] != '$'):
            prev_ch = text[i - 1]
            next_ch = text[i + 1] if i + 1 < n else ''
            if not prev_ch.isspace() and not (next_ch and next_ch.isdigit()):
                return i
        if ch == '\n':
            if i + 1 < n and text[i + 1] == '\n':
                return -1
        i += 1
    return -1


def _find_closing_seq(text, start, seq):
    n = len(text)
    seq_len = len(seq)
    i = start
    while i <= n - seq_len:
        if text[i] == '\\':
            if text.startswith(seq, i):
                return i
            i += 2
            continue
        if text.startswith(seq, i):
            return i
        i += 1
    return -1


def split_math_segments(text):
    """Split mixed prose and KaTeX/LaTeX delimiters into ('text'|'inline'|'display', val) tuples."""
    if not text:
        return [('text', '')]
    if '$' not in text and '\\(' not in text and '\\[' not in text:
        return [('text', text)]

    segments = []
    buf = []
    i = 0
    n = len(text)
    found_math = False

    def _flush_text():
        if buf:
            segments.append(('text', ''.join(buf)))
            buf.clear()

    while i < n:
        ch = text[i]
        if ch == '\\' and i + 1 < n:
            nxt = text[i + 1]
            if nxt == '(':
                end = _find_closing_seq(text, i + 2, '\\)')
                if end != -1:
                    inner = text[i + 2:end]
                    if inner.strip():
                        _flush_text()
                        segments.append(('inline', inner.strip()))
                        found_math = True
                        i = end + 2
                        continue
            elif nxt == '[':
                end = _find_closing_seq(text, i + 2, '\\]')
                if end != -1:
                    inner = text[i + 2:end]
                    if inner.strip():
                        _flush_text()
                        segments.append(('display', inner.strip()))
                        found_math = True
                        i = end + 2
                        continue
            buf.append(text[i:i + 2])
            i += 2
            continue

        if ch == '$' and not _is_escaped(text, i):
            if i + 1 < n and text[i + 1] == '$':
                end = _find_closing_seq(text, i + 2, '$$')
                if end != -1:
                    inner = text[i + 2:end]
                    if inner.strip():
                        _flush_text()
                        segments.append(('display', inner.strip()))
                        found_math = True
                        i = end + 2
                        continue
            else:
                next_ch = text[i + 1] if i + 1 < n else ''
                if next_ch and not next_ch.isspace() and next_ch != '$':
                    end = _find_closing_dollar(text, i + 1)
                    if end != -1:
                        inner = text[i + 1:end]
                        if inner.strip():
                            _flush_text()
                            segments.append(('inline', inner.strip()))
                            found_math = True
                            i = end + 1
                            continue
        buf.append(ch)
        i += 1

    _flush_text()
    if not found_math:
        return [('text', text)]
    return [
        ('text', val.replace('\\$', '$')) if kind == 'text' else (kind, val)
        for kind, val in segments
    ]


def has_math(text):
    """Return True if text contains at least one inline or display math segment."""
    if not text or ('$' not in text and '\\(' not in text and '\\[' not in text):
        return False
    return any(kind != 'text' for kind, _ in split_math_segments(text))


def approx_visual_length(text):
    """Approximate visual character count of text containing LaTeX math for column sizing."""
    raw = str(text or '')
    if not has_math(raw):
        return len(raw)
    total = 0
    for kind, val in split_math_segments(raw):
        if kind == 'text':
            total += len(val)
        else:
            cleaned = re.sub(
                r'\\(?:left|right|big[lrm]?|Big[lrm]?|frac|dfrac|tfrac|sqrt|text|mathrm|mathbf|mathbb|mathcal)\b',
                '', val,
            )
            cleaned = re.sub(r'\\[A-Za-z]+', 'x', cleaned)
            cleaned = re.sub(r'[{}$^_]', '', cleaned)
            total += max(1, len(cleaned.strip()))
    return total


def extract_tag(latex):
    """Extract optional \\tag{...} / \\tag*{...} from display LaTeX, returning (cleaned, tag_text)."""
    if not latex or '\\tag' not in latex:
        return (latex or '').strip(), None
    tag_text = None

    def _repl(match):
        nonlocal tag_text
        raw_match = match.group(0)
        inner = match.group(1).strip()
        if raw_match.startswith('\\tag*'):
            tag_text = inner
        else:
            tag_text = inner if (inner.startswith('(') and inner.endswith(')')) else f'({inner})'
        return ''

    cleaned = _TAG_RE.sub(_repl, latex, count=1).strip()
    return cleaned, tag_text


def escape_typst_text(text):
    """Escape Typst markup special characters in plain prose."""
    out = []
    for ch in text:
        if ch in '\\#*_ $ <>@[]~`':
            if ch == ' ':
                out.append(ch)
            else:
                out.append('\\' + ch)
        else:
            out.append(ch)
    escaped = ''.join(out)
    escaped = escaped.replace('//', r'\/\/').replace('/*', r'\/\*')
    return escaped


def _escape_typst_string(text):
    return text.replace('\\', '\\\\').replace('"', '\\"')


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Token:
    kind: str  # 'cmd', 'char', 'lbrace', 'rbrace', 'sub', 'sup', 'amp', 'nl', 'prime'
    value: str
    pos: int


def _tokenize(latex):
    tokens = []
    i = 0
    n = len(latex)
    while i < n:
        ch = latex[i]
        if ch.isspace():
            i += 1
            continue
        if ch == '\\':
            if i + 1 >= n:
                raise LatexParseError(f'Trailing backslash at position {i}')
            nxt = latex[i + 1]
            if nxt == '\\':
                tokens.append(Token('nl', '\\\\', i))
                i += 2
                continue
            if nxt.isalpha():
                j = i + 2
                while j < n and latex[j].isalpha():
                    j += 1
                cmd = latex[i + 1:j]
                if j < n and latex[j] == '*' and cmd in ('operatorname', 'tag'):
                    cmd += '*'
                    j += 1
                tokens.append(Token('cmd', cmd, i))
                i = j
                continue
            tokens.append(Token('cmd', nxt, i))
            i += 2
            continue
        if ch == '{':
            tokens.append(Token('lbrace', '{', i))
            i += 1
        elif ch == '}':
            tokens.append(Token('rbrace', '}', i))
            i += 1
        elif ch == '_':
            tokens.append(Token('sub', '_', i))
            i += 1
        elif ch == '^':
            tokens.append(Token('sup', '^', i))
            i += 1
        elif ch == '&':
            tokens.append(Token('amp', '&', i))
            i += 1
        elif ch == "'":
            j = i
            while j < n and latex[j] == "'":
                j += 1
            tokens.append(Token('prime', latex[i:j], i))
            i = j
        elif ch == '~':
            tokens.append(Token('cmd', ' ', i))
            i += 1
        else:
            tokens.append(Token('char', ch, i))
            i += 1
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser -> Typst math expression
# ---------------------------------------------------------------------------

def _wrap_script_arg(expr):
    expr = expr.strip()
    if not expr:
        return '""'
    if (
        len(expr) == 1 and expr.isalnum()
    ) or (
        expr.startswith('"') and expr.endswith('"')
    ) or (
        expr.startswith('(') and expr.endswith(')')
    ):
        return expr
    return f'({expr})'


def _join_frags(frags):
    cleaned = [f for f in frags if f]
    if not cleaned:
        return ''
    out = [cleaned[0]]
    for frag in cleaned[1:]:
        prev = out[-1]
        if frag in ('","', '\\/') or prev.endswith(('","', '\\/')):
            out[-1] = prev + frag
        elif prev.endswith('degree') and frag.startswith('"'):
            out[-1] = prev + frag
        else:
            out.append(frag)
    return ' '.join(out)


class _TypstParser:
    def __init__(self, latex, *, strict=True, display=False):
        self.latex = latex
        self.tokens = _tokenize(latex)
        self.pos = 0
        self.strict = strict
        self.display = display

    def peek(self, offset=0):
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else None

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_all(self):
        rows = []
        while True:
            frags = self._parse_seq(stop_kinds={'nl'})
            rows.append(_join_frags(frags))
            tok = self.peek()
            if tok is not None and tok.kind == 'nl':
                self.advance()
                self._read_optional_bracket_raw()
                continue
            break
        if self.pos < len(self.tokens):
            tok = self.peek()
            if tok.kind == 'rbrace':
                raise LatexParseError(f'Unmatched closing brace at position {tok.pos}')
            raise LatexParseError(f'Unexpected token {tok.value!r} at position {tok.pos}')
        if len(rows) > 1 and not rows[-1]:
            rows.pop()
        return ' \\ '.join(r for r in rows if r) if len(rows) > 1 else (rows[0] if rows else '')

    def _read_balanced_raw(self):
        tok = self.peek()
        if tok is None:
            raise LatexParseError('Expected braced argument at end of input')
        if tok.kind != 'lbrace':
            self.advance()
            return tok.value
        start_idx = tok.pos + 1
        depth = 0
        while self.pos < len(self.tokens):
            cur = self.advance()
            if cur.kind == 'lbrace':
                depth += 1
            elif cur.kind == 'rbrace':
                depth -= 1
                if depth == 0:
                    return self.latex[start_idx:cur.pos]
        raise LatexParseError(f'Unclosed "{{" starting at position {start_idx - 1}')

    def _read_optional_bracket_raw(self):
        tok = self.peek()
        if tok is None or tok.kind != 'char' or tok.value != '[':
            return None
        self.advance()
        start_idx = tok.pos + 1
        depth = 0
        while self.pos < len(self.tokens):
            cur = self.advance()
            if cur.kind == 'lbrace':
                depth += 1
            elif cur.kind == 'rbrace' and depth > 0:
                depth -= 1
            elif depth == 0 and cur.kind == 'char' and cur.value == ']':
                return self.latex[start_idx:cur.pos]
        raise LatexParseError(f'Unclosed "[" starting at position {start_idx - 1}')

    def _read_optional_bracket_expr(self):
        tok = self.peek()
        if tok is None or tok.kind != 'char' or tok.value != '[':
            return None
        self.advance()
        frags = []
        while True:
            cur = self.peek()
            if cur is None:
                raise LatexParseError(f'Unclosed "[" starting at position {tok.pos}')
            if cur.kind == 'char' and cur.value == ']':
                self.advance()
                return _join_frags(frags)
            frags.extend(self._parse_seq(stop_kinds={'rbrace'}, stop_chars={']'}))
            if self.peek() and self.peek().kind == 'char' and self.peek().value == ']':
                self.advance()
                return _join_frags(frags)
            if self.peek() is None or self.peek().kind == 'rbrace':
                raise LatexParseError(f'Unclosed "[" starting at position {tok.pos}')

    def _parse_arg(self):
        tok = self.peek()
        if tok is None:
            raise LatexParseError('Missing required argument at end of formula')
        if tok.kind == 'lbrace':
            self.advance()
            frags = self._parse_seq(stop_kinds={'rbrace'})
            if self.peek() is None or self.peek().kind != 'rbrace':
                raise LatexParseError(f'Unclosed "{{" starting at position {tok.pos}')
            self.advance()
            return _join_frags(frags)
        atom = self._parse_atom(single_char=True)
        return atom or ''

    def _parse_text_arg(self, *, wrapper=None):
        raw = self._read_balanced_raw()
        parts = []
        i = 0
        n = len(raw)
        buf = []

        def _flush():
            if buf:
                s = _escape_typst_string(''.join(buf))
                quoted = f'"{s}"'
                parts.append(f'{wrapper}({quoted})' if wrapper else quoted)
                buf.clear()

        while i < n:
            ch = raw[i]
            if ch == '\\' and i + 1 < n:
                nxt = raw[i + 1]
                if nxt in TEXT_ESCAPES:
                    buf.append(TEXT_ESCAPES[nxt])
                    i += 2
                    continue
                if nxt.isalpha():
                    j = i + 2
                    while j < n and raw[j].isalpha():
                        j += 1
                    cmd = raw[i + 1:j]
                    if cmd in TEXT_ESCAPES:
                        buf.append(TEXT_ESCAPES[cmd])
                        i = j
                        continue
                buf.append(nxt)
                i += 2
                continue
            if ch == '$':
                end = _find_closing_dollar(raw, i + 1)
                if end != -1:
                    _flush()
                    sub = _TypstParser(raw[i + 1:end], strict=self.strict, display=False).parse_all()
                    if sub:
                        parts.append(sub)
                    i = end + 1
                    continue
            buf.append(ch)
            i += 1
        _flush()
        return _join_frags(parts) if parts else '""'

    def _parse_seq(self, *, stop_kinds, stop_cmds=None, stop_chars=None, stop_infix=False):
        stop_cmds = stop_cmds or set()
        stop_chars = stop_chars or set()
        frags = []

        while self.pos < len(self.tokens):
            tok = self.peek()
            if tok.kind in stop_kinds:
                break
            if tok.kind == 'char' and tok.value in stop_chars:
                break
            if tok.kind == 'cmd':
                if tok.value in stop_cmds:
                    break
                if stop_infix and tok.value in ('over', 'choose', 'atop'):
                    break
                if tok.value in ('over', 'choose', 'atop'):
                    self.advance()
                    den_frags = self._parse_seq(stop_kinds=stop_kinds, stop_cmds=stop_cmds, stop_chars=stop_chars)
                    num = _join_frags(frags) or '""'
                    den = _join_frags(den_frags) or '""'
                    if tok.value == 'choose':
                        return [f'binom({num}, {den})']
                    if tok.value == 'atop':
                        return [f'stack(dir: ttb, {num}, {den})']
                    return [f'frac({num}, {den})']
                if tok.value == 'color':
                    self.advance()
                    self._read_balanced_raw()
                    continue
                if tok.value in ('displaystyle', 'textstyle', 'scriptstyle', 'scriptscriptstyle'):
                    self.advance()
                    continue
                if tok.value in ('limits', 'nolimits', 'nonumber', 'notag'):
                    self.advance()
                    continue
                if tok.value in ('tag', 'tag*'):
                    self.advance()
                    self._read_balanced_raw()
                    continue

            item = self._parse_scripted_atom()
            if item:
                frags.append(item)
        return frags

    def _peek_is_prescript_target(self):
        nxt = self.peek()
        if nxt is None:
            return False
        if nxt.kind in ('rbrace', 'amp', 'nl', 'sub', 'sup', 'prime'):
            return False
        if nxt.kind == 'char' and nxt.value in ('+', '-', '=', '<', '>', ',', ';', ')', ']'):
            return False
        if nxt.kind == 'cmd' and nxt.value in BINARY_STOP_SYMBOLS | {'right', 'end', 'over', 'choose', 'atop'}:
            return False
        return True

    def _parse_scripted_atom(self):
        tok = self.peek()
        is_empty_brace_base = (
            tok is not None
            and tok.kind == 'lbrace'
            and self.peek(1) is not None
            and self.peek(1).kind == 'rbrace'
        )
        is_leading_script = tok is not None and tok.kind in ('sub', 'sup')

        if is_empty_brace_base:
            self.advance()
            self.advance()
            base = ''
        elif is_leading_script:
            base = ''
        else:
            base = self._parse_atom()
            if base is None:
                return None

        if (is_empty_brace_base or is_leading_script) and (
            self.peek() and self.peek().kind in ('sub', 'sup')
        ):
            sub_expr, sup_expr = self._read_single_script_pair()
            if self._peek_is_prescript_target():
                target = self._parse_scripted_atom()
                args = [target or '""']
                if sup_expr is not None:
                    args.append(f'tl: {sup_expr}')
                if sub_expr is not None:
                    args.append(f'bl: {sub_expr}')
                attached = f'attach({", ".join(args)})'
                return self._attach_scripts(attached)
            pre = '""'
            if sub_expr is not None:
                pre += f'_{_wrap_script_arg(sub_expr)}'
            if sup_expr is not None:
                pre += f'^{_wrap_script_arg(sup_expr)}'
            return self._attach_scripts(pre)

        return self._attach_scripts(base)

    def _read_single_script_pair(self):
        sub_expr = None
        sup_expr = None
        has_sub = False
        has_sup = False
        while self.peek() and self.peek().kind in ('sub', 'sup'):
            tok = self.advance()
            if tok.kind == 'sub':
                if has_sub:
                    raise LatexParseError(f'Double subscript at position {tok.pos}')
                has_sub = True
                sub_expr = self._parse_arg()
            else:
                if has_sup:
                    raise LatexParseError(f'Double superscript at position {tok.pos}')
                has_sup = True
                sup_expr = self._parse_arg()
        return sub_expr, sup_expr

    def _attach_scripts(self, base):
        while self.pos < len(self.tokens):
            primes = []
            while self.peek() and self.peek().kind == 'prime':
                primes.append(self.advance().value)
            prime_str = ''.join(primes)

            sub_expr, sup_expr = self._read_single_script_pair()
            has_sub = sub_expr is not None
            has_sup = sup_expr is not None

            if not prime_str and not has_sub and not has_sup:
                break

            # Handle ^\circ degree notation cleanly at baseline (27^\circ\text{C} -> 27 degree "C")
            if not prime_str and not has_sub and has_sup and sup_expr.strip() == 'circle.small':
                base = f'{base} degree' if base else 'degree'
                continue

            if base.startswith('__BRACE_TOP__(') and has_sup and not has_sub and not prime_str:
                inner = base[len('__BRACE_TOP__('):-1]
                base = f'overbrace({inner}, {sup_expr})'
                continue
            if base.startswith('__BRACE_BOT__(') and has_sub and not has_sup and not prime_str:
                inner = base[len('__BRACE_BOT__('):-1]
                base = f'underbrace({inner}, {sub_expr})'
                continue

            if prime_str:
                base = f'{base}{prime_str}'
            if has_sub:
                base = f'{base}_{_wrap_script_arg(sub_expr)}'
            if has_sup:
                base = f'{base}^{_wrap_script_arg(sup_expr)}'

        if base.startswith('__BRACE_TOP__('):
            base = f'overbrace({base[len("__BRACE_TOP__("):-1]})'
        elif base.startswith('__BRACE_BOT__('):
            base = f'underbrace({base[len("__BRACE_BOT__("):-1]})'
        return base

    def _parse_atom(self, *, single_char=False):
        tok = self.peek()
        if tok is None:
            return None

        if tok.kind == 'lbrace':
            p1, p2 = self.peek(1), self.peek(2)
            if (
                p1 is not None and p1.kind == 'char' and p1.value == ','
                and p2 is not None and p2.kind == 'rbrace'
            ):
                self.advance()
                self.advance()
                self.advance()
                return '","'
            self.advance()
            inner = self._parse_seq(stop_kinds={'rbrace'})
            if self.peek() is None or self.peek().kind != 'rbrace':
                raise LatexParseError(f'Unclosed "{{" starting at position {tok.pos}')
            self.advance()
            joined = _join_frags(inner)
            if not joined:
                return '""'
            nxt = self.peek()
            if nxt and nxt.kind in ('sub', 'sup', 'prime') and len(inner) > 1:
                return f'({joined})'
            return joined

        if tok.kind == 'char':
            ch = tok.value
            if ch.isdigit() and not single_char:
                digits = []
                while self.peek() and self.peek().kind == 'char' and self.peek().value.isdigit():
                    digits.append(self.advance().value)
                return ''.join(digits)
            self.advance()
            if ch == '/':
                return '\\/'
            if ch.isalpha() and ord(ch) > 127:
                return f'"{_escape_typst_string(ch)}"'
            return ch

        if tok.kind == 'prime':
            self.advance()
            return tok.value

        if tok.kind == 'cmd':
            return self._parse_command()

        raise LatexParseError(f'Unexpected token {tok.value!r} at position {tok.pos}')

    def _read_delim_char(self):
        tok = self.peek()
        if tok is None:
            raise LatexParseError('Expected delimiter at end of input')
        self.advance()
        if tok.kind == 'cmd' and tok.value == '|':
            return '‖'
        if tok.kind in ('char', 'cmd') and tok.value in DELIM_CHARS:
            return DELIM_CHARS[tok.value]
        raise LatexParseError(f'Unsupported delimiter {tok.value!r} at position {tok.pos}')

    def _parse_command(self):
        tok = self.advance()
        cmd = tok.value

        if cmd in SPACING_COMMANDS:
            return SPACING_COMMANDS[cmd] or None

        if cmd in TEXT_STYLE_CMDS:
            wrapper = 'bold' if cmd == 'textbf' else ('italic' if cmd == 'textit' else None)
            return self._parse_text_arg(wrapper=wrapper)

        if cmd in MATH_FONT_CMDS:
            if cmd == 'mathbb':
                arg = self._parse_arg().strip()
                if arg in BLACKBOARD_CHARS:
                    return BLACKBOARD_CHARS[arg]
                return f'bb({arg})'
            if cmd in ('mathrm',):
                return f'upright({self._parse_arg()})'
            if cmd in ('operatorname', 'operatorname*'):
                raw = self._read_balanced_raw()
                escaped = f'"{_escape_typst_string(raw)}"'
                if cmd == 'operatorname*':
                    return f'op({escaped}, limits: #true)'
                return f'op({escaped})'
            if cmd in ('mathbf', 'boldsymbol', 'bm'):
                return f'bold({self._parse_arg()})'
            if cmd == 'mathit':
                return f'italic({self._parse_arg()})'
            if cmd == 'mathcal':
                return f'cal({self._parse_arg()})'
            if cmd == 'mathfrak':
                return f'frak({self._parse_arg()})'
            if cmd == 'mathsf':
                return f'sans({self._parse_arg()})'
            return f'mono({self._parse_arg()})'

        if cmd == 'textcolor':
            self._read_balanced_raw()
            return self._parse_arg()

        if cmd in ('frac', 'dfrac', 'tfrac', 'cfrac'):
            num = self._parse_arg() or '""'
            den = self._parse_arg() or '""'
            expr = f'frac({num}, {den})'
            if cmd in ('dfrac', 'cfrac') and not self.display:
                return f'display({expr})'
            return expr

        if cmd in ('binom', 'dbinom', 'tbinom'):
            num = self._parse_arg() or '""'
            den = self._parse_arg() or '""'
            return f'binom({num}, {den})'

        if cmd == 'genfrac':
            left_d = self._read_balanced_raw().strip()
            right_d = self._read_balanced_raw().strip()
            thick = self._read_balanced_raw().strip()
            self._read_balanced_raw()
            num = self._parse_arg() or '""'
            den = self._parse_arg() or '""'
            core = f'stack(dir: ttb, {num}, {den})' if thick in ('0', '0pt', '0px', '0em') else f'frac({num}, {den})'
            if left_d or right_d:
                ld = '' if left_d in ('', '.') else DELIM_CHARS.get(left_d, left_d)
                rd = '' if right_d in ('', '.') else DELIM_CHARS.get(right_d, right_d)
                return f'lr({ld} {core} {rd})'
            return core

        if cmd == 'sqrt':
            deg = self._read_optional_bracket_expr()
            expr = self._parse_arg() or '""'
            if deg is not None:
                return f'root({deg}, {expr})'
            return f'sqrt({expr})'

        if cmd in NARY_OPERATORS:
            op_name = NARY_OPERATORS[cmd]
            if self.peek() and self.peek().kind == 'cmd' and self.peek().value in ('limits', 'nolimits'):
                lim_cmd = self.advance().value
                if lim_cmd == 'limits':
                    return f'limits({op_name})'
                return f'scripts({op_name})'
            return op_name

        if cmd in LIMIT_FUNCTIONS:
            base_fn = LIMIT_FUNCTIONS[cmd]
            if self.peek() and self.peek().kind == 'cmd' and self.peek().value in ('limits', 'nolimits'):
                lim_cmd = self.advance().value
                return f'limits({base_fn})' if lim_cmd == 'limits' else f'scripts({base_fn})'
            return base_fn

        if cmd in UPRIGHT_FUNCTIONS:
            return cmd if cmd in ('sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh', 'ln', 'log', 'exp', 'det', 'dim', 'gcd', 'lcm', 'deg', 'arg', 'mod') else f'op("{cmd}")'

        if cmd == 'pmod':
            arg = self._parse_arg()
            return f'(mod {arg})'

        if cmd == 'left':
            return self._parse_left_right(tok.pos)

        if cmd == 'right':
            raise LatexParseError(f'Unmatched \\right at position {tok.pos}')

        if cmd in SIZING_PREFIXES:
            dch = self._read_delim_char()
            return dch or None

        if cmd in ACCENT_WRAPPERS:
            return f'{ACCENT_WRAPPERS[cmd]}({self._parse_arg()})'

        if cmd == 'overleftrightarrow':
            return f'accent({self._parse_arg()}, arrow.l.r)'

        if cmd == 'overline':
            return f'overline({self._parse_arg()})'

        if cmd == 'underline':
            return f'underline({self._parse_arg()})'

        if cmd == 'overbrace':
            return f'__BRACE_TOP__({self._parse_arg()})'

        if cmd == 'underbrace':
            return f'__BRACE_BOT__({self._parse_arg()})'

        if cmd in ('overset', 'stackrel'):
            top_expr = self._parse_arg()
            base_expr = self._parse_arg()
            return f'limits({base_expr})^({_wrap_script_arg(top_expr)})'

        if cmd == 'underset':
            bot_expr = self._parse_arg()
            base_expr = self._parse_arg()
            return f'limits({base_expr})_({_wrap_script_arg(bot_expr)})'

        if cmd in ('xrightarrow', 'xleftarrow'):
            bot_expr = self._read_optional_bracket_expr()
            top_expr = self._parse_arg()
            arrow = '-->' if cmd == 'xrightarrow' else '<--'
            res = f'limits({arrow})^({_wrap_script_arg(top_expr)})'
            if bot_expr is not None:
                res += f'_({_wrap_script_arg(bot_expr)})'
            return res

        if cmd == 'boxed':
            body = self._parse_arg()
            return f'#box(stroke: 0.5pt, inset: 2pt, ${body}$)'

        if cmd in ('cancel', 'bcancel', 'xcancel'):
            body = self._parse_arg()
            if cmd == 'cancel':
                return f'cancel({body})'
            if cmd == 'bcancel':
                return f'cancel(inverted: #true, {body})'
            return f'cancel(cross: #true, {body})'

        if cmd in ('phantom', 'hphantom', 'vphantom'):
            return f'hide({self._parse_arg()})'

        if cmd == 'substack':
            open_tok = self.peek()
            if open_tok is None or open_tok.kind != 'lbrace':
                raise LatexParseError('Expected braced argument for \\substack')
            self.advance()
            rows = []
            while True:
                row_frags = self._parse_seq(stop_kinds={'rbrace', 'nl'})
                rows.append(_join_frags(row_frags))
                cur = self.peek()
                if cur is not None and cur.kind == 'nl':
                    self.advance()
                    self._read_optional_bracket_raw()
                    continue
                break
            if self.peek() is None or self.peek().kind != 'rbrace':
                raise LatexParseError(f'Unclosed "{{" starting at position {open_tok.pos}')
            self.advance()
            if len(rows) > 1 and not rows[-1]:
                rows.pop()
            args = '; '.join(r or '""' for r in rows)
            return f'mat(delim: #none, {args})'

        if cmd == 'not':
            nxt = self.peek()
            if nxt is not None:
                if nxt.kind == 'char' and nxt.value in NOT_CHAR_MAP:
                    self.advance()
                    return NOT_CHAR_MAP[nxt.value]
                if nxt.kind == 'cmd' and nxt.value in NOT_CMD_MAP:
                    self.advance()
                    return NOT_CMD_MAP[nxt.value]
            if self.strict:
                raise LatexParseError(f'Unsupported \\not target at position {tok.pos}')
            return 'cancel'

        if cmd == 'begin':
            return self._parse_environment(tok.pos)

        if cmd == 'end':
            raise LatexParseError(f'Unmatched \\end at position {tok.pos}')

        if cmd in MATH_SYMBOLS:
            return MATH_SYMBOLS[cmd]

        if self.strict:
            raise LatexParseError(f'Unsupported LaTeX command \\{cmd} at position {tok.pos}')
        return f'"{_escape_typst_string(cmd)}"'

    def _parse_left_right(self, start_pos):
        beg = self._read_delim_char()
        parts = []
        while self.pos < len(self.tokens):
            tok = self.peek()
            if tok.kind == 'cmd' and tok.value == 'right':
                self.advance()
                end = self._read_delim_char()
                inner = _join_frags(parts)
                return f'lr({beg} {inner} {end})'.strip()
            if tok.kind == 'cmd' and tok.value == 'middle':
                self.advance()
                mid_ch = self._read_delim_char() or 'bar.v'
                parts.append(f'mid({mid_ch})')
                continue
            if tok.kind == 'char' and tok.value in ('+', '-', '=', '<', '>', ',', ';', ':', '(', ')', '[', ']'):
                self.advance()
                parts.append(tok.value)
                continue
            item = self._parse_scripted_atom()
            if item:
                parts.append(item)
        raise LatexParseError(f'Unclosed \\left starting at position {start_pos}')

    def _parse_environment(self, start_pos):
        env = self._read_balanced_raw().strip()
        if env == 'array':
            self._read_balanced_raw()

        rows = [[]]
        cur_cell = []
        while self.pos < len(self.tokens):
            tok = self.peek()
            if tok.kind == 'cmd' and tok.value == 'end':
                self.advance()
                end_env = self._read_balanced_raw().strip()
                if end_env != env:
                    raise LatexParseError(f'Mismatched environment \\begin{{{env}}} ... \\end{{{end_env}}}')
                rows[-1].append(_join_frags(cur_cell))
                if len(rows) > 1 and len(rows[-1]) == 1 and not rows[-1][0]:
                    rows.pop()
                return self._build_env_expr(env, rows)
            if tok.kind == 'amp':
                self.advance()
                rows[-1].append(_join_frags(cur_cell))
                cur_cell = []
                continue
            if tok.kind == 'nl':
                self.advance()
                self._read_optional_bracket_raw()
                rows[-1].append(_join_frags(cur_cell))
                rows.append([])
                cur_cell = []
                continue
            if tok.kind == 'cmd' and tok.value in ('hline', 'nonumber', 'notag'):
                self.advance()
                continue
            if tok.kind == 'cmd' and tok.value in ('tag', 'tag*'):
                self.advance()
                self._read_balanced_raw()
                continue
            item = self._parse_scripted_atom()
            if item:
                cur_cell.append(item)

        raise LatexParseError(f'Unclosed \\begin{{{env}}} starting at position {start_pos}')

    def _build_env_expr(self, env, rows):
        if env in MATRIX_DELIMS or env == 'array':
            delim = MATRIX_DELIMS.get(env, '#none')
            row_strs = []
            for row in rows:
                row_strs.append(', '.join(cell or '""' for cell in row))
            return f'mat(delim: {delim}, {"; ".join(row_strs)})'
        if env in CASE_ENVS:
            delim = '"{"' if env != 'rcases' else '"}"'
            row_strs = []
            for row in rows:
                row_strs.append(' & '.join(cell for cell in row if cell))
            return f'cases(delim: {delim}, {", ".join(row_strs)})'
        if env in ALIGN_ENVS:
            row_strs = []
            for row in rows:
                row_strs.append(' & '.join(cell for cell in row if cell))
            return ' \\ '.join(r for r in row_strs if r)
        raise LatexParseError(f'Unsupported LaTeX environment: {env}')


# ---------------------------------------------------------------------------
# Public compilation API
# ---------------------------------------------------------------------------

def latex_to_typst(latex, *, display=False, strict=True):
    """Compile a KaTeX/LaTeX math expression into a Typst math body string."""
    if not isinstance(latex, str) or not latex.strip():
        raise LatexParseError('LaTeX math expression must be a non-empty string')
    cleaned, _ = extract_tag(latex.strip())
    if not cleaned:
        raise LatexParseError('LaTeX math expression contains no formula body')
    expr = _TypstParser(cleaned, strict=strict, display=display).parse_all()
    return expr.strip() or '""'


def render_inline_markup(text, *, allow_display=True):
    """Convert mixed Vietnamese prose and LaTeX math into Typst markup."""
    segments = split_math_segments(text)
    parts = []
    for idx, (kind, content) in enumerate(segments):
        if kind == 'text':
            chunk = content
            if allow_display:
                if idx + 1 < len(segments) and segments[idx + 1][0] == 'display':
                    chunk = chunk.rstrip()
                if idx > 0 and segments[idx - 1][0] == 'display':
                    chunk = chunk.lstrip()
            if chunk:
                parts.append(escape_typst_text(chunk))
        elif kind == 'display' and allow_display:
            expr = latex_to_typst(content, display=True, strict=True)
            parts.append(f'\n$ {expr} $\n')
        else:
            expr = latex_to_typst(content, display=False, strict=True)
            parts.append(f'${expr}$')
    return ''.join(parts)


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def _ensure_utf8_stdio():
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, 'reconfigure', None)
        if callable(reconfigure):
            try:
                reconfigure(encoding='utf-8', errors='replace')
            except (AttributeError, ValueError, OSError):
                pass


def main(argv=None):
    """CLI entrypoint for testing LaTeX to Typst math conversion."""
    _ensure_utf8_stdio()
    parser = argparse.ArgumentParser(
        prog='math_typst.py',
        description='Convert or validate KaTeX/LaTeX math formulas as Typst math.',
    )
    parser.add_argument('latex', help='LaTeX / KaTeX expression (without outer $...$)')
    parser.add_argument('--display', action='store_true', help='Compile as display equation ($ ... $)')
    parser.add_argument('--strict', action='store_true', help='Reject unknown LaTeX commands')
    parser.add_argument('--check', action='store_true', help='Validate syntax and print JSON status')
    args = parser.parse_args(argv)

    cleaned, number = extract_tag(args.latex)
    try:
        expr = latex_to_typst(cleaned, display=args.display, strict=args.strict)
    except LatexParseError as exc:
        if args.check:
            print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False, indent=2))
            return 1
        print(f'LaTeX syntax error: {exc}', file=sys.stderr)
        return 1

    wrapped = f'$ {expr} $' if args.display else f'${expr}$'
    if args.check:
        print(json.dumps({
            'ok': True,
            'typst': wrapped,
            'display': args.display,
            'number': number,
        }, ensure_ascii=False, indent=2))
        return 0

    print(wrapped)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
