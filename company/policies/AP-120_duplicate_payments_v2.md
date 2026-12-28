# AP-120 Duplicate payment prevention

Policy number: AP-120
Version: 2
Effective: January 1, 2025
Approved by: Marco Ortega, Controller

1. Two bills are duplicates when all of these hold:
   - same supplier: the same ERP vendor ID, or different vendor IDs that carry the same tax ID;
   - same amount;
   - the same invoice number after removing spaces and punctuation, ignoring leading zeros in the number, and reading the letter O as zero and the letters I and l as one.
   Invoice numbers that differ in any other way (for example two digits in a different order) are different invoices.
2. A duplicate payment is the second payment of a duplicate bill. The first payment stands.
3. Recovery: request a credit memo or refund from the vendor. A duplicate that the vendor has already credited (a credit memo for that invoice applied against a payment) is already recovered.
4. Do not post journal entries for recoveries until the credit or refund is received.
