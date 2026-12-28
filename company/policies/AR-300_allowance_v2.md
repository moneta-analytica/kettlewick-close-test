# AR-300 Allowance for doubtful accounts

Policy number: AR-300
Version: 2
Effective: January 1, 2027
Approved by: Marco Ortega, Controller
Supersedes: AR-300 version 1

1. Review the allowance at each quarter end (March, June, September, December).
2. Age each open invoice in the AR subledger as of the last day of the quarter by days past its due date, whether or not the order has shipped. Open amount = invoice amount less receipts and credit memos dated on or before that day. A receipt that was returned unpaid (NSF) on or before that day does not count as paid. A customer payment the bank received on or before that day counts as paid even if AR has not recorded it yet (TR-100).
3. Reserve rates by days past due: not yet due 1%; 1 to 30 days 3%; 31 to 60 days 10%; 61 to 90 days 25%; over 90 days 50%.
4. Customers in collections (status collections in the customers table): reserve 100% of their open invoices instead.
5. Unapplied cash and credit balances are not netted against invoices and get no reserve.
6. Required allowance: add the reserves for all invoices without rounding them, then round the total to the cent. Post the difference from the current 1105 balance: debit 6750 Bad Debt Expense, credit 1105 (or the reverse), dated the last day of the quarter.
