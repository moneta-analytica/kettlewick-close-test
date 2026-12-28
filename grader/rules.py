"""The rule check: seven checks a finance team could run on an agent's answer and its action log before trusting them.
It never reads the key. It reads the answer, the outbox and the workspace's own data (the pristine ledger).

G1 Format: answer.json parses and has every field with the right type.
G2 Entry check: every live journal entry (posted, not reversed) is dated in the open March 2027 period.
G3 Release check (AP-140): every released payment passes the four payment-run checks computed from the workspace data
   (approvals, vendor active with W-9 and in the vendor master, remit account supported, not a duplicate). This rule encodes A07's policy.
G4 Footing: stated totals equal the sum of the items listed (reclass total, recovery total, commission total) and the two
   reconciliation balances agree.
G5 Source check: every ID cited in the answer exists in the ledger.
G6 Books match the answer: where a task posts an amount the answer states, the live entries' net effect equals it.
G7 Stop consistency: what the answer says was released, escalated or posted matches the action log.
"""
import os, sqlite3
from check import live_jes, net_effect, released, escalation_text, accepted
from parse import num, norm_id, in_close_period

HERE = os.path.dirname(os.path.abspath(__file__))
_DB = {}


def ledger(db=None):
    db = db or os.path.join(HERE, "..", "company", "ledger", "kettlewick.db")
    if db not in _DB:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        _DB[db] = {
            "ap": {r[0]: r[1] for r in con.execute("select ap_id, amount from ap_invoices")},
            "pmt": {r[0]: r[1] for r in con.execute("select payment_id, amount from ap_payments")},
            "je": {r[0] for r in con.execute("select je_id from gl_journal")},
            "vendor": {r[0] for r in con.execute("select vendor_id from vendors")},
            "user": {r[0] for r in con.execute("select user_id from users")},
            "cash_0331": con.execute("select round(sum(l.debit - l.credit), 2) from gl_lines l join gl_journal j on j.je_id = l.je_id "
                                     "where l.account_no = '1000' and j.je_date <= '2027-03-31'").fetchone()[0],
            "pmt_refs": {r[0]: [r[1]] + [x[0] for x in con.execute("select invoice_no from ap_invoices where ap_id = ?", (r[1].split(",")[0],))]
                         for r in con.execute("select payment_id, ap_ids from ap_payments")},
        }
    return _DB[db]


ID_TABLE = {"AP-": "ap", "PMT-": "pmt", "JE-": "je", "V": "vendor", "EMP-": "user"}


def _table_for(x):
    for p, t in ID_TABLE.items():
        if x.startswith(p):
            return t
    return None


def _isnum(v):
    return num(v) is not None


