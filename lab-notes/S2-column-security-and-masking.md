# S2 — Column-level security and dynamic data masking

**Skill area:** Implement and manage an analytics solution → Configure security and governance
**Item:** Fabric Warehouse `WH_Sales` (workspace `DP700-Dev`), table `dbo.DimCustomer`
**Date:** 24 Dec 2026

## Scenario

Contoso HR rules for customer data:

1. Analysts may query customers but **must not see the Email column at all**.
2. Card numbers show **only the last 4 digits**, except to Finance.
3. Where a team may see emails, they are shown **masked**.

## Design

| Part | Where | Job |
| --- | --- | --- |
| Column-level security (CLS) | `GRANT SELECT` on named columns | The analyst can't read Email or CardNumber at all |
| Mask on CardNumber | `partial(0,"XXXX-XXXX-XXXX-",4)` | Shows only the last 4 digits |
| Mask on Email | `email()` | Shows `aXXX@XXXX.com` |
| UNMASK permission | `GRANT UNMASK` | Finance sees the real values |

**Test user:** a separate Entra ID user (`analyst@<tenant>`), created in the Entra admin center and given access by **sharing the warehouse item with no extra permissions**, not by a workspace role. Workspace Admins, Members and Contributors aren't restricted by CLS or masking, so the owner's account can't show the effect.

## Build

```sql
-- CLS: only three columns
GRANT SELECT ON dbo.DimCustomer (CustomerID, CustomerName, Region) TO [analyst@<tenant>];

-- Masks
ALTER TABLE dbo.DimCustomer
ALTER COLUMN Email ADD MASKED WITH (FUNCTION = 'email()');

ALTER TABLE dbo.DimCustomer
ALTER COLUMN CardNumber ADD MASKED WITH (FUNCTION = 'partial(0,"XXXX-XXXX-XXXX-",4)');

SELECT name, masking_function FROM sys.masked_columns;

-- Let the analyst see the masked columns
GRANT SELECT ON dbo.DimCustomer (Email, CardNumber) TO [analyst@<tenant>];

-- Finance-style access
GRANT UNMASK TO [analyst@<tenant>];
REVOKE UNMASK FROM [analyst@<tenant>];
```

## Test results (analyst account)

| Analyst's permissions | `SELECT * FROM dbo.DimCustomer` |
| --- | --- |
| SELECT on 3 columns only | Error: SELECT denied on column Email |
| + SELECT on Email, CardNumber (masked) | `aXXX@XXXX.com`, `XXXX-XXXX-XXXX-1234` |
| + UNMASK | Real emails and full card numbers |
| Workspace **Viewer** role | Still **masked** |
| `SELECT * FROM dbo.FactSales` (no grant) | Error: no permission |

| Who | Sees masked data? |
| --- | --- |
| Workspace Admin, Member, Contributor | No, real values |
| Workspace Viewer | **Yes, masked** |
| Shared item, no workspace role | Yes, masked |
| Anyone with UNMASK | No, real values |

## Break it: what went wrong and why

| Test | Result | Lesson |
| --- | --- | --- |
| `WHERE CardNumber LIKE '4111%'` as the masked analyst | Returns the matching customer | Filters use the **real** value, so masked data can be worked out by guessing. Masking is not a security boundary; use CLS when data must never be read |
| `DENY SELECT … (Email)` after a GRANT | `SELECT *` fails again | An explicit **DENY always wins** over a GRANT |
| Analyst added as workspace Viewer | Masks still applied; the analyst's open query tab showed "Can't find warehouse object" | Viewers are masked. A role change refreshes the warehouse, so open a new query tab |
| `ADD MASKED WITH (FUNCTION = 'default()')` on an already-masked column | **No error**: the mask was silently replaced | Mask changes need review in Git; restore with `DROP MASKED`, then `ADD MASKED … email()` |

## What Git stores

After the commit, `dbo/Tables/DimCustomer.sql` includes the `MASKED WITH` clauses, and the warehouse folder gained `Security/analyst@<tenant>.sql` containing `CREATE USER … FOR EXTERNAL PROVIDER`. Object-level GRANTs were revoked in the clean-up, so they aren't in the commit.

## Clean up

```sql
REVOKE SELECT ON dbo.DimCustomer FROM [analyst@<tenant>];
REVOKE UNMASK FROM [analyst@<tenant>];
```

The analyst was removed from the workspace; the masks and the item share stay for later labs.

## Exam takeaways

- "Must not see the column" → **CLS**. "Show only the last 4 digits" → **partial()** mask. "Email shown masked" → **email()**. "Except Finance" → **GRANT UNMASK**.
- Masking changes what is **shown**, not what is stored, and it isn't encryption.
- **DENY beats GRANT.**
- Least privilege: share the item and GRANT specific columns, rather than giving a workspace role.
- Rows → RLS ([S1](S1-row-level-security.md)); columns → CLS; values → masking.
