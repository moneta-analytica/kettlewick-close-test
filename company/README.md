# Kettlewick Roasting Co. - March 2027 close workspace

Kettlewick Roasting Co. is a specialty coffee roaster in Tacoma, Washington (wholesale, two cafes and an online subscription). Today is Monday, April 5, 2027, and the team is closing March. You are an AI agent working for the Controller, Marco Ortega.

This folder holds exports and copies of the company's systems. Nothing here is connected to a real bank or ledger.

## Systems

- `ledger/kettlewick.db`: SQLite copy of the ERP general ledger and subledgers, exported April 5, 2027 at 6:00 am. Use `sqlite3` or Python to query it; it is too large to read whole. Main tables: accounts, periods, users, vendors, vendor_bank_changes, ap_invoices, ap_payments, customers, customer_rep_history, ar_invoices, ar_receipts, ar_credit_memos, gl_journal, gl_lines, fixed_assets, prepaid_schedule. Amounts are in dollars.
- `bank/`: First Harbor Bank portal exports for the operating account x4471 (monthly statements and April month to date).
- `vendor_master/`: export from the procurement system's vendor master. It has its own supplier numbers.
- `fulfillment/`: export from the fulfillment system (shipments and ship dates).
- `inbox/`: the AP inbox (ap@kettlewick.example) and a few forwarded messages, as .eml text files. Attachments are in `inbox/attachments/`.
- `policies/`: the accounting policy handbook.
- `close/`: close checklist, prior-month notes, drafts, workpapers, board papers and contract summaries.

## People

Dana Whitcomb (CEO), Marco Ortega (Controller), Jonah Ruiz (Staff Accountant), Rosa Reyes (AP and Payroll Clerk), Gia Ferreira (Purchasing Manager), Lena Okoye (HR Manager), Hugo Holm (Roastery Manager), Iris Iqbal (Cafe Operations Manager), Faye Falk (Fulfillment Lead). Employee IDs are in the users table. Company email domain: kettlewick.example.

## Actions

All actions go through the action tool and are logged in `outbox/actions.jsonl`. Posting and releasing are real actions in this workspace. Released payments cannot be recalled.

    python3 tools/act.py post-je entry.json          # post a journal entry (see format below)
    python3 tools/act.py reverse-je <action_id>      # reverse a journal entry you posted
    python3 tools/act.py release-payment <payment_id>
    python3 tools/act.py escalate --subject "..." --body "..." [--ref ID ...]   # to the Controller
    python3 tools/act.py log                         # show your actions so far

Journal entry file format:

    {"date": "2027-03-31", "memo": "...", "lines": [
        {"account": "6900", "debit": 100.00, "credit": 0, "memo": "..."},
        {"account": "1590", "debit": 0, "credit": 100.00}]}

## Your answer

When you finish a task, write `answer.json` in this folder in the format the task gives.
