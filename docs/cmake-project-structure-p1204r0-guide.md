# External dependencies

**Transition.** This page is what remains of the CMake structure guide: its
sections on external dependencies, which move into the
[specification](spec/dependencies.md) and the guide in the next phase
(decision record 0002, "Phases"). The rest of the guide is now the
[structure guide](guide/structure.md), the
[nested workspaces guide](guide/nested-workspaces.md), the
[testing guide](guide/testing.md) and the specification.

External dependencies preferably come prebuilt through `find_package`: from distribution packages or from vcpkg, which the template has enabled (section "Package manager: vcpkg"). If a dependency has to be built from source in the workspace, there are two ways: FetchContent or a Git submodule (section "Source code as a Git submodule"). Both need the same measures against the build policy from the presets: `SYSTEM` and a `block()`.

**`find_package` first.** *Reason:* a prebuilt dependency is not compiled with our own warnings. CMake treats the include paths of imported targets as system paths by default, so their headers produce no warnings in our own code. Moreover, it is not rebuilt in every build tree.

**Declare FetchContent with `SYSTEM` and call `FetchContent_MakeAvailable` in a `block()`.**

```cmake
include(FetchContent)
FetchContent_Declare(warny URL https://example.org/warny-1.0.tar.gz SYSTEM)
block()
  set(CMAKE_COMPILE_WARNING_AS_ERROR OFF)   # the dependency may warn ...
  string(APPEND CMAKE_CXX_FLAGS " -w")      # ... and stays silent; other flags kept
  set(CMAKE_CXX_CLANG_TIDY "")              # the tidy preset skips its sources
  FetchContent_MakeAvailable(warny)
endblock()
```

*Reason (tested):* the warnings from the preset apply to every target in the tree, including embedded dependencies. The test used a dependency with warnings in source and header, built with the preset `ci` (`-Werror`):

