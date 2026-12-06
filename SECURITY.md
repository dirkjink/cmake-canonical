# Security policy

## Supported versions

There is no release yet. Security fixes go into `main`. From the first
release on, only the latest release receives fixes.

## Reporting a vulnerability

Please do **not** report vulnerabilities as public issues. Report them
privately through
[GitHub Security Advisories](https://github.com/dirkjink/cmake-canonical/security/advisories/new).

Helpful details:

- a description of the vulnerability and its impact
- the affected version or commit
- steps to reproduce, or a proof of concept if there is one

You will get an acknowledgment within a few days. Please allow reasonable
time for a fix before you disclose the vulnerability.

## Measures in place

- **The code is analyzed statically.** The CodeQL workflow
  (`.github/workflows/codeql.yml`) analyzes the C++ code and the workflow
  definitions on every change and weekly. Results are listed under
  Security → Code scanning.
- **Dependencies stay current.** Dependabot proposes updates of the vcpkg
  registry baseline, the SHA-pinned actions and the hash-pinned Python tools
  (`.github/dependabot.yml`).
- **The build is reproducible.** The same commit with the same compiler gives
  byte-identical artifacts, wherever the source is checked out. The Build
  workflow checks this on every change.
- **The repository setup is assessed publicly.** The OpenSSF Scorecard badge
  in the README links to the current result per check. It is an indicator,
  not a grade: some checks assume several maintainers and required reviews
  and score low for a single maintainer. Deductions accepted on purpose are
  explained where the decision is made, see the comment on `repo_token` in
  `.github/workflows/scorecard.yml`.
