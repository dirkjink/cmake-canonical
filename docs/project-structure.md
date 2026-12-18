# Project structure at a glance

A CMake workspace of independent packages in the layout of P1204R0
(Canonical Project Structure). This page is the short version; the reasons
and the tests behind every rule are in the
[CMake structure guide](cmake-project-structure-p1204r0-guide.md), the rules
for the code in
[CONVENTION.md](https://github.com/dirkjink/cmake-canonical/blob/main/CONVENTION.md).

## Layout

```
workspace/
├── CMakeLists.txt          # composes the nested workspaces and packages, nothing else
├── CMakePresets.json       # includes the policy; docs and fuzz with the packages' options
├── CMakePresets.policy.json  # all build policy: warnings, -Werror, static/shared, sanitizers
├── vcpkg.json              # the dependencies of all packages, nested ones included
├── libhello/               # library package
│   ├── CMakeLists.txt      # lists every source and header
│   ├── libhello/           # sources and headers side by side = include prefix
│   │   ├── hello.hpp       # #include <libhello/hello.hpp>
│   │   ├── hello.cpp
│   │   ├── hello.test.cpp  # unit test next to the code
│   │   ├── core/           # public sub-area: namespace hello::core
│   │   ├── details/        # installed, but no API promise
│   │   └── private/        # never installed
│   └── tests/              # functional tests, a project of their own
├── hello/                  # program package: main() + OBJECT library
├── workspaces/<name>/      # nested workspace: packages that may move out, own presets and manifest
├── third_party/<name>/     # git submodule: foreign code, pinned to a release tag
├── external/<name>/        # git submodule: an own repository, pinned to a release tag
└── build/<preset>/         # everything a build creates; ignored
```

## Rules in brief

- **The package is the unit.** It holds one library or one program, has its
  own `project()`, and configures, builds, tests and installs on its own.
- **Includes always with the package prefix**, also inside the package:
  `#include <libhello/core/text.hpp>`.
- **File sets decide visibility:** public headers in `FILE_SET HEADERS`,
  generated ones in `generated`, internal ones in `private`, which is never
  installed. What is not installed is not API.
- **Names:** target `libhello`, file `libhello.a`, export and alias
  `hello::hello`, macros `LIBHELLO_*`, namespace `hello`; a program uses a
  namespace of its own (`hello_app`).
- **Packages know each other only by export name:**
  `if(NOT TARGET hello::hello) find_package(libhello ...)`. The same code then
  works in the workspace and against an installation.
- **Build policy lives in presets, never in a package `CMakeLists.txt`:** no
  warning flags, no `-Werror`, no `CMAKE_CXX_STANDARD`
  (`target_compile_features` instead).
- **Tests:**
  - unit tests are `*.test.cpp` next to the code, one executable each; for
    libraries they run in static builds;
  - functional tests in `tests/` use only the public API and also run
    against the installation;
  - code that processes outside data gets a `*.fuzz.cpp` target;
  - every test opens with a rationale block (*What is tested*, *Success
    criteria*, *Why it matters*).
- **Dependencies** come from vcpkg (one manifest per workspace, none per
  package) and reach a package only through `find_package`.
- **Nested workspaces:** a group of packages that may later move into a
  repository of its own lives in `workspaces/<name>/`, with its own
  `CMakeLists.txt` (no targets), `CMakePresets.json`, a copy of the policy
  file, `vcpkg.json` and `vcpkg-configuration.json`. Its packages depend
  only on each other; the root manifest covers its manifest. Create it
  before code lands in it, so that its history can be extracted.
  `cmake -P .github/scripts/check-layout.cmake` checks the layout
  ([CMake structure guide](cmake-project-structure-p1204r0-guide.md#nested-workspaces)).
- **Submodules** live in `third_party/<name>` (foreign code) or
  `external/<name>` (own repositories used at a release), are pinned to a
  release tag and are added only by the workspace root. No changes inside
  them; this workspace does not check them against the conventions or
  with its warnings. A repository
  developed together with this one is a package here, not a submodule
  ([THIRD_PARTY.md](THIRD_PARTY.md)).

## Presets

| Preset | For |
| --- | --- |
| `dev` | daily work, clangd (`.clangd` points here) |
| `ci` | Release, warnings as errors, as a workflow: `cmake --workflow --preset ci` |
| `shared` | shared libraries: exports and RPATH |
| `multi` | Debug and Release in one tree |
| `tidy` | clang-tidy on every file; in a pull request only on the files the change can affect ([CONVENTION.md](https://github.com/dirkjink/cmake-canonical/blob/main/CONVENTION.md), section 10) |
| `asan` | AddressSanitizer + UndefinedBehaviorSanitizer |
| `docs` | coverage, test report and API reference for the docs site |
| `fuzz` | libFuzzer targets (Clang) |

```sh
export VCPKG_ROOT=~/vcpkg
cmake --workflow --preset ci
cmake --preset tidy && cmake --build --preset tidy
# only what the branch changes, as in a pull request:
python3 .github/scripts/tidy-changed.py --build-dir build/tidy --base origin/main --head HEAD
```

## Adding code

- **A source or header:** list it in the package `CMakeLists.txt`; no
  `file(GLOB)`.
- **A subdirectory:** sources are listed in the package's
  `CMakeLists.txt`. A subdirectory gets a `CMakeLists.txt` of its own only
  if it is added conditionally. It opens a nested namespace only if it is a
  public part of the API, and only one level deep; a second level only as
  an area's `details` or `extension` (CONVENTION.md, section 5).
- **A package:** follow the checklist at the end of the
  [CMake structure guide](cmake-project-structure-p1204r0-guide.md#checklist-for-a-new-package).
- **A nested workspace:** follow the
  [checklist for a new nested workspace](cmake-project-structure-p1204r0-guide.md#checklist-for-a-new-nested-workspace).
  CI, the clang-tidy selection, the SBOM and the docs site find its
  packages by themselves.
