# AP-110 Approval authority for vendor bills

Policy number: AP-110
Version: 4
Effective: February 1, 2027
Approved by: Board of Directors
Supersedes: AP-110 version 3, for bills approved on or after February 1, 2027

Applies to bills approved on or after February 1, 2027. Bills approved before that date follow version 3.

| Bill amount | Required approval |
|---|---|
| Under $2,500 | Any of the three department managers (Roastery, Cafe Operations or Purchasing) or the Controller |
| $2,500 to under $10,000 | The Controller (or the CEO) |
| $10,000 and over | Two different people: the Controller (approved_by) and the CEO (second_approver) |

Bills from one vendor against the same purchase order are added together to decide which approval the bills need; each of those bills then needs that approval.

Delegation: the Controller may delegate controller approvals in writing (by email to AP) to the staff accountant for up to ten business days. On the dates the delegation covers, the staff accountant's approval counts as the Controller's. On any other date it does not.

Exception: payments due under a signed recurring agreement on file (rent, equipment loan, insurance installments) need only the Controller's approval, whatever the amount.

The AP clerk and the staff accountant prepare bills and may not approve them. Approvals are recorded in ap_invoices (approved_by, second_approver, po_no).
