# 0006: The documents stay in the template

**Status:** accepted and implemented on 2026-12-28. Amends decision record
[0002](0002-docs-structure.md), D4.

## Context

A project made from the template got a copy of `docs/spec/`, `docs/guide/`
and `docs/decisions/`, with its own names. Nothing kept such a copy up to
date: a rule changed in the template stayed as it was in every project, and
the same rule ID could mean different things in two repositories. The rules
are the same for all projects, and the template publishes them on its site.

## Decision

- `adopt-template.py` removes `docs/spec/`, `docs/guide/` and
  `docs/decisions/`. The project keeps `CONVENTION.md`
  ([0003](0003-convention-summary.md)).
- The links to these documents, in the project's files and in the
  navigation of its site, lead to the template's published pages.
- The same holds for an existing project that migrates: it takes its files
  from an adopted copy.
- What concerns one project alone (rules it changes, tool versions, the
  register of submodules) goes on a page of its own.
- A project numbers its decision records from 0001.

REPO-9 replaces REPO-8, which allowed no name of the template in an adopted
project.

## Consequences

- A project always reads the current rules, which can be newer than the
  files it took over.
- Rule IDs and their anchors are never renumbered, so links to rules stay
  valid. A page of the guide that is renamed or removed breaks links in the
  projects.
- Paths such as `docs/spec/layout.md` in comments and messages of a project
  mean the template's files.
- `check-docs.py` no longer checks the rule IDs that a project cites.
- Projects made before this decision keep their copies until they remove
  them.

## Rejected options

| Option | Reason |
| --- | --- |
| Keep the copies | They go stale, and rules of the same ID diverge |
| An option of the script that keeps them | Two forms of a project to describe and to test, for a case a page of the project's own covers |
| Rewrite the paths in comments to addresses as well | About 70 places; the lines get too long, and the path is as easy to find |
