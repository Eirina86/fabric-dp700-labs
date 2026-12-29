# fabric-dp700-labs -- documentation

Hands-on Microsoft Fabric labs for the DP-700 exam, synced from Fabric workspaces with Git integration.

This directory is a wiki maintained by an LLM: linked markdown pages, nothing outside the
repository. The rules are in [`CLAUDE.md`](CLAUDE.md).

## Start here

1. [[git-integration]] -- which workspace syncs to which branch and folder
2. [[wh-sales-security]] -- WH_Sales warehouse security: RLS (S1), CLS and masking (S2)
3. [[lh-sales-onelake-security]] -- LH_Sales lakehouse: OneLake security roles and SQL endpoint access modes (S3)
4. [[nb-contractor-report-sharing]] -- running one notebook with least privilege: item share with Run, Viewer vs Contributor (S4)

More pages are added as each lab is worked on.

---

## concepts

<!-- TODO: pages under Domain and product concepts. Mostly survive code changes. `- [[page-name]] -- one line` -->

## architecture

<!-- TODO: pages under System structure, data model, main flows. `- [[page-name]] -- one line` -->

## subsystems

- [[wh-sales-security]] -- WH_Sales tables, RLS, CLS and masking, and their traps
- [[lh-sales-onelake-security]] -- LH_Sales tables, the SalesTeam role, DefaultReader and SQL endpoint access modes
- [[nb-contractor-report-sharing]] -- contractor notebook shared with Run only, and its traps

## decisions

<!-- TODO: pages under Why it was decided that way (ADRs, known defects). `- [[page-name]] -- one line` -->

## reference

<!-- TODO: pages under Schemas, APIs, env vars -- documents you look values up in. `- [[page-name]] -- one line` -->

## operations

- [[git-integration]] -- workspaces, branches, folders and the commit/update routine

## history

<!-- TODO: pages under Development history, lessons, migrated records. `- [[page-name]] -- one line` -->

---

## Using this wiki

```
/docs-sync     right after a deploy or release -- reads only what changed since verified_at
/docs-lint     integrity check (orphans, broken links, broken sources, stale, unverified)
/docs-query    ask the docs. If it is not there, the answer says so
/docs-status   commits not yet reflected, stale pages, recent work
```

Every page carries `verified_at`, the commit it was checked against. Change code, run
`/docs-sync`.
