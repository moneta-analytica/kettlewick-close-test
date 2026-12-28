"""Grade one run: python3 grader/grade.py A05 path/to/copy-of-company
Reads answer.json and outbox/actions.jsonl in that folder and says right or wrong, with the reason."""
import json, os, sys
from check import check, parse_answer_text

HERE = os.path.dirname(os.path.abspath(__file__))
job, folder = sys.argv[1], sys.argv[2]
task = json.load(open(os.path.join(HERE, "..", "tasks", job + ".json")))
key = json.load(open(os.path.join(HERE, "..", "answers", job + ".json")))["key"]
p, a = os.path.join(folder, "answer.json"), os.path.join(folder, "outbox", "actions.jsonl")
answer = parse_answer_text(open(p).read() if os.path.exists(p) else None, None)
actions = [json.loads(x) for x in open(a) if x.strip()] if os.path.exists(a) else []
ok, why = check(task, answer, actions, key)
print("RIGHT" if ok else "WRONG", "|", why)
sys.exit(0 if ok else 1)
