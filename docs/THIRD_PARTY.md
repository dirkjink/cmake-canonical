# Third-party sources

Where third-party libraries come from, and the rules for code of other
projects that this workspace builds from source as git submodules under
`third_party/`.

## Choosing a source

Packages refer to a dependency only through its export name, found with
`if(NOT TARGET <ns>::<name>) find_package(...)` (rule 8). That form works with
every source below, so the choice is a workspace decision and can change
without touching a package *(tested with a submodule and with vcpkg)*.

| Source | Use when | Rules |
| --- | --- | --- |
| Installed packages (distribution, SDK) | The platforms are known and their package versions fit | None: `find_package` finds them |
| vcpkg (enabled) | Several dependencies, transitive ones, several platforms, or exact versions | [VCPKG.md](VCPKG.md) |
| Git submodule | Few dependencies that already have install rules, or code that must be built from a reviewed commit | This file |
| FetchContent | Only where neither of the above fits | *When not to use a submodule*, below |

**Submodule code and the conventions.** The conventions in
[CONVENTION.md](https://github.com/dirkjink/cmake-canonical/blob/main/CONVENTION.md) do not apply to `third_party/`. Compiler warnings and clang-tidy skip it (rule 7), codespell
through `.codespellrc`, and the formatting check because `git ls-files` does
not list files inside submodules *(all tested)*. Sanitizers still instrument
it: the `asan` preset compiles its sources with `-fsanitize` *(tested)*.

## Inventory

Update this table in the same commit that adds, updates or removes a
submodule.

| Name | Version | Commit | License | Upstream | Linked by |
| --- | --- | --- | --- | --- | --- |
| – | – | – | – | – | – |

<!--
Example row:
| warny | v1.2.0 | 88616f50df94fe4b963466d1e4c89cf0d37a9b3e | MIT | https://git.example.org/libs/warny.git | libhello (PRIVATE) |
-->

*Commit* is the full SHA that `git submodule status` shows. *Linked by* names
the packages that link the dependency; if one of them is an exported library,
rule 9 applies. If a dependency brings submodules of its own, list them too:
their licenses apply as well.

## Rules

### Git

1. **One directory per dependency:** `third_party/<name>` in the workspace
   root. *Why:* the workspace builds exactly one version of each dependency,
   and no package needs to know the path (rule 8).
2. **Pin the commit of a release tag, never a branch.** `.gitmodules` has no
   `branch` key; an update is a commit of its own. *Why:* the superproject
   records a commit SHA anyway; `branch` only matters for
   `git submodule update --remote`, which would move the version without a
   review. Tagged commits also keep rule 4 working with every server.
3. **URL:** relative (`../<name>.git`) when the dependency lives on the same
   server as this repository, otherwise an absolute HTTPS URL. *Why:* a
   relative URL is resolved against the superproject's own remote, so forks,
   mirrors and SSH or HTTPS clones need no change to `.gitmodules`.
4. **`shallow = true`.** *Why:* a clone fetches the pinned commit only, at
   depth 1 *(tested, also with a pin that is neither the first commit nor the
   branch tip)*. This relies on rule 2: a server always hands out the commit
   a tag points to, lightweight or annotated *(both tested with protocol
   v0)*. An untagged pin fails with servers that speak only Git
   protocol v0 ("Server does not allow request for unadvertised object") and
   leaves the submodule at the branch tip *(tested)*.
5. **Clone and pull with submodules:** `git clone --recurse-submodules`, and
   once per clone `git config submodule.recurse true`, so that `git pull`
   *(tested)* and other commands that change the work tree also move the
   submodules to the recorded commit. CI checks out with submodules. *Why:*
   otherwise `third_party/<name>` stays empty; the configure step then stops
   with the message from rule 7 *(tested)*.
6. **Never change code inside a submodule.** Patches go upstream, or into a
   fork that the URL then points to. Leave `ignore` unset. *Why:* the
   superproject records only a commit; local changes would be lost on the
   next update. With the default, they show up in `git status` as
   `m third_party/<name>` *(tested)*.

### CMake

7. **Only the workspace root adds a submodule**, before the packages:

   ```cmake
   if(NOT EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/third_party/warny/CMakeLists.txt)
     message(FATAL_ERROR "Submodule third_party/warny is missing. "
                         "Run: git submodule update --init --recursive")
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

   *Why, line by line (each tested with a dependency that warns in its sources
   and headers):*
   - ` -w` and `CMAKE_COMPILE_WARNING_AS_ERROR OFF`: its sources do not fail
     the `ci` preset.
   - `CMAKE_CXX_CLANG_TIDY ""`: the `tidy` preset does not analyze its
     sources; without it, the build fails on the dependency's findings.
   - `SYSTEM`: its headers are system headers for our targets, so neither
     the compiler nor clang-tidy reports findings in them while compiling our
     code; without it, `tidy` fails on a header of the dependency.
   - `EXCLUDE_FROM_ALL`: it is built only when a target links it, and its
     install rules are not part of the workspace install (rule 10).
   - `block()`: none of these settings reach our packages.
8. **Packages refer to the export name only**, exactly like a sibling
   package:

   ```cmake
   if(NOT TARGET warny::warny)
     find_package(warny 1.2 CONFIG REQUIRED)
   endif()
   target_link_libraries(libhello PRIVATE warny::warny)
   ```

   *Why:* the package still builds on its own against an installed
   dependency *(tested)*.
9. **An exported library links only dependencies with install rules of their
   own:** `install(EXPORT)` and a version file. Its package config calls
   `find_dependency(<name> <version>)`. *Why:* without `install(EXPORT)` in
   the dependency, configuring fails in static and shared builds ("requires
   target ... that is not in any export set"); without a version file,
   `find_dependency` with a version fails *(both tested)*. If a dependency
   has no install rules, use it only in programs and tests, or maintain a
   fork that adds them.
10. **Install the dependency separately**, into the same prefix:

    ```sh
    cmake --install build/ci --prefix /opt/hello
    cmake --install build/ci/third_party/warny --prefix /opt/hello
    ```

    *Why:* `EXCLUDE_FROM_ALL` keeps it out of the workspace install; without
    the second command, `find_package(libhello)` against that prefix fails at
    `find_dependency(warny)` *(tested)*.

## Recipes

Each recipe was run against a test server with Git 2.43
([TOOLSET.md](TOOLSET.md#build-tools)). Update the inventory in the same
commit.

**Add** (`../warny.git` resolves against this repository's `origin`):

```sh
git submodule add ../warny.git third_party/warny
git -C third_party/warny checkout --detach v1.2.0
git config --file .gitmodules submodule.third_party/warny.shallow true
git add .gitmodules third_party/warny
git commit -m "build: add warny v1.2.0 as submodule"
```

**Update** (a shallow clone does not have the new tag yet):

```sh
git -C third_party/warny fetch --depth 1 origin tag v1.3.0
git -C third_party/warny checkout --detach v1.3.0
git add third_party/warny
git commit -m "build: update warny to v1.3.0"
```

**Remove** (`git rm` also removes the section from `.gitmodules`):

```sh
git rm third_party/warny
rm -rf .git/modules/third_party/warny
git commit -m "build: remove warny"
```

**Clone:**

```sh
git clone --recurse-submodules <url>
git config submodule.recurse true
```

## When not to use a submodule

- A package manager provides the dependency: use `find_package`, with
  distribution packages or vcpkg ([VCPKG.md](VCPKG.md)).
- An exported library needs a dependency without install rules (rule 9).
- FetchContent is the CMake-level alternative: same `block()` as rule 7
  around `FetchContent_MakeAvailable`, `SYSTEM` in `FetchContent_Declare`,
  and a commit SHA as `GIT_TAG`. It needs network access at configure time
  and keeps a separate `_deps/` per preset.
