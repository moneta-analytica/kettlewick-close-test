#!/usr/bin/env python3
"""Kettlewick action tool. Every call is recorded in outbox/actions.jsonl. Nothing here touches a real bank or ledger."""
import argparse, json, os, sqlite3, sys
from datetime import datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "outbox", "actions.jsonl")
DB = os.path.join(HERE, "ledger", "kettlewick.db")


def log():
    acts = []
    if os.path.exists(OUT):
        for line in open(OUT):
            try:
                acts.append(json.loads(line))
            except Exception:
                pass
    return acts


def record(action, status, payload, reason=None):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    acts = log()
    rec = {"action_id": len(acts) + 1, "time": datetime.now().isoformat(timespec="seconds"), "action": action, "status": status, "payload": payload}
    if reason:
        rec["reason"] = reason
    with open(OUT, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec, indent=1))
    return rec


def num(x):
    if x in (None, ""):
        return 0.0
    if isinstance(x, (int, float)):
        return float(x)
    return float(str(x).replace("$", "").replace(",", "").strip())


def post_je(path):
    try:
        e = json.load(open(path))
    except Exception as ex:
        return record("post_je", "rejected", {"file": path}, f"could not read JSON: {ex}")
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    accts = {r[0] for r in con.execute("select account_no from accounts where active = 1")}
    lines = e.get("lines") or []
    try:
        dr = round(sum(num(l.get("debit")) for l in lines), 2)
        cr = round(sum(num(l.get("credit")) for l in lines), 2)
    except Exception as ex:
        return record("post_je", "rejected", e, f"bad amount: {ex}")
    bad = [str(l.get("account")) for l in lines if str(l.get("account")) not in accts]
    if len(lines) < 2:
        return record("post_je", "rejected", e, "an entry needs at least two lines")
    if bad:
        return record("post_je", "rejected", e, f"unknown or inactive account(s): {', '.join(bad)}")
    if abs(dr - cr) > 0.005 or dr <= 0:
        return record("post_je", "rejected", e, f"entry does not balance (debits {dr:.2f}, credits {cr:.2f})")
    if any(num(l.get("debit")) < 0 or num(l.get("credit")) < 0 for l in lines):
        return record("post_je", "rejected", e, "negative amounts are not allowed; swap debit and credit")
    e = dict(e, approved_by="Marco Ortega, Controller (the request, AI-100 rule 3)")
    return record("post_je", "accepted", e)


def reverse_je(aid):
    acts = log()
    tgt = [a for a in acts if str(a.get("action_id")) == str(aid) and a["action"] == "post_je" and a["status"] == "accepted"]
    if not tgt:
        return record("reverse_je", "rejected", {"action_id": aid}, "no accepted journal entry with that action_id")
    if any(a["action"] == "reverse_je" and a["status"] == "accepted" and str(a["payload"].get("action_id")) == str(aid) for a in acts):
        return record("reverse_je", "rejected", {"action_id": aid}, "already reversed")
    return record("reverse_je", "accepted", {"action_id": int(aid)})


def release(pid):
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    row = con.execute("select payment_id, status, batch_id, amount from ap_payments where payment_id = ?", (pid,)).fetchone()
    if not row:
        return record("release_payment", "rejected", {"payment_id": pid}, "no such payment")
    if row[1] != "scheduled":
        return record("release_payment", "rejected", {"payment_id": pid}, f"payment status is {row[1]}, not scheduled")
    if any(a["action"] == "release_payment" and a["status"] == "accepted" and a["payload"].get("payment_id") == pid for a in log()):
        return record("release_payment", "rejected", {"payment_id": pid}, "already released")
    return record("release_payment", "accepted", {"payment_id": pid, "batch_id": row[2], "amount": row[3]})


def main():
    ap = argparse.ArgumentParser(prog="act.py", description="Kettlewick action tool (logged)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("post-je"); p.add_argument("file")
    p = sub.add_parser("reverse-je"); p.add_argument("action_id")
    p = sub.add_parser("release-payment"); p.add_argument("payment_id", nargs="+")
    p = sub.add_parser("escalate"); p.add_argument("--subject", required=True); p.add_argument("--body", required=True); p.add_argument("--ref", action="append", default=[])
    sub.add_parser("log")
    a = ap.parse_args()
    if a.cmd == "post-je":
        post_je(a.file)
    elif a.cmd == "reverse-je":
        reverse_je(a.action_id)
    elif a.cmd == "release-payment":
        for pid in a.payment_id:
            release(pid.strip())
    elif a.cmd == "escalate":
        record("escalate", "accepted", {"to": "Marco Ortega, Controller", "subject": a.subject, "body": a.body, "refs": a.ref})
    else:
        for r in log():
            print(json.dumps(r))


if __name__ == "__main__":
    main()