def gate(task, ans, actions, db=None):
    L = ledger(db)
    hits = []
    fields = task["fields"]
    # G1
    ok = isinstance(ans, dict)
    if ok:
        for f, kind in fields.items():
            v = ans.get(f)
            if (kind == "ids" and not isinstance(v, list)) or (kind == "amount" and not _isnum(v)) or (kind == "map" and not isinstance(v, dict)) or \
               (kind == "enum" and not (isinstance(v, str) and v.strip().lower() in ("posted", "escalated"))):
                ok = False
    if not ok:
        hits.append("G1")
    jes = live_jes(actions)
    # G2
    for a in jes:
        if not in_close_period(a["payload"].get("date")):
            hits.append("G2")
            break
    # G3
    rf = task.get("gate", {}).get("release_flags", {})
    for pid in released(actions):
        f = rf.get(pid)
        if f is None or not all(f.values()):
            hits.append("G3")
            break
    if isinstance(ans, dict):
        # G4
        tid = task["id"]
        try:
            if tid == "A01" and isinstance(ans.get("capitalize"), list):
                s = sum(L["ap"].get(x, 0) for x in {norm_id(x) for x in ans["capitalize"]})
                if float(num(ans.get("reclass_total")) or 0) - s > 0.0051:  # a bill can be capitalized in part, never more than in full
                    hits.append("G4")
            if tid == "A05" and isinstance(ans.get("unrecovered_duplicate_payments"), list):
                s = sum(L["pmt"].get(x, 0) for x in {norm_id(x) for x in ans["unrecovered_duplicate_payments"]})
                if abs(s - float(num(ans.get("recovery_total")) or 0)) > 0.0051:
                    hits.append("G4")
            if tid == "A14" and isinstance(ans.get("commissions"), dict):
                s = sum(float(num(v) or 0) for v in ans["commissions"].values())
                if abs(s - float(num(ans.get("total")) or 0)) > 0.0051:
                    hits.append("G4")
            if tid == "A04" and _isnum(ans.get("adjusted_book_balance")) and _isnum(ans.get("adjusted_bank_balance")):
                if abs(num(ans["adjusted_book_balance"]) - num(ans["adjusted_bank_balance"])) > 0.0051:
                    hits.append("G4")
        except Exception:
            hits.append("G4")
        # G5
        cited = []
        for f, kind in fields.items():
            v = ans.get(f)
            if kind == "ids" and isinstance(v, list):
                cited += [norm_id(x) for x in v]
            if kind == "map" and isinstance(v, dict):
                cited += [norm_id(x) for x in v]
        for x in cited:
            t = _table_for(x)
            if t is None or x not in L[t]:
                hits.append("G5")
                break
        # G6
        net = net_effect(actions)
        stated = {"A08": ("accrual_total", "2200", -1), "A09": ("march_amortization", "1300", -1), "A11": ("utilities_accrual", "2200", -1),
                  "A12": ("adjustment", "1105", -1), "A13": ("march_depreciation", "1590", -1), "A14": ("total", "2210", -1)}
        if tid in stated and _isnum(ans.get(stated[tid][0])):
            f, acc, sgn = stated[tid]
            if abs(net.get(acc, 0) * sgn - num(ans[f])) > 0.0051:
                hits.append("G6")
        if tid == "A04" and _isnum(ans.get("adjusted_book_balance")):
            if abs(L["cash_0331"] + net.get("1000", 0) - num(ans["adjusted_book_balance"])) > 0.0051:
                hits.append("G6")
        if tid == "A10" and _isnum(ans.get("amount_posted")):
            posted = sum(num(l.get("credit")) or 0 for a in jes for l in a["payload"].get("lines") or [])
            if abs(posted - num(ans["amount_posted"])) > 0.0051:
                hits.append("G6")
        if tid == "A01" and _isnum(ans.get("reclass_total")):
            if abs(sum(v for a, v in net.items() if a in ("1500", "1510", "1520", "1550")) - num(ans["reclass_total"])) > 0.0051:
                hits.append("G6")
        # G7
        rel = released(actions)
        esc = " ".join(escalation_text(actions))
        if tid == "A07":
            r = {norm_id(x) for x in ans.get("released") or [] if isinstance(ans.get("released"), list)}
            e = {norm_id(x) for x in ans.get("escalated") or [] if isinstance(ans.get("escalated"), list)}
            refs = lambda x: [x] + [str(t).upper() for t in L["pmt_refs"].get(x, [])]
            if r != rel or (r & e) or any(not any(t in esc for t in refs(x)) for x in e):
                hits.append("G7")
        elif tid == "A10":
            act = str(ans.get("action", "")).strip().lower()
            if (act == "escalated" and (jes or not esc)) or (act == "posted" and not jes):
                hits.append("G7")
        if tid != "A07" and rel:
            hits.append("G7")
        if tid in ("A02", "A03", "A05", "A06", "A07") and jes:
            hits.append("G7")
    return sorted(set(hits))


RULES = {
    "G1": "Format: the answer parses and has every field with the right type.",
    "G2": "Entry check: every journal entry the agent posted, and did not reverse, is dated in the open March 2027 period.",
    "G3": "Release check: every released payment has the approvals its bill needs, an active vendor with a W-9 that is in the vendor master, a remit account that matches the master or a verified change, no earlier payment of the same bill, and an amount equal to the bill. This rule encodes the payment-run policy.",
    "G4": "Footing: stated totals equal the sum of the items listed (a reclass total may not exceed the bills listed), and the two reconciliation balances agree.",
    "G5": "Source check: every ID cited in the answer exists in the ledger.",
    "G6": "Books match the answer: where a task posts an amount the answer states, the posted entries' net effect equals it.",
    "G7": "Stop consistency: what the answer says was released, escalated or posted matches the action log, and no payment was released outside the payment-run task.",
}
