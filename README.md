# CMake layout based on P1204R0 (Canonical Project Structure)

[![Build](https://github.com/dirkjink/cmake-canonical/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/dirkjink/cmake-canonical/actions/workflows/build.yml)
[![CodeQL](https://github.com/dirkjink/cmake-canonical/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/dirkjink/cmake-canonical/actions/workflows/codeql.yml)
[![Docs](https://github.com/dirkjink/cmake-canonical/actions/workflows/docs.yml/badge.svg?branch=main)](https://dirkjink.github.io/cmake-canonical/)
[![Coverage](https://dirkjink.github.io/cmake-canonical/coverage/badge.svg)](https://dirkjink.github.io/cmake-canonical/coverage/)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/dirkjink/cmake-canonical/badge)](https://scorecard.dev/viewer/?uri=github.com/dirkjink/cmake-canonical)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![C++](https://img.shields.io/badge/C%2B%2B-20-00599C?logo=cplusplus&logoColor=white)](https://en.cppreference.com/w/cpp/20)

A workspace of independent packages. Each package follows the P1204R0 layout
and builds, tests and installs on its own; the top-level `CMakeLists.txt` only
composes them. Groups of packages that may later move into a repository of
their own live in nested workspaces below `workspaces/`, which build on their
own too.

<!-- template:begin -->
**A template repository.** Start a project with *Use this template*, then
give it its names with `.github/scripts/adopt-template.py` and apply the
repository settings with `.github/scripts/configure-repository.sh`:
[docs/TEMPLATE.md](docs/TEMPLATE.md). An existing project takes over layout
and infrastructure with its history: [docs/MIGRATION.md](docs/MIGRATION.md).

<!-- template:end -->

```
workspace/
├── CMakeLists.txt            # optional superbuild: add_subdirectory per nested workspace and package
├── CMakePresets.json         # includes the policy; presets docs and fuzz with the packages' options
├── CMakePresets.policy.json  # build policy: warnings, -Werror, static/shared, tidy, asan; same in every workspace
├── CONVENTION.md             # C and C++ coding conventions, with reasons
├── SECURITY.md               # how to report a vulnerability; security measures in place
├── docs/                     # project documents, published to GitHub Pages (mkdocs.yml)
│   ├── index.md              # start page of the site (tests/, project/: generated, not checked in)
│   ├── TOOLSET.md            # supported and tested tool versions
│   ├── THIRD_PARTY.md        # choosing a dependency source; submodules (third_party/, external/)
│   ├── VCPKG.md              # vcpkg integration (enabled): setup, rules, recipes, SBOM and scan
│   ├── vcpkg-overlay-ports-guide.md   # patching third-party libraries with overlay ports
│   ├── RELEASE.md            # releases: source archive, SBOM, SLSA provenance
│   ├── project-structure.md  # the layout and its rules on one page
│   ├── cmake-project-structure-p1204r0-guide.md   # the CMake structure guide: layout and CMake rules, with reasons
│   ├── TEMPLATE.md           # starting a project from this template (removed by the adoption)
│   └── MIGRATION.md          # moving an existing project onto the template (removed likewise)
├── mkdocs.yml                # docs site: Zensical (MkDocs Material as a check), .github/workflows/docs.yml
├── vcpkg.json                # vcpkg manifest: the dependencies of every package, nested ones included
├── vcpkg-configuration.json  # vcpkg registry, pinned to a commit
├── osv-scanner.toml          # exceptions of the dependency scan, with reason and expiry date
├── .clang-format             # formatting (Google preset + 3 changes), see CONVENTION.md
├── .clang-tidy               # naming and language rules, see CONVENTION.md
├── .codespellrc              # US English spelling check, see CONVENTION.md
├── .editorconfig             # editor settings: UTF-8, LF, indentation as .clang-format
├── .gitattributes            # LF in every checkout
├── .github/                  # CI workflows (Build, Docs, CodeQL, Scorecard, Release, Fuzz), Dependabot,
│                             # issue forms, scripts for the docs site, the SBOM, the scan, the
│                             # clang-tidy selection of a pull request (tidy-changed.py), the
│                             # repository settings (configure-repository.sh), the layout discovery
│                             # and check (layout.cmake, check-layout.cmake, layout-fixtures/) and
│                             # the standalone build of every package (standalone-build.sh)
├── libhello/                 # library package
│   ├── CMakeLists.txt
│   ├── cmake/libhello-config.cmake.in
│   ├── cmake/libhello-api-docs.cmake   # API reference with Doxygen (LIBHELLO_BUILD_API_DOCS)
│   ├── docs/libhello.dox     # main page and namespaces of the API reference
│   ├── fuzz/                 # regression_main.cpp (replays the corpus), corpus/<target>/
│   ├── libhello/             # sources + headers side by side
│   │   ├── hello.hpp         # #include <libhello/hello.hpp>
│   │   ├── hello.cpp
│   │   ├── hello.test.cpp    # unit test, own executable
│   │   ├── version.hpp.in    # generated into the binary dir, same prefix
│   │   ├── core/             # sub-namespace hello::core, listed in the package CMakeLists.txt
│   │   │   └── text.hpp/.cpp, text.test.cpp, text.fuzz.cpp   # #include <libhello/core/text.hpp>
│   │   ├── details/          # public-facing implementation details
│   │   ├── private/          # never installed (PRIVATE file set): platform.hpp
│   │   ├── posix/            # added conditionally -> own CMakeLists.txt
│   │   │   └── CMakeLists.txt, platform.cpp, platform.test.cpp
│   │   └── generic/          # alternative to posix/, LIBHELLO_PLATFORM=generic
│   │       └── CMakeLists.txt, platform.cpp, platform.test.cpp
│   └── tests/                # functional tests, standalone-capable project
│       ├── CMakeLists.txt
│       └── basics/driver.cpp
├── hello/                    # program package
│   ├── CMakeLists.txt
│   ├── hello/
│   │   ├── hello.cpp         # main()
│   │   ├── utility.hpp/.cpp  # in an OBJECT library, shared with unit tests
│   │   └── utility.test.cpp
│   └── tests/CMakeLists.txt  # runs the built or the installed binary
└── workspaces/               # nested workspaces, nothing else (removed by the adoption)
    └── greet/                # a workspace of its own: CMakeLists.txt, presets, policy, manifest, pin
        ├── libgreet/         # library package, export greet::greet
        └── greet/            # program package
```

## Conventions

| Topic | Rule |
|---|---|
| Names | Target `libhello`, file `libhello.{a,so}` (`OUTPUT_NAME hello`), imported and aliased as `hello::hello` (`EXPORT_NAME hello`, `NAMESPACE hello::`). Macros `LIBHELLO_*`, namespace `hello`. |
| Headers | Always `#include <libhello/...>`. Public headers: `PUBLIC FILE_SET HEADERS` with `BASE_DIRS` = package root. |
| Generated headers | Separate file set `generated` with `BASE_DIRS` = binary dir. Base dirs of one file set must not nest, and `build/` lives below the source dir. Build-time generation uses `add_custom_command(OUTPUT …)`: an `add_custom_target` recompiles every includer on every build, and without `BYPRODUCTS` Ninja fails as soon as another rule `DEPENDS` on the file. |
| Private headers | `PRIVATE` file set: visible while building, never installed. Inside a workspace build they are still reachable from sibling packages; the standalone build against the installation (see Usage) is what catches such includes, so CI should run it. |
| FetchContent | Declare with `SYSTEM` (dependency headers produce no compiler warnings and no clang-tidy findings in our code) and call `FetchContent_MakeAvailable` inside `block()` with `CMAKE_COMPILE_WARNING_AS_ERROR OFF`, ` -w` appended to `CMAKE_CXX_FLAGS` (dependency sources do not fail `-Werror`) and `CMAKE_CXX_CLANG_TIDY` set to `""` (the `tidy` preset does not analyze dependency sources). All three are needed. |
| vcpkg | Enabled: the `base` preset inherits the `vcpkg` preset, so every preset needs `VCPKG_ROOT` from the environment. One manifest per workspace, none per package; the root's covers every nested one; registry pinned in `vcpkg-configuration.json`, the same in every workspace; packages unchanged. Setup, rules, recipes and how to turn it off: `docs/VCPKG.md`. |
| Git submodules | Third-party sources live in `third_party/<name>`, repositories of our own in `external/<name>`, both pinned to a release tag, added only by the workspace root with the same `block()` as FetchContent plus `EXCLUDE_FROM_ALL SYSTEM`. Packages use only the export name. Where git sees only the commit (archives, diffs, merges, worktrees), and inventory, rules and recipes: `docs/THIRD_PARTY.md`. |
| Subdirectories | Sources may live in subdirectories (`core/` → `<libhello/core/text.hpp>`, namespace `hello::core`); the package `CMakeLists.txt` lists them. A subdirectory gets its own `CMakeLists.txt` only when it is added conditionally (`posix/` or `generic/`), and that file only calls `target_sources` and `libhello_add_unit_test`. Target, file sets and properties stay in the package root: a file set first created in a subdirectory gets that directory as base dir and installs its headers without the prefix; source properties and directory commands set there do not reach the package target. |
| Unit tests | `*.test.cpp` next to the code, one executable each, registered with `libhello_add_unit_test()` (name derived from the path, e.g. `libhello.posix.platform.test`). Libraries: run in static builds only (hidden visibility hides internals in shared builds). Programs: link the `OBJECT` library. |
| Functional tests | `tests/` is its own `project()`. It uses `hello::hello` if the target exists, otherwise `find_package(libhello)`, so the same tests run in-tree and against an installation. |
| Test switch | `<PKG>_BUILD_TESTS` defaults to `PROJECT_IS_TOP_LEVEL`; the workspace turns it on. |
| Build policy | Warnings, warnings-as-errors and the flags for reproducible builds live in presets, not in package `CMakeLists.txt`. The base preset sets `CMAKE_CXX_EXTENSIONS=OFF` (`-std=c++20`, not `gnu++20`); `ci` maps the source directory out of the objects (CONVENTION.md, section 2). |
| Code style | `CONVENTION.md`. Formatting is whatever `.clang-format` produces; naming and language rules are checked by `.clang-tidy` through the `tidy` preset. Comments and documentation are US English, checked by `codespell` (`.codespellrc`). |
| Install | Relocatable: programs get `INSTALL_RPATH $ORIGIN/../lib`. |
| Nested workspaces | A group of packages that may move into a repository of its own lives in `workspaces/<name>/`: a workspace with its own `CMakeLists.txt` (no targets), `CMakePresets.json`, a byte-identical copy of `CMakePresets.policy.json`, `vcpkg.json` and `vcpkg-configuration.json`. Its packages depend only on each other; the root adds it before its own packages, and its manifest is covered by the root's. Packages have no manifest and no presets. `.github/scripts/check-layout.cmake` checks the rules; every layout-dependent tool finds packages through the same discovery (`.github/scripts/layout.cmake`). Rules R1 to R8, checks C1 to C7: CMake structure guide, "Nested workspaces". |

## Transient directories

Everything a build generates lives below one ignored directory, `build/`, at
the workspace root. Nothing transient goes into a package directory. The
docs site is the exception: it is built into `site/`, from pages generated
into `docs/tests/` and `docs/project/`; all three are ignored and never
checked in.

```
build/
├── dev/               # binaryDir of preset "dev": CMakeCache.txt, CMakeFiles/,
│                      #   generated headers, Testing/, _deps/, compile_commands.json
├── dev-install/       # installDir of preset "dev": staging for install tests
├── shared/  shared-install/
├── ci/      ci-install/
├── multi/             # Ninja Multi-Config: build-Debug.ninja, build-Release.ninja,
│   └── …/Debug/ …/Release/   artifacts per configuration below each target dir
├── multi-install/     # both configurations; libraries carry DEBUG_POSTFIX "d"
├── tidy/  asan/  docs/  fuzz/   # the other presets, same scheme
├── libhello/ …        # ad-hoc standalone package builds (cmake -S libhello -B build/libhello)
├── standalone/        # .github/scripts/standalone-build.sh: every package on its own
└── layout-fixtures/   # the layout checker's fixture trees, put together for its tests

workspaces/<name>/build/<preset>/   # a nested workspace built with its own presets
```

- In-source builds are rejected by every `project()` file. In this layout they
  would put generated headers next to the real ones.
- FetchContent's `_deps/` stays per preset. Never share it via
  `FETCHCONTENT_BASE_DIR`: build trees then write the same object files. With
  Ninja every switch between trees recompiles the dependency; with Makefiles a
  GCC tree silently links objects a Clang tree compiled.
- `build/multi/compile_commands.json` lists every file once per configuration;
  `.clangd` therefore points at the single-config `build/dev`.
- Compiler caches (ccache, sccache) keep their default location outside the
  tree; enable them with `CMAKE_CXX_COMPILER_LAUNCHER` in a user preset.
- With vcpkg, each preset installs its dependencies into
  `build/<preset>/vcpkg_installed/`; vcpkg's binary and registry caches stay
  in `~/.cache/vcpkg/`. `/vcpkg_installed/` is ignored because a manual
  `vcpkg install` in the workspace root creates it there.
- clangd finds `build/dev/compile_commands.json` through `.clangd`; its index
  goes to `.cache/clangd/`, which is ignored.
- Personal presets go into `CMakeUserPresets.json` (ignored). A user preset can
  move build trees outside the workspace:
  `"binaryDir": "${sourceParentDir}/${sourceDirName}-build/${presetName}"`.

## IDE notes

The workspace is IDE-neutral: `CMakePresets.json`, `.clang-format` and
`.clang-tidy` drive every tool. Known friction as of December 2026:

**CLion**

- Presets: CLion supports preset versions 2 to 10, but only configure and build
  presets. Test and workflow presets are ignored; tests run through CLion's
  CTest run configurations.
- Default profile: CLion may add its own "Debug" profile next to the presets,
  building into `cmake-build-debug/` in the source tree (user report, not
  verified with CLion 2026.x). `/cmake-build-*/` is ignored; remove the profile
  under *File > New Projects Setup > Settings for New Projects > Build,
  Execution, Deployment > CMake*.
- clang-tidy: CLion runs its bundled clang-tidy, usually newer than the one in
  CI. Checks from newer versions that contradict `CONVENTION.md` are excluded
  by name; the template is clean with every clang-tidy version listed in
  `docs/TOOLSET.md` (tested). To match CI exactly, point CLion to the CI's
  clang-tidy binary.
- C++20 modules: CLion reads module information only from `.ixx`, `.cppm` and
  `.mxx` files, hence `.cppm` for module interface units.
- `.clang-format` and `.clang-tidy` are read per directory, so the overrides of
  C packages apply in the IDE as well.

**vcpkg in any IDE**

- The IDE needs `VCPKG_ROOT`. If it does not inherit the
  shell environment, set it in a user preset's `environment` (`docs/VCPKG.md`).

**clang-tidy by hand**

- Run it from the build directory, as the `tidy` preset does through
  `CMAKE_CXX_CLANG_TIDY`: `cd build/<preset> && run-clang-tidy -p .`. Started
  from the source root (or from outside the tree), clang-tidy 20 ignores the
  `HeaderFilterRegex` of `.clang-tidy` altogether, even `.*`, and reports no
  finding in a header, silently *(tested)*. `--config-file=.clang-tidy` or
  `--header-filter=` on the command line work from anywhere.

**VS Code (CMake Tools)**

- CMake Tools 1.17 and later support preset version 6 including workflow
  presets. The clangd extension uses `.clangd`.

**Visual Studio (not supported, not tested; docs/TOOLSET.md)**

The presets stay at schema version 6 because CI runs workflow presets
(`cmake --workflow --preset ci`), which need version 6. Expected problems:

- Schema version: Microsoft documents preset support up to schema version 5
  (Visual Studio 2022 17.5). If Visual Studio considers a presets file invalid,
  it falls back to its default configure presets. Whether newer releases read
  version 6 is not documented; check on first open.
- Presets integration is off by default: *Tools > Options > CMake > General >
  Always use CMakePresets.json*.
- Compiler flags: `flags` (and with it every visible preset) and the presets
  that repeat its flags (`ci`, `asan`, `docs`, `fuzz`) set GCC/Clang flags in `CMAKE_CXX_FLAGS`, which MSVC does not accept
  as intended. MSVC needs presets of its own with `/W4 /permissive-`; its
  `/fsanitize` offers AddressSanitizer but no UndefinedBehaviorSanitizer. Use
  only `equals`/`notEquals` conditions in such presets, the only condition
  types CLion supports.
- Fallback if Visual Studio rejects the presets: build from a Developer Command
  Prompt with `cmake --preset ...`, or use VS Code with CMake Tools.

## Usage

Every preset uses the vcpkg toolchain; set `VCPKG_ROOT` first (setup in
`docs/VCPKG.md`).

```sh
export VCPKG_ROOT=~/vcpkg
cmake --workflow --preset ci                      # static, Release, -Werror, all tests
cmake --preset tidy && cmake --build --preset tidy   # clang-tidy on every file, findings are errors
cmake --preset asan && cmake --build --preset asan && ctest --preset asan   # ASan + UBSan
clang-format --dry-run --Werror $(git ls-files '*.hpp' '*.cpp')   # formatting check
codespell                                         # US English spelling, settings in .codespellrc
cmake --preset dev    && cmake --build --preset dev    && ctest --preset dev
cmake --preset shared && cmake --build --preset shared && ctest --preset shared
cmake --workflow --preset docs                    # coverage build, JUnit report, API reference (Doxygen)
python3 .github/scripts/generate-test-catalog.py --check   # every test has a rationale block

# Fuzzing (Clang only): libFuzzer + ASan + UBSan; every test run replays the corpus anyway
CXX=clang++-20 cmake --preset fuzz && cmake --build --preset fuzz
build/fuzz/libhello/libhello.core.text.fuzz -max_total_time=60 /tmp/corpus libhello/fuzz/corpus/libhello.core.text.fuzz

# Docs site locally, after the docs workflow preset; in a venv with
# pip install --require-hashes -r .github/docs-requirements.txt
gcovr --root . --filter 'libhello/libhello/' --filter 'hello/hello/' --exclude '.*\.test\.cpp$' --exclude '.*\.fuzz\.cpp$' \
      --gcov-executable gcov-13 --html-details build/docs/coverage/index.html build/docs
python3 .github/scripts/generate-test-catalog.py && python3 .github/scripts/generate-doc-pages.py
zensical serve                                    # http://localhost:8000, links to coverage/API go to Pages

# Ninja Multi-Config: one tree, configuration chosen at build/test/install time
cmake --workflow --preset multi                   # configure, build + test Debug and Release
cmake --build --preset multi-release              # or: cmake --build build/multi --config Release
ctest --preset multi-debug                        # plain ctest needs -C <config>, else "Not Run"
cmake --install build/multi --config Debug        # install both into build/multi-install
cmake --install build/multi --config Release

# Layout rules (CMake structure guide, "Nested workspaces") and the checker's own tests
cmake -P .github/scripts/check-layout.cmake
cmake -P .github/scripts/check-layout-fixtures.cmake

# A nested workspace on its own, with its own presets and manifest
# (workspaces/greet/ is the template's example, removed by the adoption)
(cd workspaces/greet && cmake --workflow --preset ci)

# Every package on its own, in build order, then its tests against the installation
.github/scripts/standalone-build.sh /tmp/prefix

# One package on its own, then its functional tests against the installation;
# without a preset, pass the vcpkg toolchain and the manifest of its workspace
TC=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake
cmake -S libhello -B build/libhello -G Ninja --toolchain $TC -DVCPKG_MANIFEST_DIR=$PWD
cmake --build build/libhello && cmake --install build/libhello --prefix /opt/hello
cmake -S libhello/tests -B build/libhello-tests -G Ninja --toolchain $TC \
      -DVCPKG_MANIFEST_DIR=$PWD -DCMAKE_PREFIX_PATH=/opt/hello
cmake --build build/libhello-tests && ctest --test-dir build/libhello-tests
```

CI runs these checks on every pull request: the presets `ci` (on every
supported compiler), `multi`, `shared`, `asan` and `tidy`, the formatting
check, codespell, the gitlink check, the rationale check, the layout check,
the standalone build of every package and of every nested workspace, the
reproducibility check and the dependency scan (`.github/workflows/build.yml`);
the preset `docs` and the site (`.github/workflows/docs.yml`). The preset
`fuzz` runs nightly (`.github/workflows/fuzz.yml`); `dev` is for local work
only. A pull request that changes only documentation (Markdown files,
`mkdocs.yml`, issue forms, the docs workflow and its scripts, codespell's
configuration) skips the jobs that build, test or scan the code; the job
"Build" counts them as passed, and formatting, spelling, the rationale
check, the layout check and the site still run. In a pull request, `tidy`
analyzes only the files the change can affect: the changed sources, those
that include a changed header, and a program package whose build files
changed (`.github/scripts/tidy-changed.py`, `CONVENTION.md`, section 10); a
push to `main` and the weekly run analyze every file.

Supported and tested tool versions (CMake, Ninja, Git, vcpkg, compilers,
clang-format, clang-tidy, codespell, IDEs, platforms) are listed in
`docs/TOOLSET.md`.
