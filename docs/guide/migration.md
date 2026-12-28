# Migrating an existing project

How an existing C++ project with CMake takes over the layout and the
infrastructure of this template while keeping its git history. A new
project starts from the template instead: the [template guide](template.md). This
page is removed from a project by the adoption script.

Every statement marked *(tested)* was verified on a sample project: a
library, a program and a unit test in the layout `include/`, `src/`,
`tests/`, `app/`, with two commits of history, migrated with tool versions
from the *Tested* columns of the [toolset](../spec/toolset.md).

## The approach

The migration happens in the existing repository, on one branch, in four
commits, merged with a merge commit:

| Commit | Content | Why on its own |
| --- | --- | --- |
| 1. Move | `git mv` into the P1204R0 layout, no content change | git finds a moved file by its content; moved and rewritten in one commit, it is a new file without history |
| 2. Infrastructure | the template's files with the project's names, CMake per package, includes, versions | builds green with preset `ci` |
| 3. Formatting | `clang-format` only | listed in `.git-blame-ignore-revs`, so blame skips it |
| 4. Conventions | fixes for warnings and clang-tidy, rationale blocks, API comments | the review sees real code changes only |

**Merge with a merge commit (or rebase), never squash.** Squashed, the
commits become one, and the moved files lose their history
*(tested: with a merge commit `git log --follow` shows every old commit of
a moved file; squashed, it shows only the squash)*.

The template's infrastructure is not copied by hand: a scratch copy of the
template is adopted with the project's names first, and the files are taken
from there (step 1). The adoption script knows every place that names the
project; a hand copy misses some.

