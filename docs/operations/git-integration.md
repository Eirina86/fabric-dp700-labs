---
title: Fabric Git integration for this repository
type: operation
created: 2026-12-23
updated: 2026-12-23
sources:
  - code: README.md
  - code: scenario-labs/Readme.md
  - code: scenario-labs/WH_Sales.Warehouse/.platform
verified_at: 9f2e033
---

# Fabric Git integration for this repository

Two Fabric workspaces sync to this one repository, each on its own branch.

| Workspace | Branch | Git folder | Contents |
|---|---|---|---|
| DP700-Labs | `main` | `fabric` | The 9 Microsoft lab exercises |
| DP700-Dev | `DP700_Scenario_Labs` | `scenario-labs` | Exam-style scenario labs S1-S29 |
| DP700-Test | (not connected) | -- | Gets content from DP700-Dev through a deployment pipeline (lab S22) |

Each Fabric item is a folder named `<name>.<Type>` with a `.platform` file holding its type,
display name and logical ID (`scenario-labs/WH_Sales.Warehouse/.platform:1`). Fabric wrote
`scenario-labs/Readme.md` itself when the folder was connected.

Write-ups live outside the synced folders: `lab-notes/` (one page per scenario lab) and the
"Scenario labs" section of `README.md`, which is kept the same on both branches.

## Routine

- In the workspace: **Source control -> Changes -> Commit** = workspace to Git.
- **Source control -> Updates -> Update all** = Git to workspace.
- On GitHub, switch the branch dropdown to `DP700_Scenario_Labs` to see the scenario labs.

> ⚠️ Do not merge `DP700_Scenario_Labs` into `main` (GitHub offers a "Compare & pull
> request" button for it). DP700-Labs syncs from `main`, so a merge would push the scenario
> items into that workspace.

> ⚠️ Never connect two workspaces to the same branch **and** folder. They overwrite each
> other's items.

> ⚠️ Keep non-Fabric files out of `scenario-labs/` and `fabric/`. Those folders are what
> Fabric syncs; notes go in `lab-notes/` or `docs/`.

> ⚠️ Fabric cannot create a repository or branch from the Git integration screen. Create it
> on GitHub first (a new repo needs at least a README), then connect.

> ⚠️ Git stores item definitions, never data. Warehouse rows and lakehouse tables are
> rebuilt from the setup scripts (see `lab-notes/`), not restored from Git.

## Related

- [[wh-sales-security]] -- the warehouse objects committed from DP700-Dev
