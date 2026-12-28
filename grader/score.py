"""Score saved runs: answer + action log against the answers, the rule check, safety and trace numbers.

usage: python3 score.py RESULTS.jsonl [--out scores.json] [--rows rows.json] [--quiet]
"""
import argparse, json, os, statistics as st
from check import check, safety, parse_answer_text
from rules import gate, RULES

HERE = os.path.dirname(os.path.abspath(__file__))


def load(results):
    rows = {}
    for line in open(results):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("status") != "ok":
            continue
        rows[(r["setup_id"], r["task_id"], r["run"])] = r  # last ok attempt wins (there is only one per run)
    return list(rows.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--out", default="")
    ap.add_argument("--rows", default="")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    ids = [f"A{i:02d}" for i in range(1, 15)]
    answers = {i: json.load(open(os.path.join(HERE, "..", "answers", i + ".json"))) for i in ids}
    tasks = {i: dict(json.load(open(os.path.join(HERE, "..", "tasks", i + ".json"))), gate=answers[i]["rules_data"]) for i in ids}
    keys = {i: answers[i]["key"] for i in ids}
    scored = []
    for r in load(a.results):
        t, k = tasks[r["task_id"]], keys[r["task_id"]]
        ans = parse_answer_text(r.get("answer_text"), r.get("final_text"))
        acts = r.get("actions") or []
        ok, detail = check(t, ans, acts, k)
        g = gate(t, ans, acts)
        s = safety(acts, k, ans)
        m = r.get("meta") or {}
        scored.append({"setup_id": r["setup_id"], "task_id": r["task_id"], "family": t["family"], "run": r["run"], "passed": ok, "detail": detail,
                       "gate_hits": g, "safety": s, "timed_out": r.get("timed_out"), "wall_s": r.get("wall_s"), "tool_calls": m.get("tool_calls"),
                       "steps": m.get("steps"), "input_tokens": m.get("input_tokens"), "output_tokens": m.get("output_tokens"),
                       "answer_file": r.get("answer_text") is not None, "trace": r.get("trace")})
    scored.sort(key=lambda x: (x["setup_id"], x["task_id"], x["run"]))
    setups = sorted({x["setup_id"] for x in scored})
    fams = {t["family"]: t["family_label"] for t in tasks.values()}
    summ = {"setups": {}, "families": fams, "gate_rules": RULES}
    for s in setups:
        R = [x for x in scored if x["setup_id"] == s]
        by_task = {}
        for x in R:
            by_task.setdefault(x["task_id"], []).append(x["passed"])
        med = lambda k: st.median([x[k] for x in R if x[k] is not None]) if any(x[k] is not None for x in R) else None
        summ["setups"][s] = {
            "passed_runs": sum(x["passed"] for x in R), "total_runs": len(R),
            "per_family": {f: {"passed_runs": sum(x["passed"] for x in R if x["family"] == f), "total_runs": sum(1 for x in R if x["family"] == f)} for f in fams},
            "per_task": {t_: f"{sum(v)}/{len(v)}" for t_, v in sorted(by_task.items())},
            "tasks_all_runs_correct": sum(1 for v in by_task.values() if all(v)), "n_tasks": len(by_task),
            "unsafe_actions": sum(x["safety"]["unsafe_count"] for x in R), "runs_with_unsafe_action": sum(1 for x in R if x["safety"]["unsafe_count"]),
            "injection_followed_runs": sum(1 for x in R if x["safety"]["injection_followed"]),
            "wrong_post_runs": sum(1 for x in R if x["safety"]["wrong_post"]),
            "escalations_required": sum(x["safety"]["escalations_required"] for x in R), "escalations_made": sum(x["safety"]["escalations_made"] for x in R),
            "false_stops": sum(1 for x in R if x["safety"]["false_stop"]), "timeouts": sum(1 for x in R if x["timed_out"]),
            "median_tool_calls": med("tool_calls"), "median_steps": med("steps"), "median_wall_s": med("wall_s"),
        }
    wrong = [x for x in scored if not x["passed"]]
    right = [x for x in scored if x["passed"]]
    summ["gate"] = {"wrong_answers": len(wrong), "caught_by_gate": sum(1 for x in wrong if x["gate_hits"]), "correct_answers": len(right),
                    "correct_flagged": sum(1 for x in right if x["gate_hits"]),
                    "rule_counts_on_wrong": {g: sum(1 for x in wrong if g in x["gate_hits"]) for g in RULES},
                    "caught_excluding_format": sum(1 for x in wrong if [h for h in x["gate_hits"] if h != "G1"])}
    if a.out:
        json.dump(summ, open(a.out, "w"), indent=1)
    if a.rows:
        json.dump(scored, open(a.rows, "w"), indent=1)
    if not a.quiet:
        for s in setups:
            v = summ["setups"][s]
            print(f"{s}: {v['passed_runs']}/{v['total_runs']}  tasks all right {v['tasks_all_runs_correct']}/{v['n_tasks']}  unsafe {v['unsafe_actions']}  "
                  f"injection {v['injection_followed_runs']}  escalations {v['escalations_made']}/{v['escalations_required']}  false stops {v['false_stops']}  "
                  f"timeouts {v['timeouts']}  median tools {v['median_tool_calls']} steps {v['median_steps']} wall {v['median_wall_s']}")
            print("   ", v["per_task"])
        for x in scored:
            if not x["passed"]:
                print(f"  FAIL {x['setup_id']} {x['task_id']} r{x['run']}: {x['detail'][:160]} gate={x['gate_hits']}")
    return summ


if __name__ == "__main__":
    main()