**The specification, the guide and the decision records are not copied.**
Of the conventions, the project takes over only `CONVENTION.md`, the
one-page summary. Each of its lines links to the rules in the template's
published pages ([how](#reference-docs)).

## Before you start

- **Build system:** the project builds with CMake. A project on another build
  system moves to CMake first, in a migration of its own.
- **Versions:** the project keeps its own versions of the language and the
  tools, as long as each is at least the minimum in
  [Versions](#versions). A version below the minimum is raised first, in a
  separate change before the migration.
- **Inventory:** write down, from the existing project:
  - the C++ standard, the CMake minimum, the compilers and the versions of
    the tools in [Versions](#versions);
  - every library and program target, and which libraries each program links;
  - the public headers, i.e. the ones a user of the library includes;
  - the tests and their framework;
  - the dependencies and where they come from;
  - the current version and the existing tags;
  - the existing CI workflows and docs;
  - the repository settings, the required status checks above all.
- **Packages:** each library becomes a library package `lib<name>`, each
  program a program package `<name>`. The adoption script names one pair. A
  project with more packages adds them after the migration, as
  the [template guide](template.md#replacing) describes.

### The default branch is `main` {#default-branch}

The workflows (`branches: [main]`), the repository settings, the links and
the badges name the default branch `main`. With another name, a push to it
starts no Build, Docs, CodeQL or Scorecard run and reports no error, and
the docs site is never deployed. A project whose default branch has another
name, such as `master`, renames it before the migration:

```sh
gh api -X POST repos/<owner>/<repo>/branches/master/rename -f new_name=main
```

GitHub moves the open pull requests and the branch protection to the new
name. By hand remain:

- **Every clone:**

  ```sh
  git branch -m master main
  git fetch origin
  git branch -u origin/main main
  git remote set-head origin -a
  ```

- **Whatever else names the old branch:** existing workflows, badges,
  links to raw files, submodules that track the branch, and services
  outside GitHub.

`configure-repository.sh` ([step 7](#step-7)) stops on another name before
it changes anything.

## Versions

The template does not prescribe exact versions. It needs a minimum of each,
the lower bounds in the *Supported* columns of the
[toolset](../spec/toolset.md).
**The project's version takes precedence** wherever it meets that minimum:
the copied files carry the template's versions, and step 3 sets the
project's versions there instead.

| What | Minimum | Where the copied files name a version |
| --- | --- | --- |
| C++ standard | C++20 | `target_compile_features(... cxx_std_20)` in the package `CMakeLists.txt` files |
| C standard, for packages in C | C23, the part [every supported compiler implements](code.md#standards) | `target_compile_features(... c_std_23)` in the package `CMakeLists.txt` files |
| CMake | 3.28; 3.30 for the preset `tidy` | `cmake_minimum_required(VERSION 3.28...4.4)` in every `CMakeLists.txt`, `cmakeMinimumRequired` in `CMakePresets.json` and `CMakePresets.policy.json` |
| CMake presets schema | 6 | `"version"` in `CMakePresets.json` |
| Ninja | 1.11 | – |
| GCC | 13; 14 for C++ modules | the compiler matrices in `build.yml`; `CC`/`CXX` and the cache keys in `build.yml`, `codeql.yml`, `docs.yml`, `release.yml`; `--gcov-executable` in `docs.yml` |
| Clang | 18 | the compiler matrices in `build.yml`; `fuzz.yml` (with libFuzzer) |
| clang-format | 15 | the job "Format, spelling and submodules" in `build.yml` |
| clang-tidy | 17 | the job "Preset tidy" in `build.yml` |
| codespell | 2.3 | `.github/requirements.txt` (pinned by hash) |
| reuse | 6.3 | `.github/requirements.txt` (pinned by hash) |
| Doxygen | 1.9.8 | the package's `cmake/lib<name>-api-docs.cmake` |
| vcpkg registry | the template's baseline | `"baseline"` in `vcpkg-configuration.json` |
| Git | 2.14, with current security fixes | – |

- **Use the project's version** where it is higher: a project on C++23
  sets `cxx_std_23`, one that requires CMake 3.31 sets
  `cmake_minimum_required(VERSION 3.31...4.4)`, one built with GCC 15
  names `gcc-15` in the workflows. Keep the upper policy version (`...4.4`)
  unless the project's is higher.
- **Keep the matrices' structure:** the jobs that name one compiler
  (`gcc-13` in the template) build with the same compiler and share the
  vcpkg cache with one job of the matrix; change them together. The
  coverage report reads the notes with the `gcov` of that compiler.
- **vcpkg:** only the template's baseline is tested ([vcpkg guide](vcpkg.md)).
  A project with a newer baseline keeps it.
- **Below a minimum** the template does not work: for each lower bound,
  the [toolset](../spec/toolset.md) names what breaks.
- A version the project has and the [toolset](../spec/toolset.md) does not list as
  tested is untested; the checks of step 5 show whether it works.

## Step 1: The infrastructure with the project's names

Adopt a copy of the template outside the project, with the names the
project will have:

```sh
git clone https://github.com/dirkjink/cmake-canonical.git /tmp/template
cd /tmp/template
python3 .github/scripts/adopt-template.py --owner <owner> --repo <repo> \
  --name <name> --holder "<copyright holder>" --description "<one sentence>"
```

`<owner>/<repo>` is the existing repository. `<name>` is the package name: a
library `libgreeter` with the namespace `greeter` gets `--name greeter`.
The copy builds as it is *(tested)*. Its example code (`lib<name>/lib<name>/`,
`<name>/<name>/`, the packages' `tests/` and the fuzz corpus) is not used;
everything else is, except the documents that stay in the template (next
section).

### `CONVENTION.md` instead of a copy of the documents {#reference-docs}

`docs/spec/`, `docs/guide/` and `docs/decisions/` stay in the template. The
project keeps `CONVENTION.md` in its root, and the links in it and in the
other documents lead to the template's published pages,
<https://dirkjink.github.io/cmake-canonical/>. The rules apply all the same,
and there is no copy to keep up to date. The pages show the current state
of the template, which can be newer than the files the project took over,
and use the template's example names (`libhello`, `hello`).

**Links to a rule stay valid when the specification changes.** A rule ID
(`CODE-9`) is never reused or renumbered, and its anchor (`#code-9`) does
not depend on the title. A withdrawn rule keeps its heading and says why it
was withdrawn or what replaces it; a rule whose meaning changes gets a new
ID ([rule IDs](../spec/index.md#rule-ids)). So refer to rules by ID. Pages
and sections of the guide carry no such promise.

Remove the documents from the adopted copy and point the links to the
template before step 3, but after the adoption script, which would
otherwise rewrite the template's address:

```sh
cd /tmp/template
site=https://dirkjink.github.io/cmake-canonical
rm -r docs/spec docs/guide docs/decisions
# the template's decisions are not listed as the project's
sed -i '/^| \[Decision [0-9]/d' docs/index.md
# the links in the remaining documents
sed -i -E "s~\]\((\.\./|docs/)?(spec|guide|decisions)/([a-z0-9-]+)\.md(#[^)]*)?\)~]($site/\2/\3/\4)~g
           s~($site/(spec|guide)/)index/~\1~g" \
  README.md CONTRIBUTING.md CONVENTION.md docs/index.md \
  .github/scripts/generate-test-catalog.py
# the navigation: one link each instead of the pages, no decisions
sed -i -E "/^      - .*: (spec|guide|decisions)\//d
           /^  # Decision records keep/,/^  - Decisions:\$/d
           s~^  - Specification:\$~& $site/spec/~
           s~^  - Guide:\$~& $site/guide/~" mkdocs.yml
```

Then, by hand:

- **Remove the step "Check the documentation"** from
  `.github/workflows/build.yml`: `check-docs.py` checks the specification
  itself and fails without it. The script stays, since the Docs workflow
  calls it with `--nav-pages`. Nothing checks the cited rule IDs any more.
- **Remove the item "Rules"** from `.github/PULL_REQUEST_TEMPLATE.md`: it
  asks for changes to `docs/spec/`.
- **Keep a page of the project's own** for what differs from the
  template: rules the project changes or does not follow, by ID and with
  the reason, the tool versions it uses ([Versions](#versions)) and, if it
  has submodules, their register
  ([DEP-23](../spec/dependencies.md#dep-23)). Correct the lines of
  `CONVENTION.md` that such a difference concerns.

Paths such as `docs/spec/layout.md` in comments and messages of the copied
files then mean the template's files.

*(Tested on an adopted copy: the site builds with `zensical build --strict`,
the layout and rationale checks pass, and every rewritten link leads to an
existing page and anchor.)*

## Step 2: Move the sources (commit 1)

On a branch of the existing repository, move every file to its place in the
layout, with `git mv` and without changing it:

| Typical place before | Place in the layout |
| --- | --- |
| `include/<name>/x.hpp` (public) | `lib<name>/lib<name>/x.hpp` |
| `src/x.cpp` | `lib<name>/lib<name>/x.cpp`, next to its header |
| internal headers in `src/` | `lib<name>/lib<name>/private/` (never installed) |
| unit test `tests/test_x.cpp` | `lib<name>/lib<name>/x.test.cpp`, next to the code |
| test that uses only the public API | `lib<name>/tests/<group>/` (functional test) |
| `include/<name>/<name>.hpp`, `src/<name>.cpp` (the main header) | `lib<name>/lib<name>/lib<name>.hpp`, `lib<name>.cpp` ([why](structure.md#package-layout)) |
| `app/main.cpp` | `<name>/<name>/<name>.cpp` |
| copied third-party code | a submodule under `third_party/` or a vcpkg port ([DEP-12](../spec/dependencies.md#dep-12), [dependencies guide](dependencies.md)) |
| copied code of another own repository | a submodule under `external/` if that repository makes releases; a package of the workspace if both are developed together ([DEP-14](../spec/dependencies.md#dep-14)) |

```sh
git switch -c migrate/template
mkdir -p lib<name>/lib<name> <name>/<name>
git mv include/<name>/<name>.hpp lib<name>/lib<name>/lib<name>.hpp
git mv src/<name>.cpp lib<name>/lib<name>/lib<name>.cpp
git mv tests/test_<name>.cpp lib<name>/lib<name>/lib<name>.test.cpp
git mv app/main.cpp <name>/<name>/<name>.cpp
git commit -m "Move the sources into the P1204R0 layout (no content change)"
git log --oneline --follow -- lib<name>/lib<name>/lib<name>.cpp   # shows the old commits
```

The project does not build after this commit; it does again after the next.

## Step 3: Infrastructure and CMake (commit 2)

**Copy the infrastructure** from the adopted copy, without its example
code:

```sh
tar -C /tmp/template --exclude=.git \
  --exclude='./lib<name>/lib<name>' --exclude='./<name>/<name>' \
  --exclude='./lib<name>/tests' --exclude='./<name>/tests' \
  --exclude='./lib<name>/fuzz/corpus' -cf - . | tar -xf -
cp /tmp/template/lib<name>/lib<name>/version.hpp.in lib<name>/lib<name>/
git status
```

`git status` shows which of the project's files the copy has overwritten.
Merge these by hand:

- **`README.md`:** keep the project's text and take over the badges, the
  layout and the *Quick start*.
- **`.gitignore`:** combine both.
- **`LICENSE`:** keep the project's license. If it is not MIT, name it in
  step 1 with `--license <SPDX identifier> --license-file <the project's
  LICENSE>`; the adoption then writes it everywhere
  ([licensing](licensing.md#another-license)). Every package gets a copy of
  the project's `LICENSE`.
- **Existing CI workflows:** remove those the template's workflows replace;
  keep the others.
- **The top-level `CMakeLists.txt`:** it becomes the template's workspace
  file. The old one moves into the package `CMakeLists.txt` files.

**Adapt the package `CMakeLists.txt`** of `lib<name>` to the real sources.
The `CMakeLists.txt` of the template's `libhello` explains every part:

- `target_sources`: the sources (`PRIVATE`), the public headers
  (`FILE_SET HEADERS`) and the internal ones (`FILE_SET private`);
- one `lib<name>_add_unit_test()` per unit test, and
  `lib<name>_add_fuzz_target()` per fuzz target (none at first);
- remove the platform section (`posix/`, `generic/`) unless the project
  needs one ([PLAT-2](../spec/platform.md#plat-2)), and the section "Platform
  configuration" with `private/platform_config.hpp` and its tests unless the
  code branches on the build target ([PLAT-4](../spec/platform.md#plat-4));
- remove the functional tests (`add_subdirectory(tests)`) until the package
  has some.

The program package keeps `add_executable`, the link to
`<name>::<name>` and the install rules. It also keeps the object library
`<name>_objects`, if its internals have unit tests.

**Adapt the code** to the layout:

- **Includes:** `#include "x.hpp"` becomes `#include <lib<name>/x.hpp>`
  ([CODE-9](../spec/code.md#code-9)).
- **Exports:** the library builds with hidden visibility. Every function and
  class of the public API needs `LIB<NAME>_EXPORT` from
  `<lib<name>/export.hpp>`, or the program does not link in preset `shared`
  *(tested)*. [CODE-25](../spec/code.md#code-25) says what is marked.
  - A package with several libraries, such as a core and a test kit, gives
    each its own export header and macro. An internal function of one that
    another library of the package uses gets the macro in its private
    header, with a comment naming the user. Without it, the other shared
    library does not link *(tested)*. It stays internal: the header is not
    installed.
  - A test or program that uses a dependency of the library directly links
    it itself. A static library passes its `PRIVATE` dependencies on to the
    link of its users, a shared one does not; a link that only worked
    statically then fails in preset `shared` *(tested)*.

**Tool versions:** set the project's versions in the places the table in
[Versions](#versions) lists.

**Project version:** carry the project's current version over into the top-level
`project()`, the packages' `project()` calls and `"version-semver"` in
`vcpkg.json`. The release workflow checks the tag against the first and
the last ([REL-2](../spec/release.md#rel-2)).

**Dependencies:** list them in `vcpkg.json` ([vcpkg guide](vcpkg.md#recipes)). Look them
up with `if(NOT TARGET <ns>::<lib>) find_package(...)`
([DEP-7](../spec/dependencies.md#dep-7)).

```sh
export VCPKG_ROOT=~/vcpkg
cmake --workflow --preset ci
git add -A && git commit -m "Adopt the cmake-canonical infrastructure"
```

## Step 4: Formatting (commit 3)

```sh
clang-format -i $(git ls-files '*.cpp' '*.hpp' '*.h' '*.c')
git commit -am "Format with clang-format (no other change)"
git rev-parse HEAD >> .git-blame-ignore-revs
git add .git-blame-ignore-revs && git commit -m "Let blame skip the formatting commit"
```

GitHub's blame view skips the commits listed in `.git-blame-ignore-revs`
by itself; locally, run `git config blame.ignoreRevsFile
.git-blame-ignore-revs` once.

## Step 5: The conventions (commit 4)

Each check runs in CI as part of a required check, "Build" or, for the
API reference, "Build site" of the Docs workflow, and fails on its first
finding. Work through them in this order, each until it passes:

| Check | Locally | What old code typically hits |
| --- | --- | --- |
| Warnings | `cmake --workflow --preset ci` (warnings are errors) | `-Wconversion`, `-Wpedantic` |
| clang-tidy | `cmake --preset tidy && cmake --build --preset tidy` | missing includes (`misc-include-cleaner`), pointer arithmetic on `argv` *(both tested)* |
| Rationale blocks | `python3 .github/scripts/generate-test-catalog.py --check` | every test lacks its block ([TEST-7](../spec/testing.md#test-7)) |
| API reference | `cmake --workflow --preset docs` | undocumented public API: Doxygen fails *(tested)* |
| Sanitizers | `cmake --preset asan && cmake --build --preset asan && ctest --preset asan` | memory errors and undefined behavior the tests never showed |
| Spelling | `codespell` | comments and strings |
| Licenses | `reuse lint` | no file has a header ([LIC-1](../spec/licensing.md#lic-1)); `reuse annotate` adds them to files without a comment at the top; it drops text from an existing one, so convert those by hand ([licensing](licensing.md#foreign-code)) |

- **clang-tidy takes the whole code once.** In a pull request the job
  "Preset tidy" analyzes only the files the change can affect
  ([QA-4](../spec/quality.md#qa-4)). This pull request changes the build, so its
  run analyzes every file; later pull requests are faster.
- **Fix rather than suppress.** Where a fix has to wait, use
  `NOLINT(<check>)` with the reason next to it ([QA-5](../spec/quality.md#qa-5)).
  Do not switch a check off in `.clang-tidy` for the whole project.
- **Test frameworks:** the rationale check recognizes test executables
  with their own `main()`, GoogleTest's `TEST()` family, and `add_test` in
  CMake. Tests in another framework (Catch2, doctest) move to GoogleTest
  ([TEST-5](../spec/testing.md#test-5)), or the check learns their form.
- **Fuzz targets:** code that reads input from outside gets fuzz targets
  ([TEST-8](../spec/testing.md#test-8)). They can follow later: without any, the Fuzz
  workflow has nothing to run and skips its job.

## Step 6: Pull request and merge

Push the branch and open the pull request. The Build workflow now runs
every check of the template, the job "Reproducible" included. Once it is
green, merge **with a merge commit**.

## Step 7: Repository settings {#step-7}

```sh
gh api repos/<owner>/<repo>/branches/main/protection > protection-before.json
gh api repos/<owner>/<repo>/rulesets > rulesets-before.json
.github/scripts/configure-repository.sh
```

The script **replaces** the branch protection of `main` and the ruleset
`protect-main`: the required checks become "Build", "Build site" and
"Build site (MkDocs)", others are dropped, and administrators can no
longer bypass them. It also **overwrites** the repository's description
(from `vcpkg.json`) and homepage (the Pages URL), makes the Actions token
read-only, and turns on private vulnerability reporting and Dependabot's
alerts and security updates. Add again what the project still needs, and
save the old settings first, as above.
GitHub Pages switches to the Docs workflow. A site published from a
`gh-pages` branch is replaced by the template's docs site at the same
address.

## Afterwards

- **Releases:** the next release goes through the template's release
  workflow ([releasing guide](releasing.md)). Existing tags and releases stay as
  they are.
- **First runs:** check the Build, Docs, CodeQL and Scorecard workflows on
  `main`, and the docs site.
- **Delete** the old branches and the template's scratch copy.
