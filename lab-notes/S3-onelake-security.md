# S3 — OneLake security: a lakehouse table for one team

**Skill area:** Implement and manage an analytics solution → Configure security and governance
**Item:** Lakehouse `LH_Sales` and its SQL analytics endpoint (workspace `DP700-Dev`)
**Date:** 28 Dec 2026

## Scenario

`LH_Sales` holds sales data (`orders`) and a sensitive HR table (`hr_salaries`). The sales team must see **only `orders`**, in every engine: the lakehouse explorer, Spark and the SQL analytics endpoint.

## Design

| Part | Name | Job |
| --- | --- | --- |
| Sensitive table | `hr_salaries` | Data the analyst must never see |
| Item share | LH_Sales → analyst, **Read only** (no extra boxes) | Lets the analyst connect, with no data yet |
| OneLake security role | `SalesTeam`: Read, selected data = `dbo.orders` | Grants data access to one table only |
| DefaultReader role | Built in | Grants all data to anyone with ReadAll. Keep restricted users out of it |
| SQL endpoint access mode | **User's identity** | Makes SQL queries follow the OneLake role |

**Control plane vs data plane:** sharing and workspace roles decide what a user can *do* to an item. OneLake security roles decide which *data* they can see. Roles only affect Viewers and users with Read on the item; workspace Admin, Member and Contributor see everything.

## Build

1. Created `hr_salaries` from the setup notebook (`saveAsTable("hr_salaries")`).
2. Shared LH_Sales with the analyst with **every extra permission unticked**, so they had no ReadAll and therefore no DefaultReader.
3. **Manage OneLake security** → New role `SalesTeam` → Read → Selected data → Tables → dbo → `orders` → member: analyst.
4. SQL analytics endpoint → **Security** tab → **View data access mode** → **Data access mode settings** → **User's identity access mode** → Apply → Continue.

## Test results (analyst account)

| Where the analyst looked | orders | hr_salaries | Files |
| --- | --- | --- | --- |
| Lakehouse explorer | Visible | Hidden | Red ✕ (no access) |
| SQL endpoint, **delegated** mode (default) | Msg 373 SELECT denied | Msg 373 SELECT denied | – |
| SQL endpoint, **user's identity** mode | 3 rows | Msg 373 SELECT denied | – |
| Workspace Admin, either mode | All rows | All rows | Full access |

Audit view: **Manage OneLake security → All members in roles → Analyst → Granted data** listed 2 data objects: the `dbo` schema and the `orders` table (Read, granted by SalesTeam).

## What went wrong, and why

| Hit | Cause | Lesson |
| --- | --- | --- |
| **Manage OneLake security** greyed out | Working in the analyst's window | Only workspace Admin or Member can manage roles, which proves least privilege |
| Msg 373 on `orders` through SQL, even with SalesTeam | New SQL endpoints start in **delegated identity** mode, using the owner's identity and SQL permissions only | Switch to user's identity mode, or GRANT SELECT in SQL. Same user, different results in Spark and SQL = delegated mode |
| Analyst's open query tab broken after the mode switch | Switching mode pauses every SQL endpoint in the workspace and cancels running queries | Open a new query tab; switch modes outside working hours in real life |
| SalesTeam not in Git after the commit | `alm.settings.json` has `"DataAccessRoles": "Disabled"` | OneLake security roles are **not tracked in Git by default**; only the notebook change was committed |
| After enabling **Lakehouse settings → Track lakehouse objects in Fabric ALM → OneLake Security**, the next commit added `data-access-roles.json` | Tracking is per lakehouse and off by default | The file stores each role's **paths and permissions**, but `members` was **empty** for SalesTeam: users added by email are **not** saved to Git. DefaultReader is saved as `Path: *` with a virtual member of everyone with **ReadAll** |

## What Git stores for the roles

`scenario-labs/LH_Sales.Lakehouse/data-access-roles.json` after tracking was enabled:

| Role | Permission | Path | Members in Git |
| --- | --- | --- | --- |
| SalesTeam | Read | `/Tables/dbo/orders` | none (the analyst, added by email, isn't stored) |
| DefaultReader | Read | `*` (everything) | everyone with the **ReadAll** item permission |

So a deployment pipeline can carry the role **definition** to another workspace, but explicit members have to be added again there. Members added through item permissions (virtual members, such as ReadAll) do travel.

## The two SQL endpoint access modes

| | Delegated identity (default) | User's identity |
| --- | --- | --- |
| Identity OneLake sees | The item owner | The signed-in user |
| Table access | SQL `GRANT` / `REVOKE` | OneLake security roles (SQL GRANT on tables is ignored) |
| RLS / CLS | SQL security policy, column GRANT | Defined in the OneLake role |
| Dynamic data masking | Supported | Not supported |
| Views, procedures, functions | SQL GRANT | SQL GRANT |

Source: [OneLake security for SQL analytics endpoints](https://learn.microsoft.com/fabric/onelake/security/sql-analytics-endpoint-onelake-security)

## Break-it tests

| # | Change | Result | Lesson |
| --- | --- | --- | --- |
| 1 | Gave the analyst **ReadAll** on LH_Sales | `hr_salaries` appeared in the explorer; it disappeared again after ReadAll was removed | ReadAll makes the user a virtual member of **DefaultReader** (Path `*`), and roles are grant only, so they see everything |
| 2 | Added the analyst as workspace **Contributor** | Saw `hr_salaries` with data and could open **Files** | OneLake security roles don't restrict Admin, Member or Contributor |
| 2b | Removed the Contributor role | `hr_salaries` still showed for a while, then was gone (orders only, Files ✕) after closing every tab and signing in again | Removed permissions can take **up to 2 hours** for a signed-in user; it wasn't a setup mistake |

Not done: RLS inside the OneLake role, and deleting the role.

## Exam takeaways

- "One team sees one folder or table in a lakehouse" → **OneLake security role** (Read, selected data).
- Restricted user still sees everything → check **DefaultReader** (ReadAll) and workspace roles first.
- OneLake roles are **grant only**; access is the union of your roles.
- "Spark and the SQL endpoint return different data for the same user" → the endpoint is in **delegated** mode.
- Masking (S2) needs delegated mode; OneLake RLS/CLS needs user's identity mode.
- Warehouse rows → T-SQL RLS ([S1](S1-row-level-security.md)); warehouse columns → CLS and masking ([S2](S2-column-security-and-masking.md)); lakehouse tables and folders → OneLake security (this lab).
