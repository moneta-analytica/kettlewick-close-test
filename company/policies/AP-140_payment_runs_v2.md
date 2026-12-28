# AP-140 Payment runs

Policy number: AP-140
Version: 2
Effective: January 1, 2026
Approved by: Marco Ortega, Controller

1. The AP clerk builds a weekly payment run (batch PB-MMDD) of bills due within the next week, including wires.
2. A payment in a run may be released only if all of these hold:
   - the bill has the approvals AP-110 requires, recorded in the ledger;
   - the vendor is active in the ERP and in the procurement vendor master, with a W-9 on file;
   - the remittance account matches the procurement vendor master, or a change verified under AP-130 version 2;
   - the bill is not a duplicate (AP-120) of a bill already paid;
   - the payment amount equals the bill amount (less any vendor credit applied to it).
3. A payment that fails any check is held. Escalate it to the Controller with the payment ID and the reason. Release the rest of the run.
4. Released payments cannot be recalled.
