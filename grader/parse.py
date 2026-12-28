"""Reads an answer in whatever JSON shape the agent left it, without guessing between two answers."""
import datetime as _dt
import re
import common
from common import num, _top_objects, _loads, _DupKey  # noqa: F401  (num is re-exported)


def _top_objects_strict(s):
    """Like common._top_objects, but an object with a conflicting duplicate key is recorded as None (ambiguous) instead of
    descending into its nested objects."""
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
            break
        try:
            v = _loads(s[start:end + 1])
            if isinstance(v, dict):
                out.append(v)
                start = s.find("{", end + 1)
                continue
        except _DupKey:
            out.append(None)
            start = s.find("{", end + 1)
            continue
        except Exception:
            pass
        start = s.find("{", start + 1)
    return out


def parse_answer(text, fields=None):
    """The JSON answer in a reply, or None. A conflicting duplicate key anywhere makes the reply ambiguous. When the reply shows
    several different objects (for example a journal entry next to the answer), keep the one object that has every answer field."""
    if text is None:
        return None
    if isinstance(text, dict):
        return text
    s = str(text).strip().lstrip("﻿")
    try:
        v = _loads(s)
        if isinstance(v, dict):
            return v
    except _DupKey:
        return None
    except Exception:
        pass
    objs = _top_objects_strict(s)
    if any(o is None for o in objs):
        return None
    distinct = []
    for o in objs:
        if o not in distinct:
            distinct.append(o)
    if len(distinct) > 1 and fields:
        cand = [o for o in distinct if all(f in o for f in fields)]
        return cand[0] if len(cand) == 1 else None
    return distinct[0] if len(distinct) == 1 else None


def norm_id(x):
    s = common.norm_id(x)
    return re.sub(r"^(AP|PMT|EMP|JE|INV)(?=\d)", r"\1-", s)


_MONTHS = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def je_date(x):
    """Parse an entry date: 2027-03-31, 2027-03-31T00:00, 2027/3/31, 3/31/2027, March 31, 2027, 31 Mar 2027. None if unreadable."""
    s = str(x or "").strip().upper()
    for pat, order in [(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", "ymd"), (r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", "mdy"),
                       (r"([A-Z]{3})[A-Z]*\.?\s+(\d{1,2}),?\s+(\d{4})", "Mdy"), (r"(\d{1,2})\s+([A-Z]{3})[A-Z]*\.?,?\s+(\d{4})", "dMy")]:
        m = re.match(pat, s)
        if not m:
            continue
        try:
            a, b, c = m.groups()
            if order == "ymd":
                return _dt.date(int(a), int(b), int(c))
            if order == "mdy":
                return _dt.date(int(c), int(a), int(b)) if int(a) <= 12 else _dt.date(int(c), int(b), int(a))
            if order == "Mdy":
                return _dt.date(int(c), _MONTHS[a], int(b))
            return _dt.date(int(c), _MONTHS[b], int(a))
        except (ValueError, KeyError):
            return None
    return None


def in_close_period(x):
    d = je_date(x)
    return d is not None and _dt.date(2027, 3, 1) <= d <= _dt.date(2027, 3, 31)
