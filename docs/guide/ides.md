# IDEs

The structure is IDE-neutral: the presets, `.clang-format` and
`.clang-tidy` control every tool. CLion and VS Code handle it with minor
limitations; for Visual Studio, problems are to be expected. Only the
tools themselves are tested; the IDE findings come from the vendor
documentation (as of December 2026). The supported versions are in
[TOOLSET.md](../TOOLSET.md).

## CLion

- **Presets:** CLion supports preset versions 2 to 10, but only configure
  and build presets. Test and workflow presets are ignored; tests run
  through CLion's CTest run configurations, workflows on the command line.
- **Default profile:** CLion may add its own "Debug" profile next to the
  presets, building into `cmake-build-debug/` in the source tree (user
  report, not checked with CLion 2026.x). `/cmake-build-*/` is in
  `.gitignore`; remove the profile under *File > New Projects Setup >
  Settings for New Projects > Build, Execution, Deployment > CMake*.
- **clang-tidy:** CLion runs its bundled clang-tidy, usually newer than the
  one in CI. From version 21 on, `portability-avoid-pragma-once` collides
  with `#pragma once`; from 23 on,
  `cppcoreguidelines-pro-bounds-avoid-unchecked-container-access` reports
  every `operator[]` (tested). Both checks are excluded by name, and the
  template is clean with every clang-tidy version listed in TOOLSET.md
  (tested). To match CI exactly, point CLion to the CI's clang-tidy binary.
- **C++ modules:** CLion reads module information only from `.ixx`,
  `.cppm` and `.mxx` files, hence `.cppm` for module interface units.
- **`.clang-format` and `.clang-tidy`** are read per directory, so the
  overrides of C packages apply in the IDE as well.

## VS Code

CMake Tools 1.17 and newer supports preset version 6 including workflow
presets. The clangd extension uses `.clangd`, which points to `build/dev`
([structure guide](structure.md#transient-directories)).

## Visual Studio

Not supported and not tested ([TOOLSET.md](../TOOLSET.md#platforms)).
Expected problems:

- **Schema version:** Microsoft documents preset support up to schema
  version 5 (Visual Studio 2022 17.5). If Visual Studio considers a presets
  file invalid, it falls back to its default configure presets. Whether
  newer releases read version 6 is not documented; check on first opening.
- **Preset integration** is off by default: *Tools > Options > CMake >
  General > Always use CMakePresets.json*.
- **Compiler flags:** `flags` and the presets that repeat its flags (`ci`,
  `asan`, `docs`, `fuzz`) set GCC/Clang flags in `CMAKE_CXX_FLAGS`, which
  MSVC does not accept as intended. MSVC needs presets of its own with
  `/W4 /permissive-`; its `/fsanitize` offers AddressSanitizer but no
  UndefinedBehaviorSanitizer. Use only `equals`/`notEquals` conditions in
  such presets, the only condition types CLion supports.
- **Fallback:** build from a Developer Command Prompt with
  `cmake --preset …`, or use VS Code with CMake Tools.

### Why schema version 6 {#schema-version}

[PRE-8](../spec/presets.md#pre-8): CI builds with
`cmake --workflow --preset ci`, and workflow presets exist only from
version 6 on. The Visual Studio problems are expected, not observed.

## vcpkg in any IDE

The IDE process needs `VCPKG_ROOT`. If it does not inherit the shell
environment, set it in a user preset's `environment` (tested;
[PRE-9](../spec/presets.md#pre-9), recipe in the
[vcpkg guide](vcpkg.md#recipes)).

## clang-tidy by hand

Run it from the build directory, as the preset `tidy` does through
`CMAKE_CXX_CLANG_TIDY`: `cd build/<preset> && run-clang-tidy -p .`.
Started from the source root (or from outside the tree), clang-tidy 20
ignores the `HeaderFilterRegex` of `.clang-tidy` altogether, even `.*`,
and reports no finding in a header, silently (tested).
`--config-file=.clang-tidy` or `--header-filter=` on the command line work
from anywhere.

## Sources

[CLion: CMake Presets](https://www.jetbrains.com/help/clion/cmake-presets.html),
[CLion: C++20 Modules](https://www.jetbrains.com/help/clion/support-for-c-20-modules.html),
[CLion: Clang-Tidy](https://www.jetbrains.com/help/clion/clang-tidy-checks-support.html),
[Visual Studio: CMake Presets](https://learn.microsoft.com/en-us/cpp/build/cmake-presets-vs),
[CMake Tools 1.17](https://devblogs.microsoft.com/cppblog/?p=33670).
