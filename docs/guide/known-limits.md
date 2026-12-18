# Known limits and untested points

What the structure does not solve, and what was not tested. Each limit has
a defined handling.

| Limit | Effect | Handling |
| --- | --- | --- |
| Private headers reachable in the workspace | A neighboring package compiles with `<libhello/private/…>`; only the installation fails | [Standalone build](../spec/enforcement.md#standalone) against the installation; a staging workaround only if needed ([structure guide](structure.md#workspace)) |
| Unit tests of libraries only in the static build | Internals of a shared library stay untested in the shared build | Functional tests in both variants; for pure shared libraries the `OBJECT` pattern ([testing guide](testing.md#unit-tests)) |
| A missing export macro shows only in the shared build | `dev` and `ci` build static; a public function without `LIBHELLO_EXPORT` links there | Preset `shared` in CI; what is marked: [CONVENTION.md](../project/CONVENTION.md), section 6 |
| Static libraries pass `PRIVATE` dependencies on, shared ones do not | A program that uses a dependency of the library without linking it links statically, not shared | Every target links what it uses itself; preset `shared` in CI shows a link that only worked statically (tested) |
| Preset warnings and clang-tidy hit embedded dependencies | Foreign code breaks the build under `-Werror` and in the preset `tidy` | `SYSTEM` + `block()` with `-w` and an empty `CMAKE_CXX_CLANG_TIDY` ([External dependencies](../cmake-project-structure-p1204r0-guide.md#external-dependencies)) |
| `-w` is compiler-specific | MSVC needs `/w` | Case distinction in the `block()`, not tested |
| The in-source guard leaves files behind | `CMakeCache.txt` and `CMakeFiles/` remain in the source tree | The error message names them for deletion ([CMK-2](../spec/cmake.md#cmk-2)) |
| `compile_commands.json` duplicated in the multi-config tree | Tools see every file twice | `.clangd` points to the single-config tree `build/dev` |
| Presets only in workspaces | Single packages have no presets | Command line with `-B build/<package>`, or `.github/scripts/standalone-build.sh` for all of them |
| vcpkg dependencies without sanitizers | ASan finds no errors in their code | Own triplet with `-fsanitize`, not tested |
| Public vcpkg registry not tested | The proxy of the test environment blocks release archives from GitHub | Tested through an overlay port that fetches via Git |
| The layout checks of LAY-6 and LAY-13 are heuristics | Some violations pass, a `#` in a string can hide or invent a finding | The standalone builds are the real check ([nested workspaces](nested-workspaces.md#checks)) |

## Not tested

- **macOS:** the `@loader_path` RPATH in the program package.
- **Windows:** the Visual Studio generator, `dllexport`/`dllimport` with
  `LIBHELLO_STATIC_DEFINE` and `/w` for dependencies. A project built on
  this template that ships DLLs can start from NewGUI, which builds its
  libraries as DLLs with MSVC 2022 and Ninja in CI
  ([ADR-131](https://github.com/dirkjink/NewGUI/blob/main/docs/adr/131-export-macros-and-hidden-visibility.md)).
  There the same export headers, with the static define, work in the
  static build and in the DLL build. NewGUI solves the following points as
  listed; whether MSVC reports the warning or error without the measure,
  its CI does not show:
    - **C4251** ("needs to have dll-interface") for every member of an
      exported class whose type is not exported, such as `std::string`:
      off (`/wd4251`) in the DLL preset only. The DLLs and their programs
      must use the same compiler and standard library anyway.
    - **C2280** ("attempting to reference a deleted function"):
      `dllexport` creates every special member function of a class,
      including an implicit copy that cannot be compiled. An example is
      the copy of a `std::vector<std::unique_ptr<T>>` member. Such a class
      deletes its copy operations itself.
    - **Nested classes:** `dllexport` on a class does not export the
      members of its nested classes. A nested class with members in a
      source file carries the macro itself.
    - **`main()`:** a library that provides a program's `main()`, such as
      a test main, stays static.
    - **Finding the DLLs:** Windows has no RPATH. The DLL preset sets
      `CMAKE_RUNTIME_OUTPUT_DIRECTORY` to one `bin/` for programs and DLLs,
      so that tests run without a changed `PATH`.
- **Installed modules:** building and testing a module in the build tree
  is checked; consuming an installed module from another project is not.
- **`import std;`:** still experimental in CMake and therefore
  deliberately left out ([CMK-18](../spec/cmake.md#cmk-18)).