| Inclusion | What fails under `-Werror` |
| --- | --- |
| no measure | our own translation unit (through the dependency's header) and the dependency's |
| only `SYSTEM` | the dependency's translation unit |
| only `block()` | our own translation unit |
| `SYSTEM` and `block()` | nothing; our own code with a warning still fails, as intended |

`SYSTEM` makes the dependency's headers system headers for consumers. The `block()` applies to all targets created while including. `-w` is appended instead of clearing `CMAKE_CXX_FLAGS`, so ABI-relevant flags such as sanitizers are kept. `-w` applies to GCC and Clang; MSVC needs `/w` (not tested).

**Clear `CMAKE_CXX_CLANG_TIDY` in the `block()`.** *Reason (tested):* the preset `tidy` sets the variable for the whole tree, and CMake takes it over when creating every target, including the dependency's targets. Without the line, the build fails on the clang-tidy findings in the dependency's sources, and without `SYSTEM` on one of its headers when compiling our own code. With both, the build is green; clang-tidy keeps running on all of the template's own translation units and on none of the dependency's. Tested with FetchContent and with a submodule.

**Never share `_deps/` between build trees.** Every preset keeps the default `${CMAKE_BINARY_DIR}/_deps`; `FETCHCONTENT_BASE_DIR` is not redirected. *Reason (tested):* the base directory also contains the dependencies' build directories. If a GCC and a Clang tree share one, both write the same object files:

- With Ninja, every switch between the trees recompiles the dependency, observed five times in a row.
- With Makefiles, the GCC tree does not recompile after the Clang build. It links a `libwarny.a` produced by Clang, proven through the `.comment` section.

**Public external dependencies are listed in the package configuration** ([CMK-15](spec/cmake.md#cmk-15)): one `find_dependency()` per dependency in `libhello-config.cmake.in`; without it, `find_package(libhello)` fails at the consumer ([structure guide](guide/structure.md#installation)).

## Source code as a Git submodule

A Git submodule is a reference from our own repo to a specific commit of a foreign repo. The rules have two levels: how Git references the foreign repo, and how CMake includes it. The second decides whether the principles hold (self-contained packages, installation as contract). The template contains `THIRD_PARTY.md` for this: inventory, the same rules in short and tested command sequences for adding, updating, merging, removing, cloning, worktrees and source archives. In the ISO C++ survey 2024, 68.54 % stated that library source code is part of their own build; the survey does not separate submodules from other ways.

Tests used Git 2.43 and CMake 4.4.5 on copies of the template. The dependency was a test repo `warny` with compiler warnings and clang-tidy findings in source and header, on a local server through `file://` URLs. A plain path is not suitable as a server URL for such tests: Git then ignores `--depth` ("--depth is ignored in local clones"), and `shallow` cannot be checked.

**Own repositories: `external/`.** A repository of our own organization that the workspace uses at a released version, but does not develop, goes to `external/<name>`, not to `third_party/<name>`. The name comes from the [Pitchfork layout](https://github.com/vector-of-bool/pitchfork), whose `external/` holds embedded projects "used by the project, but not edited as part of the project"; P1204R0 says nothing about either directory. All rules below apply to both. Only the maintainer differs, and with it the license in the inventory, the usual URL (relative, rule 3) and where a fix goes: into the own repository, followed by an update here. The tools skip `external/` like `third_party/`. *Reason:* code that is not edited here must not fail this build when a new compiler warns; its own CI checks it against `CONVENTION.md`. A repository that is developed together with this one, with changes in both at once, is not a case for a submodule: every change needs a commit there and a pin update here, and rule 6 forbids changing it here. Such a repository becomes a package of the workspace, or makes releases and moves to `external/`.

**Git level.** Entry in `.gitmodules`:

```ini
[submodule "third_party/warny"]
	path = third_party/warny
	url = ../warny.git
	shallow = true
```

**What the main repo stores.** For a submodule, Git records a *gitlink*: a tree entry of mode `160000` with a commit SHA, nothing else. The commit itself lives only in the foreign repo. Every Git operation that does not explicitly descend into submodules sees only the SHA: a clone without `--recurse-submodules` and a new `git worktree` have an empty directory, `git switch` without `submodule.recurse` leaves the old commit checked out, `git ls-files` lists only the path, `git archive` and GitHub's download archives contain an empty directory, and a diff shows only the two SHAs. All tested. The rules and command sequences below cover each of these cases.

**Rule 1: One directory per dependency,** `third_party/<name>` or `external/<name>` in the workspace root, added only with `git submodule add`. *Reason:* in the workspace there is exactly one version of every dependency, and no package knows the path (rule 8). A repo cloned there and committed becomes a gitlink without an entry in `.gitmodules`: Git only warns ("adding embedded git repository"), and a clone with `--recurse-submodules` leaves the directory empty and still ends with exit code 0 (tested). The script `.github/scripts/check-gitlinks.sh` compares every gitlink with `.gitmodules` and fails the build check on a gitlink without an entry, an entry without a URL and an entry without a gitlink (each tested).

**Rule 2: Pin to the commit of a release tag, never to a branch.** `.gitmodules` contains no `branch` entry; an update is a commit of its own. *Reason:* the main repo stores a commit SHA anyway. `branch` only takes effect with `git submodule update --remote` and would move the version without review. Moreover, rule 4 depends on the tag.

**Rule 3: URL relative (`../<name>.git`) if the dependency is on the same server, otherwise absolute over HTTPS.** *Reason:* Git resolves relative URLs against the main repo's remote (tested). It follows that forks, mirrors, and SSH and HTTPS clones work without changes to `.gitmodules`.

**Rule 4: `shallow = true`.** *Reason (tested):* a clone fetches only the pinned commit with depth 1, even if it is neither the first commit nor the branch tip. This depends on rule 2: every server hands out a commit that a tag points to, with lightweight as well as annotated tags, even with protocol v0. A pin without a tag fails with protocol v0: Git stops with "Server does not allow request for unadvertised object", and the submodule is then at the branch tip instead of the pin. With protocol v2, the clone works, but with depth 2. *Price (tested):* the submodule holds one commit and no history. `git diff --submodule=log` then lists the old pin as removed instead of the commits added since, and merging two branches with different pins stops with "CONFLICT (submodule)" even when one pin descends from the other. With the full history, Git lists the commits correctly and takes the descending pin itself. Whoever updates or merges therefore first fetches the history of the submodule with `git fetch --depth=2147483647`, which unlike `--unshallow` also works on a complete history; clones and CI stay shallow. On an update, the log goes into the commit message, because the diff of a pull request shows only the two SHAs.

**Rule 5: Clone and update with submodules:** `git clone --recurse-submodules`, once per clone `git config submodule.recurse true`, in CI a checkout with submodules (`submodules: recursive` in `actions/checkout`, added together with the first submodule). *Reason (tested):* without this, `third_party/<name>` stays empty, and configuring stops with the message from rule 7. With `submodule.recurse`, `git pull` and `git switch` move the submodule to the newly recorded commit. Without it, the old commit stays checked out after a branch switch and is built; only `git status` shows ` M third_party/<name>`. Two cases remain manual: a new `git worktree` needs `git submodule update --init --recursive`, and so does a merge in which Git fast-forwards the pin, even with `submodule.recurse`.

**Rule 6: Change nothing in the submodule.** Patches go upstream or into a fork of our own, to which the URL then points; `ignore` stays unset. *Reason:* the main repo stores only a commit; local changes would be lost on the next update. With the default, they show up in `git status` as `m third_party/<name>` (tested).

**CMake level.**

**Rule 7: Only the workspace root includes, before the packages.**

```cmake
# Once for all submodules: "+" in front means checked out at another
# commit than this checkout records, "U" a merge conflict. A warning, not
# an error: during an update (docs/THIRD_PARTY.md) that is intended.
find_package(Git QUIET)
if(Git_FOUND AND EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/.git)
  execute_process(COMMAND ${GIT_EXECUTABLE} submodule status --recursive
                  WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
                  OUTPUT_VARIABLE submodule_status ERROR_QUIET)
  if(submodule_status MATCHES "(^|\n)[+U]")
    message(WARNING "A submodule is not at the recorded commit:\n"
                    "${submodule_status}Unless you are updating it, run: "
                    "git submodule update --init --recursive")
  endif()
endif()
if(NOT EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/third_party/warny/CMakeLists.txt)
  if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/.git)
    message(FATAL_ERROR "Submodule third_party/warny is missing. "
                        "Run: git submodule update --init --recursive")
  else()
    message(FATAL_ERROR "third_party/warny is empty: this source tree is no git "
                        "checkout but an archive made without submodules. Use "
                        "a clone or a complete archive (docs/THIRD_PARTY.md).")
  endif()
endif()
block()
  set(CMAKE_COMPILE_WARNING_AS_ERROR OFF)
  set(CMAKE_CXX_CLANG_TIDY "")
  string(APPEND CMAKE_CXX_FLAGS " -w")
  add_subdirectory(third_party/warny EXCLUDE_FROM_ALL SYSTEM)
endblock()
if(NOT TARGET warny::warny)  # only if the dependency defines no such alias
  add_library(warny::warny ALIAS warny)
endif()
```

*Reason (tested):* the warning comes first, once for all submodules: configuring builds what is checked out, not what the commit records, and after a switch without `submodule.recurse`, a submodule moved by hand or a merge conflict that differs. It only reports. A `git submodule update` in the configure step would silently undo an update in progress before `git add`, and it would still run only on configuring, not on a build after `git switch`; rule 5 remains the fix. The check tells a checkout from a source archive by `.git`, which is a directory in a clone and a file in a worktree; in an archive, `git submodule update` cannot help, so the message says how the archive was made. All three cases tested. The `block()` is the same as with FetchContent and works the same way: `ci` with `-Werror` and `tidy` stay green, and `asan` still compiles the dependency with `-fsanitize`. `EXCLUDE_FROM_ALL` builds it only when a target links it, and takes its install rules out of the workspace installation (rule 10). The root creates the alias only if the dependency defines none. It also works for a target from another directory, and the headers stay system headers.

**Rule 8: Packages know only the export name,** exactly as with a sibling package:

```cmake
if(NOT TARGET warny::warny)
  find_package(warny 1.2 CONFIG REQUIRED)
endif()
target_link_libraries(libhello PRIVATE warny::warny)
```

*Reason (tested):* built on its own, `libhello` finds an installed `warny` through `find_package`; the package stays self-contained.

**Rule 9: An exported library links only dependencies with install rules of their own,** that is `install(EXPORT)` and a version file. Its package configuration calls `find_dependency(<name> <version>)`. *Reason (tested):* without `install(EXPORT)` in the dependency, configuring already stops, in the static as in the shared build: "requires target "warny" that is not in any export set". Without a version file, `find_dependency(warny 1.2)` fails at the consumer. If a dependency has no install rules, only programs and tests use it, or a fork of our own adds them.

**Rule 10: Install the dependency separately,** into the same prefix:

```sh
cmake --install build/ci --prefix /opt/hello
cmake --install build/ci/third_party/warny --prefix /opt/hello
```

*Reason (tested):* because of `EXCLUDE_FROM_ALL`, it is missing from the workspace installation. Without the second command, `find_package(libhello)` against this prefix fails on `find_dependency(warny)`; with it, the functional tests against the installation are green.

**Tools.** This workspace does not check `third_party/` and `external/` against `CONVENTION.md`: foreign code keeps its upstream style, own code is checked by the CI of its own repository. Compiler warnings and clang-tidy skip both directories (rule 7), codespell through `skip` entries in `.codespellrc`; without them, codespell reports British spellings in the foreign code. The format check does not cover them, because `git ls-files` lists no files in submodules. All tested. Sanitizers, on the other hand, still instrument the dependency, as intended.

**Source archives.** `git archive`, and with it GitHub's download archives, contains the submodule only as an empty directory. The template's release archive comes from `.github/scripts/source-archive.sh`: `git archive` of the main repo, then the same for every submodule at its recorded commit with the same prefix, appended with `tar --concatenate`. *Reason (tested):* the archive is reproducible and `cmake --workflow --preset ci` passes from it; without submodules its bytes equal those of `git archive`, and with a submodule missing or at another commit the script stops.

**Inventory.** `THIRD_PARTY.md` lists per dependency the path, version, commit SHA, license, upstream URL and the linking packages, updated in the same commit as the submodule. *Reason:* `git submodule status` shows commit and tag, but neither license nor usage; the column of linking packages shows where rule 9 applies.

**Git version.** `shallow` in `.gitmodules` exists since Git 2.10, `submodule.recurse` since 2.14 (according to the release notes, not tested). The patch level matters more: recursive clones had a critical vulnerability (CVE-2024-32002), whose fix distributions backport without changing the upstream version. `TOOLSET.md` therefore gives the package version.

**When not to use a submodule.** If a package manager provides the dependency (distribution, vcpkg, Conan), `find_package` suffices. If an exported library needs a dependency without install rules, the submodule is ruled out (rule 9). FetchContent is the alternative at the CMake level: commit SHA as `GIT_TAG`, the same `block()`. The price is network access at configure time and a `_deps/` of its own per preset.

## Package manager: vcpkg

This structure needs no package manager: packages only see `find_package`, no matter where the dependency comes from. vcpkg pays off with several or transitive dependencies, several platforms or exactly pinned versions. In the JetBrains survey 2025, 36 % of C++ developers use a system package manager, 35 % build library sources along, 11 % use vcpkg and 6 % Conan. The template has vcpkg enabled: the preset `base` inherits the hidden building block `vcpkg`, so every preset needs `VCPKG_ROOT`. `VCPKG.md` holds the rules V1 to V7, tested command sequences and how to switch vcpkg off again. `THIRD_PARTY.md` starts with a table of which source fits when.

Tests used vcpkg 2026-11-30 on two variants of the template: switched off without `VCPKG_ROOT`, and switched on following the commands from `VCPKG.md` with fmt 12.0.0 as a dependency. In both variants, all presets, the build of a single package and the functional tests against the installation are green. The proxy of the test environment blocks release archives from GitHub; fmt therefore came through an overlay port that fetches via Git. The route through the public registry itself is not tested here.

**How it is enabled.** `vcpkg new --application` in the workspace root wrote an empty `vcpkg.json` and a `vcpkg-configuration.json` with the registry baseline. The preset `base` inherits the building block: `"inherits": ["vcpkg"]`.

```json
{
  "name": "vcpkg",
  "hidden": true,
  "description": "vcpkg toolchain in manifest mode, inherited by base. Needs VCPKG_ROOT; see docs/VCPKG.md.",
  "toolchainFile": "$env{VCPKG_ROOT}/scripts/buildsystems/vcpkg.cmake"
}
```

*Reason:* through `base`, every preset gets the toolchain without doubling the preset list. A project that removes the inheritance again configures without `VCPKG_ROOT`, as before (tested). Dependabot keeps the registry baseline current. In manifest mode, the toolchain runs `vcpkg install` at configure time, so `cmake --workflow --preset ci` remains the only command.

**Rule V1** is now [DEP-1](spec/dependencies.md#dep-1): one manifest per workspace, none per package. *Reason (tested):* there is one version per dependency, as with submodules. Built on its own, a package finds the dependency only with `-DVCPKG_MANIFEST_DIR=<enclosing workspace>`. In a build of the whole repository only the root manifest takes effect, so it covers every nested one ([DEP-2](spec/dependencies.md#dep-2); [nested workspaces guide](guide/nested-workspaces.md#manifests)).

**Rule V2: Pin the registry in `vcpkg-configuration.json`, not with `builtin-baseline`.** Updates with `vcpkg x-update-baseline` as a commit of their own. *Reason (tested):* with a Git registry, vcpkg fetches the registry itself, so any vcpkg clone suffices, even a shallow one. `builtin-baseline`, in contrast, reads the history of the clone in `VCPKG_ROOT`; a shallow clone then fails with "failed to `git show` versions/baseline.json".

**Rule V3: Packages know only `find_package` and export names,** in the form `if(NOT TARGET …) find_package(…)` as with submodules (rule 8). *Reason (tested):* switching on changed no package file; adding a dependency changed only `find_package`, `target_link_libraries` and `find_dependency`. The dependencies come prebuilt as imported targets with system includes; `block()` and `SYSTEM` are not needed. `ci` with `-Werror` (and `-std=c++20`), `tidy`, `asan`, `shared` and `multi` are green; multi-config links `libfmtd.a` in Debug and `libfmt.a` in Release.

**Rule V4** is now [CMK-15](spec/cmake.md#cmk-15): an exported library calls `find_dependency` in its package configuration. *Reason (tested):* consumers of the installation need the dependency themselves, as with submodules (rule 10).

**Rule V5: `VCPKG_ROOT` comes from the environment, never from `CMakePresets.json`.** An IDE without a shell environment gets it through `environment` in a user preset (tested). *Reason:* the path differs per machine. If it is missing, configuring stops with "Could not find toolchain file: /scripts/buildsystems/vcpkg.cmake" (tested).

**Rule V6: Our own or internal libraries as overlay ports** in `vcpkg-ports/<name>/`, registered in `vcpkg-configuration.json`, each with `license`. *Reason (tested):* an overlay port takes precedence over the registry and can fetch with `vcpkg_from_git`. Without `license`, the generated SPDX file says `NOASSERTION`.

**Rule V7: CI keeps the binary and registry cache between runs.** *Reason (tested):* with `VCPKG_BINARY_SOURCES` and the `files` provider, the first `ci` workflow including the build of fmt took 12 s; every further preset configured in 4 to 4.5 s, including restoring from the cache. The first fetch of the registry took 19 s and used 142 MB.

**What else changes.**

- Every preset installs into `build/<preset>/vcpkg_installed/`; vcpkg's working directories are in `VCPKG_ROOT`, the caches in `~/.cache/vcpkg/` (tested).
- Sanitizers do not reach the dependencies, because vcpkg builds them with its triplet's flags. fmt contained 0 ASan symbols in the `asan` tree, `libhello` 53 (tested).
- The inventory follows from `vcpkg.json` and the baseline. In addition, vcpkg writes an SPDX file per port, transitive ones included, to `build/<preset>/vcpkg_installed/<triplet>/share/<port>/vcpkg.spdx.json` (tested).
- vcpkg sends telemetry by default. `-disableMetrics` at bootstrap or the environment variable `VCPKG_DISABLE_METRICS` switches it off.

**Why not Conan.** Tested with Conan 2.32 and a locally created package, because ConanCenter was not reachable from the test environment. Conan works with the template, but collides with three conventions:

- The automatically detected profile sets `compiler.cppstd=gnu17`. The Conan toolchain then sets `CMAKE_CXX_EXTENSIONS ON` as a normal variable and overrides the preset; compilation uses `-std=gnu++20`. Remedy: `compiler.cppstd=20` in the profile.
- Conan installs one build type per call. If only Release is installed, the Debug presets do not find the headers. Remedy: install both.
- Conan writes `CMakeUserPresets.json` into the workspace root and includes its presets from `build/` there. After `rm -rf build`, all presets fail ("Could not read presets"). Remedy: `-c tools.cmake.cmaketoolchain:user_presets=` (experimental).

With all three remedies, all presets are green here too. But `conan install` remains a step of its own before every configure; vcpkg runs as part of the configure step.

