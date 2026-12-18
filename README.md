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
├── CMakeLists.txt            # composes the nested workspaces and packages, nothing else
├── CMakePresets.json         # includes the policy; presets docs and fuzz with the packages' options
├── CMakePresets.policy.json  # build policy: warnings, -Werror, static/shared, tidy, asan; same in every workspace
├── vcpkg.json                # vcpkg manifest: the dependencies of every package, nested ones included
├── vcpkg-configuration.json  # vcpkg registry, pinned to a commit
├── CONTRIBUTING.md           # how to contribute; points to the specification and the guide
├── SECURITY.md               # how to report a vulnerability; security measures in place
├── docs/                     # the documentation: specification, guide, decision records
├── libhello/                 # library package
├── hello/                    # program package
├── workspaces/               # nested workspaces, nothing else (removed by the adoption)
│   └── greet/                # a workspace of its own: libgreet/, greet/, presets, manifest
└── build/                    # everything a build creates; ignored
```

## Documentation

The rules are in the **specification**
([docs/spec/](docs/spec/index.md)), each with an ID and with what enforces
it; the **guide** ([docs/guide/](docs/guide/index.md)) explains them and
shows how to work with them: the
[structure](docs/guide/structure.md), [nested workspaces](docs/guide/nested-workspaces.md),
[adding code](docs/guide/adding-a-package.md), [testing](docs/guide/testing.md),
[IDEs](docs/guide/ides.md) and [known limits](docs/guide/known-limits.md).
The documents that are still being split into both are listed on the
[start page of the docs site](docs/index.md); the site is published at
<https://dirkjink.github.io/cmake-canonical/>.

## Usage

Every preset uses the vcpkg toolchain; set `VCPKG_ROOT` first (setup in
[docs/guide/vcpkg.md](docs/guide/vcpkg.md#setup)).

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

# Layout rules (docs/spec/enforcement.md, "Layout checker") and the checker's own tests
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
changed (`.github/scripts/tidy-changed.py`, rule QA-4); a
push to `main` and the weekly run analyze every file.

Supported and tested tool versions (CMake, Ninja, Git, vcpkg, compilers,
clang-format, clang-tidy, codespell, IDEs, platforms) are listed in
`docs/TOOLSET.md`.
