# S1 — Row-level security: analyst sees one region only

**Skill area:** Implement and manage an analytics solution → Configure security and governance
**Item:** Fabric Warehouse `WH_Sales` (workspace `DP700-Dev`)
**Date:** 22 Dec 2026

## Scenario

Regional managers must see only their own region's rows in `dbo.FactSales`. The rule has to apply to every query, report and tool automatically, with no separate view per region.

## Design

| Part | Name | Purpose |
| --- | --- | --- |
| Mapping table | `dbo.UserRegion` | Which user may see which region |
| Schema | `Security` | Keeps security objects separate |
| Predicate function | `Security.fn_RegionPredicate` | Returns 1 for rows the current user may see |
| Security policy | `Security.RegionFilter` | Attaches the function to `FactSales` as a filter |

Access is data-driven: granting or removing a region is an INSERT or DELETE in `UserRegion`, so no code changes are needed.

## Build

```sql
-- 1. Who am I? (USER_NAME() is not supported in Fabric Warehouse)
SELECT SUSER_SNAME() AS me;

-- 2. Mapping table
CREATE TABLE dbo.UserRegion (
    UserEmail VARCHAR(200),
    Region    VARCHAR(20)
);
INSERT INTO dbo.UserRegion VALUES ('<user@tenant>', 'West');

-- 3. Schema (run on its own)
CREATE SCHEMA Security;

-- 4. Predicate function (run on its own)
CREATE FUNCTION Security.fn_RegionPredicate(@Region AS VARCHAR(20))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS fn_result
    FROM dbo.UserRegion AS ur
    WHERE ur.Region = @Region
      AND ur.UserEmail = SUSER_SNAME();

-- 5. Security policy
CREATE SECURITY POLICY Security.RegionFilter
ADD FILTER PREDICATE Security.fn_RegionPredicate(Region)
ON dbo.FactSales
WITH (STATE = ON);
```

## Test results

| Mapping rows for the user | Rows returned from FactSales |
| --- | --- |
| West | 101, 103 |
| East | 102, 105 |
| East + North | 102, 104, 105 |
| none | 0 rows, **no error** |

**Finding:** RLS also filtered the **workspace Admin** who ran the queries.

## Break it: what went wrong and why

| Test | Result | Lesson |
| --- | --- | --- |
| Delete the user's mapping row | 0 rows, no error | RLS filters silently. A missing *permission* gives an error, but a missing *mapping* gives an empty result |
| `ALTER SECURITY POLICY … WITH (STATE = OFF)` | All 5 rows | The policy can be switched off and on without dropping it |
| `DROP FUNCTION` while the policy exists | Msg 3729: referenced by object 'RegionFilter' | SCHEMABINDING protects the function. Drop the policy first, then the function |
| `ADD BLOCK PREDICATE … AFTER INSERT` | Msg 15869: BLOCK PREDICATE is not supported | **Fabric Warehouse supports FILTER predicates only** |
| `USER_NAME()` | Msg 102: incorrect syntax | Use `SUSER_SNAME()` in Fabric Warehouse |
| Re-running `CREATE TABLE` | Msg 2714: object already exists | Use `DROP … IF EXISTS` / `CREATE OR ALTER` in repeatable scripts |

## Reset script

```sql
DROP SECURITY POLICY IF EXISTS Security.RegionFilter;
DROP FUNCTION IF EXISTS Security.fn_RegionPredicate;
DROP SCHEMA IF EXISTS Security;
DROP TABLE IF EXISTS dbo.UserRegion;
```

## Exam takeaways

- Rows filtered by who the user is → **RLS** (predicate function + security policy).
- Columns hidden → **CLS** (GRANT/DENY SELECT on columns), not RLS.
- Values partly shown → **dynamic data masking**.
- Least-privilege SQL access → share the warehouse item with read permission. RLS still applies.
- Git stores the function and policy **definitions**, never the data rows.
