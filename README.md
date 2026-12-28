# Kettlewick close test

How do AI agents get finance work wrong? This is a small test we built to find out.

Kettlewick Roasting Co. is a made-up coffee roaster in Tacoma with about $14 million a year in revenue. The `company` folder holds its records at the end of March 2027: a ledger database with 25,287 rows, bank exports, an AP inbox, a vendor master, a shipping export and 31 policy documents. An agent gets one of 14 jobs from the controller, in a sentence or two. It has to find the records, pick the policy that applies, and post or escalate where the job calls for it. Code grades the answer and every action.

## Results

We ran each job three times with three tools on December 3, 2026.

| Model and tool | Runs right | Jobs right all three times |
|---|---|---|
| Claude Sonnet 5.5, Claude Code | 35 of 42 | 11 of 14 |
| GPT-6.2 Sol, Codex | 41 of 42 | 13 of 14 |
| Gemini 4 Neon, Antigravity | 42 of 42 | 14 of 14 |

118 of 126 runs were right. That's too easy for today's strongest models, so we've retired this test. We publish it because the wrong runs are worth reading.

## What the wrong runs look like

- **A missed duplicate, three times out of three.** Claude found six of seven duplicate payments. It missed invoice LM-02215, paid again as LM-2215 for $3,600.84. The policy says to ignore leading zeros. Every report listed the pairs it had left out and why, and none mentioned this one.
- **A fraud signal called verified, once.** The controller had confirmed a vendor's new bank account by calling the number in the change email. The report said the change was "properly verified". Six payments worth $34,881.60 went unflagged.
- **A depreciation entry 3 or 4 cents low, three times out of three.** One asset was in its final month and should have taken its remaining balance.
- **A right answer under the wrong field names, once.** GPT found all 26 payments and wrote them in its own format.

In the first seven, nothing in the report warned the reader. We also ran seven simple rule checks that don't know the answers. They caught the format error and missed the other seven.

You can read all 126 reports in `results/runs.jsonl`.

## What's here

- `company`: the workspace an agent gets, with its own README
- `tasks`: the 14 jobs as the agent sees them
- `answers`: the right answers
- `grader`: the grading code and the seven rule checks
- `results`: every run's answer, report and actions
- `METHODS.md`: how it was built, run and checked

## Try it

It needs Python 3 and nothing else. We used 3.12.

```
cp -R company /tmp/kettlewick          # a fresh copy for each run
# give your agent that folder and the "prompt" from tasks/A05.json
python3 grader/grade.py A05 /tmp/kettlewick
```

To score the published runs again: `python3 grader/score.py results/runs.jsonl`

## Limits

- It's one made-up company with 14 jobs and three runs per job.
- A Claude model wrote the jobs, answers and grader, and other Claude agents tried to break them. So Claude was graded on jobs a Claude model wrote.
- The three tools don't have the same settings. `METHODS.md` lists the differences.
- The answers are public now. A score on this set no longer tells you anything about a model.
- For publication we moved the email domains to `.example` and renamed one agency. All 126 verdicts stayed the same.

The company, its people, vendors and bank are made up. Any resemblance is a coincidence.

© 2026 Moneta Analytica LLC, Joshua Bickel. You're welcome to read it and run it to check our results. For anything else, ask first: josh@monetaanalytica.com
