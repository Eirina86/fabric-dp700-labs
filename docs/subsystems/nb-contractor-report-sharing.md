---
title: NB_Contractor_Report and least-privilege notebook sharing
type: subsystem
created: 2026-12-29
updated: 2026-12-29
sources:
  - code: scenario-labs/NB_Contractor_Report.Notebook/notebook-content.py
  - code: lab-notes/S4-least-privilege-notebook.md
verified_at: b527e48
---

# NB_Contractor_Report and least-privilege notebook sharing

`NB_Contractor_Report` is the report notebook a contractor runs in lab S4. It has one cell that
totals `orders` by store, with `LH_Sales` as its default lakehouse
(`scenario-labs/NB_Contractor_Report.Notebook/notebook-content.py:11`,
`scenario-labs/NB_Contractor_Report.Notebook/notebook-content.py:25`).

## Access design (lab S4)

- The contractor has **no workspace role**. The notebook is shared with **Specific people → Run**,
  which gives Read + Execute and opens the notebook in **Run only** mode.
- Data access comes separately from the OneLake role SalesTeam on LH_Sales
  ([[lh-sales-onelake-security]]), which allows `orders` only.
- Tested alternatives: workspace **Viewer** can't run it; **Contributor** can run it but can also
  delete any item. Results are in `lab-notes/S4-least-privilege-notebook.md`.

> ⚠️ Item permissions, share links and workspace roles are **not in Git**. This folder holds only
> the code and default lakehouse; after a deployment, share the notebook again.

> ⚠️ The notebook runs as **the person who runs it**. Execute on the notebook gives no data
> access: the contractor's `SELECT * FROM hr_salaries` failed with 403 Forbidden from
> `onelake.dfs.fabric.microsoft.com`, so check OneLake permissions, not notebook permissions.

> ⚠️ A user with item access only can't open the notebook from the address-bar URL
> (`PowerBINotAuthorizedException`), and notebooks don't show in **Shared with me**. Give them
> the link from **Share → Copy link**.

> ⚠️ The Share dialog can create an org-wide "People in your organization" link. Check
> **Manage permissions → Links** as well as **Direct access**, and delete stray links.

> ⚠️ A finished run keeps its Spark session until **Stop session** or the idle timeout. On the
> trial capacity a second session then fails with HTTP 430 TooManyRequestsForCapacity: stop
> idle sessions or cancel them in the Monitoring hub.

## Related

- [[lh-sales-onelake-security]] -- the data roles the notebook runs under
- [[git-integration]] -- what the workspace commits to which branch
