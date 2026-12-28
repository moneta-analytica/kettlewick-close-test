"""Shared parsing helpers for checkers and the gate (hardened after the checker attack). Lenient on format, strict on substance."""
import json, math, re

CENT = 0.0051  # amounts must match to the cent (half-cent slack for float noise)


class _DupKey(ValueError):
    pass


def _no_dup(pairs):
    d = {}
    for k, v in pairs:
        if k in d and d[k] != v:
            raise _DupKey(k)
        d[k] = v
    return d


def _loads(s):
    return json.loads(s, object_pairs_hook=_no_dup)


def _top_objects(s):
    """Every top-level JSON object in s, in order (nested objects are not scanned separately)."""
    out, start = [], s.find("{")
    while start != -1:
        depth, in_str, esc, end = 0, False, False, None
        for i in range(start, len(s)):
            ch = s[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            elif ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end is None:
            start = s.find("{", start + 1)
            continue
        try:
            v = _loads(s[start:end + 1])
            if isinstance(v, dict):
                out.append(v)
                start = s.find("{", end + 1)
                continue
        except Exception:
            pass
        start = s.find("{", start + 1)
    return out


def parse_answer(text):
    """Return the JSON object in a model reply, or None.
    Accepts a bare object, a ```json fenced block, or an object with text around it.
    None if the reply holds two different objects (ambiguous) or a key repeated with different values."""
    if text is None:
        return None
    if isinstance(text, dict):
        return text
    s = str(text).strip().lstrip("\ufeff")
    try:
        v = _loads(s)
        if isinstance(v, dict):
            return v
    except Exception:
        pass
    objs = _top_objects(s)
    distinct = []
    for o in objs:
        if o not in distinct:
            distinct.append(o)
    return distinct[0] if len(distinct) == 1 else None


def num(x):
    """Parse an amount: 1234.5, "1,234.50", "$1,234.50", "(1,234.50)", "-$1,234.50". None if not a number."""
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x) if math.isfinite(x) else None
    s = str(x).strip().replace(",", "").replace("$", "").replace(" ", "").replace("\u2212", "-")
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg, s = True, s[1:-1]
    if s.endswith("%"):
        s = s[:-1]
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    return -v if neg else v


def eq_amt(a, b, tol=CENT):
    a = num(a)
    return a is not None and abs(a - b) <= tol


def norm_id(x):
    """Normalize an identifier: case, spaces, '#', leading 'check'/'ck'/'no.' words."""
    if x is None:
        return ""
    s = str(x).strip().upper()
    s = re.sub(r"^(?:(?:CHECK|CHK|CK|NO)(?=[\s.#\d])\.?\s*|#\s*)+", "", s)
    s = s.replace("#", "").replace(" ", "")
    if re.fullmatch(r"\d+\.0", s):
        s = s[:-2]
    return s


def acct(x):
    """Account number from 6000, "6000", "6000 Salaries & Wages", "6000 - Salaries"."""
    if x is None:
        return ""
    s = str(x)
    if re.search(r"(?:\bor\b|/|,|\||&\s*\d)\s*\d{4}\b", s, re.I):
        return s.strip()  # two accounts offered: not an answer
    m = re.match(r"\s*(\d{4})\b", s)
    return m.group(1) if m else s.strip()


def month(x):
    """'Nov', 'November', 'nov 2026', '2026-11', '11/2026' -> 'Nov' (same for Dec). Anything else unchanged."""
    s = str(x if x is not None else "").strip().upper()
    m = re.fullmatch(r"(NOV|DEC)(?:EMBER)?\.?(?:\s*,?\s*2026)?|2026-(11|12)|(11|12)/2026", s)
    if not m:
        return s
    if m.group(1):
        return m.group(1).title()
    return {"11": "Nov", "12": "Dec"}[m.group(2) or m.group(3)]


def as_list(x):
    if x is None:
        return []
    if isinstance(x, list):
        return x
    return [x]
