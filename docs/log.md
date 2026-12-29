# Work log

Append-only. Newest entries at the bottom.

---

## [2026-12-23] setup | docs/ wiki scaffolded

- Categories: concepts - architecture - subsystems - decisions - reference - operations - history
- Baseline commit: `9f2e033`
- Created: `docs/{CLAUDE,index,log}.md`, `raw/`, 4 `.claude/commands/docs-*`,
  and `.claude/scripts/docs-lint.py`

- Started in **grow** mode: pages are added as labs touch new areas
- Written from the code: `docs/subsystems/wh-sales-security.md` (scenario-labs/WH_Sales.Warehouse)
  and `docs/operations/git-integration.md` (branch and folder layout)

## [2026-12-24] update | S2 column-level security and masking

- Extended `docs/subsystems/wh-sales-security.md` with CLS, masking and the analyst test user (7 new traps)
- Added `lab-notes/S2-column-security-and-masking.md` and the S2 README section

## [2026-12-28] update | S3 OneLake security

- New page `docs/subsystems/lh-sales-onelake-security.md` (6 traps): role not tracked in Git, DefaultReader, SQL endpoint access modes
- Added `lab-notes/S3-onelake-security.md` (build and tests; break-it results to follow) and the S3 README section
- Enabled OneLake Security tracking; roles now in `data-access-roles.json` (members by email not stored)

## [2026-12-29] update | S4 least-privilege notebook, S3 break results

- New page `docs/subsystems/nb-contractor-report-sharing.md` (5 traps): permissions not in Git, Execute isn't data access, share link vs URL, org-wide links, HTTP 430
- Added 2 traps to `docs/subsystems/lh-sales-onelake-security.md`: 2-hour revocation delay, notebooks run as the user
- Added `lab-notes/S4-least-privilege-notebook.md` and the S4 README section; filled in the S3 break-it results
