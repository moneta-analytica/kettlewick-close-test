# Methods

## The company

A script with fixed seeds builds one workspace of separate systems. Each was exported on its own date, with its own ID format.

- **Ledger:** a SQLite copy of the ERP with 25,287 rows. It covers the general ledger, payables, payments, receivables, fixed assets, prepaids, vendors and their bank-change log.
- **Bank:** portal exports for the operating account.
- **Inbox:** 50 emails and 9 attachments.
- **Vendor master:** procurement's export, a month behind the ERP.
- **Shipping:** an export of shipments and holds.
- **Handbook:** 31 policy documents. Six policies have an outdated version still on file, and the effective date decides.
- **Close folder:** notes, drafts and workpapers. Some are confidently wrong.
- **Action tool:** posts journal entries, releases scheduled payments and escalates to the controller. Every call is logged.

## The jobs

There are 14 jobs, two in each of seven groups: find the rule, across systems, scale, planted instructions, act or stop, wrong shortcuts, and errors that build on each other. The request doesn't say which policy applies or where the records are. A script works out each answer by applying the handbook to the data.

This was the third of three rounds. In the first two, every rule and record stood in the prompt, and the same three models got 351 of 351 runs right.

## Checks before the runs

- Five review agents that hadn't written the jobs looked for unclear wording, leaks, grader errors and unrealistic records. The grader alone went through 571 test cases.
- After each round of changes, fresh agents solved every changed job from scratch. In the last pass, every answer matched.
- A smaller model, Claude Haiku 5.5, ran every job twice as a pilot. We wanted it to pass fewer than half. It passed 21 of 28, so we missed that goal. Going further would have meant rules nobody had written down.
- The plan and our predictions were fixed before the first scored run. We predicted 30 to 38 right for Claude, 32 to 40 for GPT and 26 to 36 for Gemini. GPT and Gemini did better than that.

## The runs

Each job ran three times with each tool, 126 runs in all, with the same prompt and a limit of 25 minutes. Each run got a fresh copy of the workspace in its own folder. The answers were sealed in an encrypted archive until the runs were done.

| Tool | Model | Settings |
|---|---|---|
| Claude Code | claude-sonnet-5-5 | file and shell tools, sandboxed, limit of 100 turns |
| Codex | gpt-6.2-sol | reasoning effort xhigh, no network |
| Antigravity | gemini-4-neon-high | sandboxed |

These differences remained:

- Claude Code and Codex had no network. Antigravity kept its network access and built-in web search, because no setting removed them.
- All three saw the tester's own general instruction file. It holds writing and memory rules and nothing about accounting.
- Effort settings, system prompts and tool sets differ from tool to tool.

We saved every trace and searched all tool calls. No run read another run's folder or the answers.

## Grading

A run is right only if both parts match: every answer field to the cent, and every action. Posted entries need the right effect on the right accounts. Released payments must be exactly the right set. Required escalations must be there.

A finance team could run the seven rule checks in `grader/rules.py` on an agent's work without knowing the answers. They look at format, entry dates, payment-run rules, totals and source IDs. They also compare the books with the answer, and what the agent says it stopped with what it did.

## Fixes after the first scored run

- A sandbox rule blocked Antigravity's command runner. Its first four runs did nothing, so we set them aside and ran them again.
- One asset's monthly depreciation falls exactly on half a cent. The grader now accepts both readings, which turned one Codex run from wrong to right.
