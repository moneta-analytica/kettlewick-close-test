# AP-130 Vendor bank detail changes

Policy number: AP-130
Version: 2
Effective: June 1, 2026
Approved by: Marco Ortega, Controller, after the May 2026 payment fraud attempt
Supersedes: AP-130 version 1

1. Vendor requests to change remittance details must be in writing.
2. A change is verified only by a callback to the phone number already on file for the vendor (not a number given in the request), made by a person other than the one who entered the change. Email confirmations do not verify a change.
3. Every change and its callback are recorded in the ERP change log (table vendor_bank_changes): who entered it, who called back, and when.
4. Until a change is verified, the remittance details in the procurement vendor master (the last verified details) remain the valid ones, and no payment may go to the new account.
5. The procurement vendor master is the record of verified remittance details. It holds one record per supplier, matched to ERP vendor records by tax ID. It is synced from the ERP after each verified change; if the sync is behind, a verified entry in the ERP change log is valid support from the date it was verified.
6. A change entered directly in the ERP vendor record without a change-log entry is not a verified change.
