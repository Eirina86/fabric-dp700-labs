# Microsoft Fabric DP-700 labs

Hands-on labs for the **DP-700: Microsoft Fabric Data Engineer Associate** exam, built in my own Fabric workspace and version-controlled with **Fabric Git integration**.

Everything in the [`fabric`](fabric) folder is committed straight from the workspace by Fabric: notebooks are stored as code (`notebook-content.py`) and Lakehouses as definitions. The data itself stays in OneLake.

## How it's set up

- Fabric trial capacity (UK South), workspace **DP700-Labs**
- GitHub sync enabled through the Fabric admin portal tenant settings, using a dedicated Fabric Administrator account (least privilege)
- Workspace connected to this repo with a fine-grained token scoped to this repository only (Contents: read and write)
- After each lab: **Source control → Commit** from the workspace
  

## Lab log

| # | Lab | What I built | Status |
|---|-----|--------------|--------|
| 01 | Analyse data with Apache Spark | Loaded three years of sales CSVs with an explicit schema, added Year/Month columns, saved partitioned Parquet, queried with Spark SQL | ✅ Done |
| 02 | Ingest data with a pipeline | Copy data, Delete data, Notebook activity, base parameters | ✅ Done |
| 03 | Use Delta tables in Apache Spark | Managed & external tables, table versioning/time travel, Spark SQL queries, Structured Streaming into a Delta table | ✅ Done |
| 04 | Create and use Dataflows (Gen2) | Power Query transformations, custom column, lakehouse destination (Append), dataflow activity in a pipeline | ✅ Done |
| 05 | Medallion architecture in a lakehouse | Bronze CSV ingest, silver Delta table with data quality fixes, gold star schema (fact + 3 dimensions) via MERGE upserts, Sales_Gold semantic model with relationships | ✅ Done |
| 06 | Get started with Real-Time Intelligence | Eventstream ingesting live stock data into an Eventhouse (KQL database), KQL queries, real-time dashboard, Activator alert rule | ✅ Done |
| 07 | Work with data in a Microsoft Fabric eventhouse | Bike Rental sample (Eventstream → Eventhouse/KQL database), KQL queries (where, project, summarize, bin), T-SQL against a KQL database, real-time dashboard | ✅ Done |
| 08 | Ingest real-time data with Eventstream | Eventstream from bicycle sample data, Eventhouse destinations (raw + aggregated), Group by transform (Sum of No_Bikes by Street, 5-second tumbling window), KQL queries on the transformed table | ✅ Done |
| 09 | Analyze data in a data warehouse | Fabric Warehouse with T-SQL CREATE TABLE/INSERT, star schema (FactSalesOrder + 3 dimensions) via script, aggregation query with joins, vSalesByRegion view, no-code visual query | ✅ Done |

---

## Scenario labs (exam-style)

