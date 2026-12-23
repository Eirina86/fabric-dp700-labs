---
title: WH_Sales warehouse and its row-level security
type: subsystem
created: 2026-12-23
updated: 2026-12-23
sources:
  - code: scenario-labs/WH_Sales.Warehouse/dbo/Tables/FactSales.sql
  - code: scenario-labs/WH_Sales.Warehouse/dbo/Tables/DimCustomer.sql
  - code: scenario-labs/WH_Sales.Warehouse/dbo/Tables/UserRegion.sql
  - code: scenario-labs/WH_Sales.Warehouse/Security/Security.sql
  - code: scenario-labs/WH_Sales.Warehouse/Security/Functions/fn_RegionPredicate.sql
  - code: scenario-labs/WH_Sales.Warehouse/Security/Security/RegionFilter.sql
  - code: lab-notes/S1-row-level-security.md
verified_at: 9f2e033
---

# WH_Sales warehouse and its row-level security

`WH_Sales` is the Fabric Warehouse in workspace **DP700-Dev**, used by the scenario labs.
Fabric Git integration commits it as a SQL database project
(`scenario-labs/WH_Sales.Warehouse/WH_Sales.sqlproj`), with one `.sql` file per object.
Git holds the object **definitions** only, never the rows.

## Tables

| Table | Purpose | Used by |
|---|---|---|
| `dbo.FactSales` | 5 sample sales with a `Region` column (`scenario-labs/WH_Sales.Warehouse/dbo/Tables/FactSales.sql:1`) | S1 RLS, later S14 / S25 |
| `dbo.DimCustomer` | 4 customers with `Email` and `CardNumber` (`scenario-labs/WH_Sales.Warehouse/dbo/Tables/DimCustomer.sql:1`) | S2 CLS and masking |
| `dbo.UserRegion` | User-to-region mapping for RLS (`scenario-labs/WH_Sales.Warehouse/dbo/Tables/UserRegion.sql:1`) | S1 |

The sample rows are inserted by the Lab 0 script; they are not in the repository.

## Row-level security (lab S1)

- `Security.fn_RegionPredicate` is an inline table-valued function with `SCHEMABINDING`.
  It returns a row when the row's region is mapped to the caller in `dbo.UserRegion`,
  matching on `SUSER_SNAME()`
  (`scenario-labs/WH_Sales.Warehouse/Security/Functions/fn_RegionPredicate.sql:1`).
- `Security.RegionFilter` attaches it to `dbo.FactSales` as a FILTER predicate
  (`scenario-labs/WH_Sales.Warehouse/Security/Security/RegionFilter.sql:1`).
- Access is data, not code: granting a region is an INSERT into `dbo.UserRegion`, and one
  user may hold several regions.
- Tested results and every error hit are in `lab-notes/S1-row-level-security.md`.

> ⚠️ The committed policy is `WITH (STATE = OFF)`
> (`scenario-labs/WH_Sales.Warehouse/Security/Security/RegionFilter.sql:3`). It was switched
> off after S1 so that later labs see every FactSales row. Turn it on to demonstrate RLS,
> and expect queries on FactSales to return only your mapped regions while it is on.

> ⚠️ Use `SUSER_SNAME()`, not `USER_NAME()`. In Fabric Warehouse `USER_NAME()` fails with
> "Msg 102: Incorrect syntax near ')'".

> ⚠️ Fabric Warehouse supports FILTER predicates only. `ADD BLOCK PREDICATE` fails with
> Msg 15869, so RLS here can hide rows but cannot stop writes to another region.

> ⚠️ Drop in this order: security policy, then function, then schema and mapping table.
> `SCHEMABINDING` makes `DROP FUNCTION` fail with Msg 3729 while the policy references it.

> ⚠️ RLS filters the workspace Admin too (tested 22 Dec 2026). A user with no row in
> `dbo.UserRegion` gets **0 rows and no error**, so an empty result points at the mapping,
> not at permissions.

> ⚠️ The mapping is matched on the exact sign-in name. A typo or trailing space in
> `UserEmail` hides every row for that user.

> ⚠️ `CREATE SCHEMA` and `CREATE FUNCTION` must each run as their own batch in the Fabric
> query editor. Select just that block before clicking Run.

## Related

- [[git-integration]] -- how this workspace is connected to GitHub
