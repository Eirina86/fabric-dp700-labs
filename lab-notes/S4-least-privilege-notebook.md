# S4 — Least privilege: a contractor runs one notebook, nothing more

**Skill area:** Implement and manage an analytics solution → Configure security and governance
**Item:** Notebook `NB_Contractor_Report` (workspace `DP700-Dev`, default lakehouse `LH_Sales`)
**Date:** 29 Dec 2026

## Scenario

A contractor must **run one report notebook** every week. They must not edit it, share it, delete it, or see any other item in the workspace. What's the lowest access that works?

## Decision

| Option | Run the notebook? | Edit or delete items? | Share? | Sees the whole workspace? | Verdict |
| --- | --- | --- | --- | --- | --- |
| Workspace **Viewer** | No (tested) | No | No | Yes | Can't do the job |
| Workspace **Contributor** | Yes | **Yes, any item** (tested) | Officially only with Reshare, but **Share** showed in the menu | Yes | Too much |
| Workspace **Member** / **Admin** | Yes | Yes | Yes | Yes | Far too much |
| **Share the notebook with Run** (Read + Execute) | Yes (tested) | No (tested) | No (tested) | **No, one item** | ✅ Least privilege |

Notebook modes follow the permissions: **Develop** = Read + Execute + Write, **Run only** = Read + Execute, **Edit** = Read + Write (can't run), **View** = Read.

## Build

| Part | Name | Job |
| --- | --- | --- |
| Notebook | `NB_Contractor_Report` | Totals orders by store from `LH_Sales.orders` |
| Item share | Specific people → analyst, **Run** only | Read + Execute on this one notebook |
| Data access | OneLake role `SalesTeam` (from [S3](S3-onelake-security.md)) | The contractor can read `orders` only |
| Workspace role | none | The contractor doesn't see any other item |

1. Created the notebook with `LH_Sales` as default lakehouse and one cell: `SELECT Store, COUNT(*) AS Orders, SUM(Amount) AS Total FROM orders GROUP BY Store`. Result: Kingston 2 / 133.0, Morden 1 / 19.5.
2. **Share** → analyst → **Run** only → **Send**. The dialog shows "Link sent!", and that also grants the permission; there's no Grant button.
3. Committed the notebook to Git before the break tests.

## Test results (analyst account, no workspace role)

| Check | Result |
| --- | --- |
| Find the notebook | Not in Workspaces (no role), not in **Shared with me** (that lists Power BI items only) |
| Open by the address-bar URL | ❌ `PowerBINotAuthorizedException` |
| Open by **Share → Copy link** | ✅ Opens |
| Mode button | **Run only**; **Share** greyed out |
| Run all | ✅ "executed … by Analyst_Irina", same totals |
| Type in a cell | ❌ "Cannot edit in read-only editor" |
| Edit tab | Only **Autosave** active; no Delete, no Share |
| Warnings shown | "You don't have permission to use or update the environment" (session uses the workspace default) and "Unable to fetch high concurrency sessions". Both expected |

**Manage permissions** on the notebook:

| Tab | Who | Permissions |
| --- | --- | --- |
| Links | analyst (Specific people link) | **Read, Execute** |
| Direct access | workspace Admin only | Read, Write, Reshare, Execute |

The analyst isn't under Direct access at all: their access comes only from the link. The gap between the two rows (**Write** and **Reshare**) is the least-privilege answer.

## Break-it tests

| # | Change | Result | Lesson |
| --- | --- | --- | --- |
| 1 | Added a cell `SELECT * FROM hr_salaries`; contractor ran all | Cell 1 ✅; cell 2 ❌ `AccessDeniedException … "Forbidden", 403, GET https://onelake.dfs.fabric.microsoft.com/<workspace-id>/<lakehouse-id>/Tables/dbo/hr_salaries/_delta_log … User is not authorized` | The notebook runs as the **person running it**. Execute on a notebook gives no data access; OneLake security still applies |
| 2 | Removed the links, added the analyst as workspace **Viewer** | Notebook opens and shows saved output; **Run all greyed out**. The analyst now sees every item in the workspace | Viewer can view execution output but can't execute |
| 3 | Changed the analyst to **Contributor** | Run all active; **Delete** available on other items; **Share** also showed in the **…** menu (not tried) | Contributor can write and delete every item, so it fails least privilege. Microsoft's role table says Contributors can share only with Reshare, so a visible Share option doesn't prove sharing would succeed; the safe answer is still not to give the role |

Clean up: removed the analyst from the workspace and shared the notebook again with **Specific people → Run** only.

## What went wrong, and why

| Hit | Cause | Lesson |
| --- | --- | --- |
| `PowerBINotAuthorizedException` opening the notebook | Pasted the address-bar URL instead of a share link | Use **Share → Copy link** for someone with item access only |
| Extra links on the Links tab: one **Read** only, one "People in your organization" **Read** | Earlier attempts in the Share dialog, including its org-wide default | Delete stray links; for least privilege choose **Specific people** |
| HTTP **430 TooManyRequestsForCapacity** | My own Spark session and the contractor's were both open on the trial capacity | A finished run keeps its session until **Stop session** or the idle timeout (20 min by default). Fix: stop sessions, cancel jobs in the **Monitoring hub**, retry later, or scale the SKU |
| Cancel in Monitor gave HTTP 400 | The session had already stopped | Check the **Status** column first; only In progress items can be cancelled |
| Notebook missing in the OneLake catalog | The catalog filter was **Type: Data items** | Notebooks aren't data items. Use Workspaces → the workspace's item list |

## What Git stores

`scenario-labs/NB_Contractor_Report.Notebook/notebook-content.py` holds the code and the default lakehouse. The share link, item permissions and workspace roles **aren't in Git**, so they have to be set again after a deployment.

## Exam takeaways

- "Run a notebook but not modify, share or delete it" → **share the item with Run (Execute)**, not a workspace role.
- **Viewer can't run** notebooks or pipelines. It's the classic distractor.
- **Contributor** can run, but also edits and deletes every item in the workspace.
- Running a notebook ≠ reading its data: a **403 Forbidden on an onelake.dfs path** means OneLake permissions, not notebook permissions.
- Audit item access in **Manage permissions**, on both the **Links** and **Direct access** tabs.
- **430 TooManyRequestsForCapacity** → too many Spark sessions on the capacity: stop idle sessions, cancel in the Monitoring hub, or scale up. **Workspace settings → Job management** shows running and queued jobs.
- Removing item permissions can take up to 2 hours for a signed-in user (seen in S3).

Sources: [Roles in workspaces](https://learn.microsoft.com/fabric/fundamentals/roles-workspaces), [Share items](https://learn.microsoft.com/fabric/fundamentals/share-items), [How to use notebooks](https://learn.microsoft.com/fabric/data-engineering/how-to-use-notebook).
