# Using this template

cmake-canonical is a GitHub template repository: a new project starts from
a copy of it, with CI, documentation, security checks and conventions in
place, and one script gives the copy its own names. This page is removed
from the copy by that script. An existing project takes over the layout and
the infrastructure instead: the [migration guide](migration.md). After the
start, the [maintenance guide](maintenance.md) applies.

## Starting a project {#starting}

1. **Create the repository from the template**, on GitHub with *Use this
   template*, or:

   ```sh
   gh repo create <owner>/<repo> --template dirkjink/cmake-canonical --public --clone
   cd <repo>
   ```

   The default branch has to be named `main`: the workflows, the
   repository settings, the links and the badges name it.
   `configure-repository.sh` (step 4) stops on any other name; how to
   rename the branch is in the
   [migration guide](migration.md#default-branch).

2. **Give it its names.** One package name sets the library (`lib<name>`),
   its namespace and exported target (`<name>`, `<name>::<name>`), the
   program (`<name>`) and the macros (`LIB<NAME>_*`, `<NAME>_*`), as
   `libhello` and `hello` show:

   ```sh
   python3 .github/scripts/adopt-template.py --owner <owner> --repo <repo> \
     --name <name> --holder "<copyright holder>" --description "<one sentence>"
   ```

   The project is under the MIT License unless you name another one:
   `--license <SPDX identifier> --license-file <file with its text>`, for
   example `--license Apache-2.0`. Replacing the template's copyright notice
   is [permitted](licensing.md#template-code).

   The script rewrites every text file and renames every path (the
   repository and Pages URLs, the copyright holder and the license, the package names, the
   description), removes the template-only parts (this page, the check
   "Template adoption" in the Build workflow, the template sections of the
   README and the docs site) and itself. It also removes the example of a
   nested workspace, `workspaces/greet/`, with its `add_subdirectory()`,
   its options in `CMakePresets.json` and its API reference link; pass
   `--keep-nested-example` to keep it as a starting point for a nested
   workspace of your own ([nested workspaces](nested-workspaces.md)). The
   policy file `CMakePresets.policy.json` and the layout checker stay
   either way; the checker's own tests (`check-layout-fixtures.cmake`,
   `.github/layout-fixtures/`) stay in the template. At the end it formats the C and C++ sources
   with the first clang-format 19 or newer on the `PATH`: a name of
   another length moves the continuation lines of wrapped declarations
   *(tested: with `widget`, `core/text.hpp` and `widget.cpp` were no
   longer formatted)*. Without one it warns; format the sources before
   the first commit then, or the format check fails. Nothing is
   committed. Rules for the names: the repository name is lowercase with digits and single `-`
   (vcpkg's rule for the manifest), the package name lowercase with digits
   and `_`, not starting with `lib`.

3. **Check and commit.**

   ```sh
   git status && git diff
   export VCPKG_ROOT=~/vcpkg          # docs/guide/vcpkg.md, "Setup on a new machine"
   cmake --workflow --preset ci
   git add -A && git commit -m "Adopt the cmake-canonical template"
   git push
   ```

4. **Apply the repository settings** (needs `gh` with admin rights on the
   repository): merging (auto-merge, delete branches), a read-only Actions
   token, private vulnerability reporting, Dependabot alerts and security
   updates, branch protection and the ruleset for `main` with the
   required checks "Build", "Build site" and "Build site (MkDocs)" and no
   bypass, and GitHub Pages from the Docs workflow.

   ```sh
   .github/scripts/configure-repository.sh
   ```

   The script is safe to run again; it stays in the project.

5. **Check the first runs** of the Build, Docs, CodeQL and Scorecard
   workflows on `main`, and the docs site at
   `https://<owner>.github.io/<repo>/`. The README badges point to them.

## Replacing the example code {#replacing}

`lib<name>` and `<name>` are examples: keep the structure, replace the code.
The CI jobs, the clang-tidy selection, the test-evidence page, the SBOM, the
coverage filters, the API reference copy and the fuzz workflow find
packages, nested workspaces, tests and fuzz targets through the layout
discovery (`.github/scripts/layout.cmake`): from the markers and the
`add_subdirectory()` lists, with no list of their own. Only a few places
name the packages and grow with each new one:

| Where | What to add for a new library package `libfoo` |
| --- | --- |
| `CMakeLists.txt` of its workspace | `add_subdirectory(libfoo)` before its consumers, `set(LIBFOO_BUILD_TESTS ON)` |
| `CMakePresets.json` of its workspace (and of the root, for a package of a nested workspace) | `LIBFOO_BUILD_API_DOCS` in preset `docs`, `libfoo_api_docs` in its build preset's targets, `LIBFOO_FUZZING` in preset `fuzz` |
| `vcpkg.json` of its workspace (and of the root, for a package of a nested workspace) | the ports it uses |
| `mkdocs.yml`, `docs/index.md` | a link "API reference: libfoo" |
| README | the layout tree |

`cmake -P .github/scripts/check-layout.cmake` reports what the layout rules
miss, such as a package that its workspace does not add.

Inside the package, copy the pattern of `lib<name>`:
`<pkg>_add_unit_test()` and `<pkg>_add_fuzz_target()` in its
`CMakeLists.txt`, `cmake/<pkg>-api-docs.cmake` and `docs/<pkg>.dox` for the
API reference, `fuzz/regression_main.cpp` and `fuzz/corpus/` for fuzzing
([CODE-36](../spec/code.md#code-36), [TEST-8](../spec/testing.md#test-8)). A program package follows `<name>`.

## Changing the template {#changing}

For changes to cmake-canonical itself, not to a project made from it:

- **Names follow one pattern.** Everything project-specific is spelled
  `dirkjink`, `cmake-canonical`, `libhello`/`LIBHELLO` or `hello`/`HELLO`,
  and the copyright holder is `2026 dirkjink`, in every file header too; the adoption
  script replaces exactly these. A new file or setting that names the
  project uses the same spellings. Text that must survive the adoption
  avoids them: the greeting `Hello, <World>!` stays because it is
  capitalized.
- **Template-only parts are marked.** Lines between a line containing
  `template:begin` and one containing `template:end` are removed by the
  adoption, markers included; use the comment syntax of the file
  (`# template:begin`, `<!-- template:begin -->`). Blocks do not nest.
- **The Build workflow checks both** ([REPO-8](../spec/repository.md#repo-8)).
  Its job "Template adoption" runs the
  script with sample names, fails on any name left over, then builds and
  tests the result with preset `ci`. It is part of the required check
  "Build", so a change that breaks the adoption cannot be merged.
- **Repository settings** live in `.github/scripts/configure-repository.sh`:
  a setting changed by hand is also changed there, and the script is run
  once against this repository to check it is still a no-op.
