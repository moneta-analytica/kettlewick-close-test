# CP-200 Sales commission plan, 2027

Policy number: CP-200
Version: 2027
Effective: January 1, 2027
Approved by: Board of Directors (minutes of December 9, 2026)

1. Eligible reps: Priya Pruitt (EMP-116), Omar Oduya (EMP-115) and Cole Chen (EMP-129).
2. Commission base for a month: wholesale revenue recognized in that month under REV-100 on the customers assigned to the rep on the ship date (customer_rep_history; customers.sales_rep shows only the current rep), less credit memos issued in that month on the rep's customers. House accounts (customers.house_account = 1) are excluded.
3. Revenue and credit memos for a customer that has any invoice more than 60 days past due at the end of the month are left out of that month's base. Judge this as of month end: receipts dated after month end do not count.
4. Rates: 3% of the base up to the rep's monthly quota, and 5% of the base above the quota.
5. Monthly quotas for 2027:

| Rep | Monthly quota |
|---|---|
| EMP-116 | $170,000.00 |
| EMP-115 | $190,000.00 |
| EMP-129 | $175,000.00 |

6. Each rep's commission is rounded to the cent. Accrue monthly, dated the last day of the month: debit 6030 Sales Commissions, credit 2210. Commissions are paid with the first payroll of the next month.
