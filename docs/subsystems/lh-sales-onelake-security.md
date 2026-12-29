---
title: LH_Sales lakehouse and its OneLake security
type: subsystem
created: 2026-12-28
updated: 2026-12-29
sources:
  - code: scenario-labs/LH_Sales.Lakehouse/alm.settings.json
  - code: scenario-labs/LH_Sales.Lakehouse/data-access-roles.json
  - code: scenario-labs/LH_Sales.Lakehouse/lakehouse.metadata.json
  - code: scenario-labs/NB_Setup_Orders.Notebook/notebook-content.py
  - code: lab-notes/S3-onelake-security.md
verified_at: 55b022a
---

# LH_Sales lakehouse and its OneLake security

`LH_Sales` is the lakehouse in workspace **DP700-Dev**. The setup notebook writes two managed
Delta tables into it: `orders` (sales, with a `ModifiedDate` watermark column) and
`hr_salaries` (sensitive)
(`scenario-labs/NB_Setup_Orders.Notebook/notebook-content.py:49`).

## OneLake security (lab S3)

- Role **SalesTeam** grants Read on `dbo.orders` only. The analyst test user is its only member
  and has the item shared with **Read only**.
- The lakehouse's SQL analytics endpoint was switched to **user's identity** access mode, so SQL
  queries follow the same role. Results are in `lab-notes/S3-onelake-security.md`.
- Role definitions are tracked in `scenario-labs/LH_Sales.Lakehouse/data-access-roles.json`
  since OneLake Security tracking was enabled. The SQL endpoint's access mode isn't stored in
  this repository.

> ⚠️ OneLake security roles are only in Git when **Lakehouse settings → Track lakehouse objects
> in Fabric ALM → OneLake Security** is ticked. It's off by default; now `DataAccessRoles` is
> `Enabled` (`scenario-labs/LH_Sales.Lakehouse/alm.settings.json:6`) and the roles are in
> `scenario-labs/LH_Sales.Lakehouse/data-access-roles.json:1`.

> ⚠️ Git stores a role's paths and permissions, but **not members added by email**: SalesTeam's
> `members` list is empty (`scenario-labs/LH_Sales.Lakehouse/data-access-roles.json:25`). After a
> deployment, add the people again in the target workspace.

> ⚠️ The **DefaultReader** role grants all data (`Path: *`) to anyone with ReadAll
> (`scenario-labs/LH_Sales.Lakehouse/data-access-roles.json:44`). Sharing with "Read all
> Apache Spark…" ticked puts the user in it, and no other role can take that away (roles are
> grant only).

> ⚠️ A new SQL analytics endpoint starts in **delegated identity** mode: it uses the owner's
> identity and SQL permissions only, so a OneLake role gives no SQL access (Msg 373 on
> `dbo.orders`). Switch to user's identity mode under Security → View data access mode.

> ⚠️ Switching access mode briefly makes **every SQL analytics endpoint in the workspace**
> unavailable, cancels running queries, and deletes the endpoint's SQL roles and inline
> functions. Open a new query tab afterwards.

> ⚠️ In user's identity mode, SQL `GRANT` on tables is ignored and dynamic data masking isn't
> supported. Masking (lab S2) needs delegated mode.

> ⚠️ OneLake security doesn't restrict workspace Admin, Member or Contributor, and only Admin or
> Member can manage roles. Test with the analyst account in a private window.

> ⚠️ Removing ReadAll or a workspace role can take **up to 2 hours** to reach a user who is
> signed in: after the Contributor role was removed, `hr_salaries` still showed until the analyst
> closed every tab and signed in again (`lab-notes/S3-onelake-security.md`, break 2b).

> ⚠️ Running a notebook doesn't bypass these roles. `NB_Contractor_Report` reads this lakehouse
> as the person running it, so the contractor got a 403 on `hr_salaries` (see
> [[nb-contractor-report-sharing]]).

## Related

- [[wh-sales-security]] -- RLS, CLS and masking in the warehouse
- [[git-integration]] -- what the workspace commits to which branch