The second set of labs is built around exam-style scenarios. Each lab builds a requirement, then deliberately breaks it and fixes it. They live in workspace **DP700-Dev**, which is connected to the [`DP700_Scenario_Labs`](https://github.com/Eirina86/fabric-dp700-labs/tree/DP700_Scenario_Labs) branch (folder `scenario-labs`). A full write-up of each one is in [`lab-notes`](https://github.com/Eirina86/fabric-dp700-labs/tree/DP700_Scenario_Labs/lab-notes).

| # | Scenario | What I built | Key finding | Write-up |
|---|----------|--------------|-------------|----------|
| S1 | Analyst sees one region only | Row-level security on `WH_Sales.dbo.FactSales`: a user-to-region mapping table, a schema-bound predicate function using `SUSER_SNAME()`, and a security policy | Fabric Warehouse supports **FILTER predicates only** (no block predicates); RLS also filters the workspace Admin; a missing mapping returns 0 rows with no error | [S1 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S1-row-level-security.md) |
| S2 | HR columns hidden | Column-level security (GRANT on named columns) plus dynamic data masking (`email()`, `partial()`) and UNMASK on `WH_Sales.dbo.DimCustomer`, tested with a separate Entra user | Masks still apply to a workspace **Viewer**; filters see the real value (masking isn't security); DENY beats GRANT; re-masking a column silently replaces the mask | [S2 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S2-column-security-and-masking.md) |
| S3 | Lakehouse table for one team | OneLake security role `SalesTeam` (Read on `dbo.orders` only) on `LH_Sales`, Read-only item share, SQL endpoint switched to user's identity mode | Delegated SQL endpoints ignore OneLake roles (Msg 373); DefaultReader grants everything to ReadAll users; roles reach Git only after enabling OneLake Security tracking, and members added by email aren't stored | [S3 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S3-onelake-security.md) |
| S4 | Contractor runs one notebook, nothing more | `NB_Contractor_Report` shared with **Run** only (Read + Execute) to a specific person, no workspace role, data access from the S3 OneLake role | Viewer **can't run** notebooks; Contributor can run but also deletes any item; Execute gives no data access (403 from OneLake on `hr_salaries`); two open Spark sessions on a trial capacity hit HTTP 430 | [S4 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S4-least-privilege-notebook.md) |

### 🔹 S1 – Analyst sees one region only (row-level security)

**Scenario:** regional managers must see only their own region's rows in `WH_Sales.dbo.FactSales`, in every query, report and tool, with no separate view per region.

**What I built**

| Part | Name | Job |
|------|------|-----|
| Mapping table | `dbo.UserRegion` | Which user may see which region |
| Schema | `Security` | Keeps the security objects apart |
| Predicate function | `Security.fn_RegionPredicate` | Returns 1 for rows the current user may see (`SUSER_SNAME()`) |
| Security policy | `Security.RegionFilter` | Attaches the function to `FactSales` as a filter |

**What I tested**

| Mapping rows for the user | Rows returned |
|---------------------------|---------------|
| West | 101, 103 |
| East | 102, 105 |
| East + North | 102, 104, 105 |
| none | 0 rows, no error |

**What broke, and why**

| Test | Error / result | Lesson |
|------|----------------|--------|
| `USER_NAME()` | Msg 102: incorrect syntax | Use `SUSER_SNAME()` in Fabric Warehouse |
| `DROP FUNCTION` while the policy exists | Msg 3729: referenced by 'RegionFilter' | SCHEMABINDING protects it: drop the policy first |
| `ADD BLOCK PREDICATE` | Msg 15869: not supported | Fabric Warehouse supports **FILTER predicates only** |
| Delete the user's mapping row | 0 rows, no error | RLS filters silently; it isn't a permission error |
| Re-run `CREATE TABLE` | Msg 2714: already exists | Use `DROP … IF EXISTS` in repeatable scripts |

Full SQL and reset script: [S1 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S1-row-level-security.md)

### 🔹 S2 – HR columns hidden (column-level security + dynamic data masking)

**Scenario:** analysts must not see customers' Email at all, card numbers show only the last 4 digits except to Finance, and teams allowed to see emails see them masked.

**What I built**

| Part | Where | Job |
|------|-------|-----|
| Column-level security | `GRANT SELECT` on named columns | Analyst can't read Email or CardNumber |
| Mask on CardNumber | `partial(0,"XXXX-XXXX-XXXX-",4)` | Shows only the last 4 digits |
| Mask on Email | `email()` | Shows `aXXX@XXXX.com` |
| UNMASK permission | `GRANT UNMASK` | Finance sees real values |

Tested with a separate Entra ID user who had the warehouse item shared with them, not a workspace role.

**What I tested**

| Who | Sees masked data? |
|-----|-------------------|
| Workspace Admin, Member, Contributor | No, real values |
| Workspace Viewer | Yes, masked |
| Shared item, no workspace role | Yes, masked |
| Anyone with UNMASK | No, real values |

**What broke, and why**

| Test | Error / result | Lesson |
|------|----------------|--------|
| `SELECT *` with SELECT on 3 columns | SELECT denied on column Email | CLS blocks the whole query, not just the column |
| `WHERE CardNumber LIKE '4111%'` while masked | Returns the customer | Filters see real values, so masking isn't a security boundary |
| `DENY` after `GRANT` on Email | `SELECT *` fails again | DENY always wins |
| Re-run `ADD MASKED … default()` | No error, mask replaced | Mask changes need review in Git |
| Analyst made workspace Viewer | Open query tab: "Can't find warehouse object" | A role change refreshes the warehouse; open a new tab |

Full SQL and results: [S2 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S2-column-security-and-masking.md)

### 🔹 S3 – Lakehouse table for one team (OneLake security)

**Scenario:** the sales team must see only the `orders` table in `LH_Sales`, never `hr_salaries`, in the lakehouse explorer, Spark and SQL.

**What I built**

| Part | Name | Job |
|------|------|-----|
| Sensitive table | `hr_salaries` | Data the analyst must never see |
| Item share | LH_Sales → analyst, Read only | Connect, with no data yet |
| OneLake security role | `SalesTeam` (Read, `dbo.orders`) | Data access to one table |
| SQL endpoint access mode | User's identity | SQL follows the OneLake role |

**What I tested**

| Where the analyst looked | orders | hr_salaries |
|--------------------------|--------|-------------|
| Lakehouse explorer | Visible | Hidden |
| SQL endpoint, delegated mode (default) | SELECT denied | SELECT denied |
| SQL endpoint, user's identity mode | 3 rows | SELECT denied |

**What broke, and why**

| Hit | Cause | Lesson |
|-----|-------|--------|
| Msg 373 on `orders` through SQL | New endpoints start in delegated mode (owner identity, SQL permissions only) | Switch to user's identity mode |
| Manage OneLake security greyed out | Working as the analyst | Only Admin or Member can manage roles |
| SalesTeam missing from Git | `DataAccessRoles: Disabled` in `alm.settings.json` | Enable Lakehouse settings → Track lakehouse objects in Fabric ALM → OneLake Security |
| Role in Git but no members | `data-access-roles.json` stores paths and permissions only | Members added by email must be re-added after deployment |

Full steps and results: [S3 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S3-onelake-security.md)

### 🔹 S4 – Contractor runs one notebook, nothing more (least privilege)

**Scenario:** a contractor must run one report notebook every week, but must not edit, share or delete it, or see anything else in the workspace.

**What I built**

| Part | Name | Job |
|------|------|-----|
| Notebook | `NB_Contractor_Report` | Totals `LH_Sales.orders` by store |
| Item share | Specific people → contractor, **Run** only | Read + Execute on one item |
| Data access | OneLake role `SalesTeam` (from S3) | Reads `orders` only |
| Workspace role | none | Sees no other item |

**What I tested**

| Access | Run | Edit | Delete other items | Sees whole workspace |
|--------|-----|------|--------------------|----------------------|
| Share with Run (link) | ✅ | ❌ read-only editor | ❌ | ❌ |
| Workspace Viewer | ❌ greyed out | ❌ | ❌ | ✅ |
| Workspace Contributor | ✅ | ✅ | ✅ | ✅ |

**What broke, and why**

| Hit | Cause | Lesson |
|-----|-------|--------|
| 403 Forbidden on `hr_salaries` from the contractor's run | The notebook runs as the contractor, and OneLake allows `orders` only | Execute on a notebook isn't data access |
| `PowerBINotAuthorizedException` | Opened the address-bar URL | Use **Share → Copy link** |
| HTTP 430 TooManyRequestsForCapacity | My session and the contractor's were both open on the trial capacity | Stop idle sessions or cancel them in the Monitoring hub |

Full steps and results: [S4 notes](https://github.com/Eirina86/fabric-dp700-labs/blob/DP700_Scenario_Labs/lab-notes/S4-least-privilege-notebook.md)

---

## Problems solved

---

### 🔹 Lab 01 – Analyse data with Apache Spark

**CSV with no header row:** `header=true` turned the first order into column names and broke `display()`. Fixed with `header=false` and a defined schema.

**NameError in the lab script:** the partitioning step referenced `orders_df`, which was never created. Fixed by using `transformed_df`.

**GitHub option greyed out in Fabric:** GitHub sync is off by default at tenant level. Assigned the Fabric Administrator role and enabled the Git integration tenant settings.

---

### 🔹 Lab 02 – Ingest data with a pipeline

#### Alternating NULL rows after pipeline ingestion

**Symptom:** The `sales` table showed every second row as NULL, with a lone `"` in `SalesOrderNumber`. The copied `Files/new_data/sales.csv` had a `"` on its own line after every record.

**Cause:** The lab instructs setting the Copy data source **Row delimiter** to **Line feed (\n)**, but the source CSV uses Windows line endings (`\r\n`). Splitting on `\n` only left a stray `\r` at the end of each row's last column. On write, the value was quoted with the `\r` inside it, so Spark read each record as two rows.

**Fix:** Copy data → Source → File format settings → **Row delimiter: Default (\r, \n, or \r\n)**. Deleted the bad tables and re-ran the pipeline. Verified with **Preview data** before loading.

**Lesson:** Always preview ingested files before trusting the table. Row/column delimiter, quote character and header settings in the Copy activity directly affect data quality downstream.

---

#### Duplicate rows after re-running the notebook

**Symptom:** `sales` had 65,436 rows; `new_sales` had 32,718.

**Cause:** The notebook writes with `.mode("append")`, so each run added the full dataset again.

**Fix:** `DELETE FROM dbo.sales` in Spark SQL, re-ran once, verified counts via the SQL analytics endpoint.

**Lesson:** Use `overwrite` or `MERGE` for re-runnable loads.

---

#### Spark capacity error 430 (TooManyRequestsForCapacity)

**Cause:** A notebook and a Spark SQL query each held a Spark session on the trial capacity.

**Fix:** Stopped idle sessions / cancelled in Monitor hub; used the SQL analytics endpoint (no Spark) for read-only checks.

---

### 🔹 Lab 03 – Use Delta tables in Apache Spark

#### TABLE_OR_VIEW_NOT_FOUND

**Cause:** Lab code uses example names (`dp_workspace.delta_lakehouse.dbo.products_table`) that don't match my workspace and lakehouse.

**Fix:** Used just the table name, since the notebook's default lakehouse is attached.

**Lesson:** Lab text and screenshots use different example names; always substitute your own.

---

### 🔹 Lab 04 – Create and use Dataflows (Gen2)

#### Default destination couldn't be edited

**Observation:** Creating the dataflow from the lakehouse added a default destination (Replace, auto mapping). It can only be viewed, not edited, and it greys out *Add data destination* because a query can only have one destination.

**Fix:** Removed the default destination (✕) and re-added Lab04_Lakehouse with **Append**, as the lab instructs.

---

#### Duplicate rows from Append

**Symptom:** `orders` had 1,084 rows but only 542 unique (SalesOrderID + LineItem).

**Cause:** The dataflow ran twice (Save & run, then the pipeline), and Append added the full dataset each time.

**Check:** `COUNT(*)` vs `COUNT(DISTINCT CONCAT(SalesOrderID, '-', LineItem))` on the SQL analytics endpoint.

**Lesson:** Append keeps adding; Replace overwrites. Same trade-off as Spark `append` vs `overwrite`.

---

### 🔹 Lab 05 – Medallion architecture

#### DoesNotExistException: Artifact not found `DP700-Labs`.`sales`

**Cause:** Lab code uses `sales.dbo.sales_silver`, where `sales` is the lab's lakehouse name.

**Fix:** Replaced `sales.dbo.` with `dbo.` throughout, since the notebook's default lakehouse is attached.

---

#### "New SQL query" missing

**Cause:** The lakehouse view only offers *New Spark SQL query*.

**Fix:** Switched the top-right dropdown to **SQL analytics endpoint**.

---

### 🔹 Lab 08 – Ingest real-time data with Eventstream

#### "No input source is configured" on publish
**Cause:** Components were added but not linked; dotted lines on the canvas mean "not connected", and an empty placeholder operator was left behind.
**Fix:** Removed the placeholder and used the **⊕ (Append a component)** button on the stream, which adds the destination already connected.

#### `Failed to resolve scalar expression named 'Street'`

**Cause:** The Group by operator was published without a value in *Group aggregations by*, so the destination table was created with only `SUM_No_Bikes` and `Window_End_Time`. Fixing the operator later doesn't add columns to an existing table.

**Fix:** Set *Group aggregations by* = `Street`, deleted the old destination, re-added it with a new table (`bikes-by-street-v3`), republished, and checked the schema with `| getschema`.

**Lesson:** In an Eventstream Group by, the grouping fields become output columns, so set them before the first publish.


## Skills

PySpark · Delta Lake · time travel · Structured Streaming · Fabric Lakehouse · Spark SQL · partitioning · Data pipelines · SQL analytics endpoint · Fabric Git integration · tenant settings · least-privilege access · row-level security (RLS) · T-SQL security policies · column-level security (CLS) · dynamic data masking · Entra ID users · OneLake security roles · SQL endpoint access modes · item sharing and notebook permissions · Spark capacity troubleshooting
