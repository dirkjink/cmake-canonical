# Using this template

cmake-canonical is a GitHub template repository: a new project starts from
a copy of it, with CI, documentation, security checks and conventions in
place, and one script gives the copy its own names. This page is removed
from the copy by that script. An existing project takes over the layout and
the infrastructure instead: [MIGRATION.md](MIGRATION.md).

## Starting a project

1. **Create the repository from the template**, on GitHub with *Use this
   template*, or:

   ```sh
   gh repo create <owner>/<repo> --template dirkjink/cmake-canonical --public --clone
   cd <repo>
   ```

2. **Give it its names.** One package name sets the library (`lib<name>`),
   its namespace and exported target (`<name>`, `<name>::<name>`), the
   program (`<name>`) and the macros (`LIB<NAME>_*`, `<NAME>_*`), as
   `libhello` and `hello` show:

   ```sh
   python3 .github/scripts/adopt-template.py --owner <owner> --repo <repo> \
     --name <name> --holder "<copyright holder>" --description "<one sentence>"
   ```

   The script rewrites every text file and renames every path (the
   repository and Pages URLs, the copyright line, the package names, the
   description), removes the template-only parts (this page, the check
   "Template adoption" in the Build workflow, the template sections of the
   README and the docs site) and itself. Nothing is committed. Rules for the
   names: the repository name is lowercase with digits and single `-`
   (vcpkg's rule for the manifest), the package name lowercase with digits
   and `_`, not starting with `lib`.

3. **Check and commit.**

   ```sh
   git status && git diff
   export VCPKG_ROOT=~/vcpkg          # docs/VCPKG.md, "Setup on a new machine"
   cmake --workflow --preset ci
   git add -A && git commit -m "Adopt the cmake-canonical template"
   git push
   ```

4. **Apply the repository settings** (needs `gh` with admin rights on the
   repository): merging (auto-merge, delete branches), a read-only Actions
   token, private vulnerability reporting, branch protection and the
   ruleset for `main` with the required check "Build", and GitHub Pages
   from the Docs workflow.

   ```sh
   .github/scripts/configure-repository.sh
   ```

   The script is safe to run again; it stays in the project.

5. **Check the first runs** of the Build, Docs, CodeQL and Scorecard
   workflows on `main`, and the docs site at
   `https://<owner>.github.io/<repo>/`. The README badges point to them.

## Replacing the example code

`lib<name>` and `<name>` are examples: keep the structure, replace the code.
The test-evidence page, the SBOM, the fuzz workflow and the API reference
find packages, tests and fuzz targets by convention; a few lists name the
packages and grow with each new one:

| Where | What to add for a new library package `libfoo` |
| --- | --- |
| `CMakeLists.txt` (top level) | `add_subdirectory(libfoo)` before its consumers; the SBOM reads this list |
| `CMakePresets.json` | `LIBFOO_BUILD_API_DOCS` in preset `docs`, `LIBFOO_FUZZING` in preset `fuzz` |
| `.github/workflows/docs.yml` | a `--filter 'libfoo/libfoo/'` for gcovr; copy `build/docs/libfoo/api/html` to `site/api/libfoo` |
| `mkdocs.yml`, `docs/index.md` | a link "API reference: libfoo" |
| `.github/workflows/build.yml` | the package in the job "Standalone against an installation", its library in the job "Reproducible" |
| README | the layout tree and *Usage* |

Inside the package, copy the pattern of `lib<name>`:
`<pkg>_add_unit_test()` and `<pkg>_add_fuzz_target()` in its
`CMakeLists.txt`, `cmake/<pkg>-api-docs.cmake` and `docs/<pkg>.dox` for the
API reference, `fuzz/regression_main.cpp` and `fuzz/corpus/` for fuzzing
(CONVENTION.md, sections 8 and 9). A program package follows `<name>`.

## Keeping up with the template

A project made from the template has no link back to it. Improvements to
the template reach a project by hand: compare the template's history
(`git log` on GitHub) with the project and take over what fits, as the
template itself was set up from an existing project.

## Changing the template

For changes to cmake-canonical itself, not to a project made from it:

- **Names follow one pattern.** Everything project-specific is spelled
  `dirkjink`, `cmake-canonical`, `libhello`/`LIBHELLO` or `hello`/`HELLO`,
  and the copyright line is `Copyright (c) 2026 dirkjink`; the adoption
  script replaces exactly these. A new file or setting that names the
  project uses the same spellings. Text that must survive the adoption
  avoids them: the greeting `Hello, <World>!` stays because it is
  capitalized.
- **Template-only parts are marked.** Lines between a line containing
  `template:begin` and one containing `template:end` are removed by the
  adoption, markers included; use the comment syntax of the file
  (`# template:begin`, `<!-- template:begin -->`). Blocks do not nest.
- **The Build workflow checks both.** Its job "Template adoption" runs the
  script with sample names, fails on any name left over, then builds and
  tests the result with preset `ci`. It is part of the required check
  "Build", so a change that breaks the adoption cannot be merged.
- **Repository settings** live in `.github/scripts/configure-repository.sh`:
  a setting changed by hand is also changed there, and the script is run
  once against this repository to check it is still a no-op.
