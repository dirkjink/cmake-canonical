# CMake Project Structure after P1204R0 – Guide

## Purpose and scope

This guide describes a CMake structure that adopts the package layout of P1204R0 (Canonical Project Structure) and resolves its friction with CMake. Every rule comes with its reason. Where a statement rests on a test of our own, it says "tested"; where it rests on the CMake documentation, the page is linked.

**Reference implementation:** the template `cmake-canonical`, a workspace with the library `libhello` and the program `hello`, and the nested workspace `workspaces/greet/` with the library `libgreet` and the program `greet` (section "Nested workspaces"). All code excerpts come from it.

**Test basis:** CMake 4.4.5 with the generators Ninja, Ninja Multi-Config and Unix Makefiles; GCC 13.3, GCC 14.2 and Clang 18.1 on Linux. macOS and Windows are not tested (section "Known limits"). The versions the template supports and tests today are listed in [TOOLSET.md](TOOLSET.md).

**Minimum version CMake 3.28.** Reason: the structure uses file sets (3.23), `PROJECT_IS_TOP_LEVEL` (3.21), `CMAKE_COMPILE_WARNING_AS_ERROR` (3.24), `block()` and presets from version 6 on (3.25). C++20 modules are no longer experimental from 3.28 on. The preset `tidy` needs CMake 3.30 ([TOOLSET.md](TOOLSET.md#build-tools)).

**Terms:**

- **Package:** a CMake project that can be configured, built, tested and installed on its own, with its own `project()`. It contains exactly one library or one program.
- **Workspace:** an optional superbuild that combines several packages with `add_subdirectory`.
- **Nested workspace:** a workspace in `workspaces/<name>/`: a group of packages that builds inside the repository and on its own, and that can later move into a repository of its own (section "Nested workspaces").
- **Build policy:** decisions of whoever builds: warnings, `-Werror`, static or shared, compiler cache.

## Principles

Five principles carry all further rules. Where a detailed rule is unclear, the principle decides.

1. **The package is the unit.** A package contains one library or one program and can be configured, built, tested and installed on its own.
   - *Reason:* P1204R0 asks for exactly that. A self-contained package can later move into a repository of its own without restructuring. Tests against the installation require that the package builds on its own.
2. **CMake is target-based.** Everything goes through `target_*` commands with an explicit `PUBLIC`, `PRIVATE` or `INTERFACE`. Directory-wide commands such as `include_directories` or `add_compile_options` do not occur.
   - *Reason:* usage requirements then travel to the consumers in a controlled way. Directory-wide commands also hit neighboring targets and embedded third-party projects.
3. **Build policy lives outside the packages.** Warnings, `-Werror`, static or shared and compiler caches are set in presets, not in a `CMakeLists.txt`.
   - *Reason:* this is decided by whoever builds, not by whoever writes the package. The packages thus need no shared `cmake/` directory. Whoever embeds a package does not inherit `-Werror`.
4. **The installation is the contract.** What is not installed is not part of the API.
   - *Reason:* only the installation enforces visibility boundaries. In the build tree, private headers are reachable too (tested). Functional tests therefore also run against the installation.
5. **Prove, don't assume.** Every rule is covered by the CMake documentation or by a test in the template. What could not be checked is listed in the section "Known limits".
   - *Reason:* several obvious assumptions turned out to be wrong or incomplete in testing. Examples are `CMAKE_DISABLE_IN_SOURCE_BUILD` and the role of `BYPRODUCTS` with Ninja.

## Directory structure at a glance

The workspace contains self-contained packages, a shared `CMakePresets.json` with the policy file it includes, and a single transient directory `build/`. Groups of packages that may later leave the repository live in nested workspaces below `workspaces/`. Between the packages there is exactly one kind of connection: the export name.

The program package uses the library exclusively through `hello::hello`; this name is the same in the workspace and after installation. The files in the workspace root:

```
workspace/
├── CMakeLists.txt            # superbuild: add_subdirectory per package, test switches
├── CMakePresets.json         # the workspace's presets: includes the policy, adds package options
├── CMakePresets.policy.json  # build policy; every preset inherits the vcpkg toolchain; same in every workspace
├── CONVENTION.md             # coding conventions for C and C++
├── SECURITY.md               # vulnerability reports; security measures in place
├── docs/                     # project documents, published as the docs site (mkdocs.yml)
│   ├── TOOLSET.md            # supported and tested tool versions
│   ├── THIRD_PARTY.md        # choice of source; submodules (third_party/, external/): inventory, rules, command sequences
│   ├── VCPKG.md              # vcpkg (enabled): setup, rules, recipes, SBOM and scan
│   ├── RELEASE.md            # releases: source archive, SBOM, SLSA provenance
│   └── cmake-project-structure-p1204r0-guide.md   # this guide
├── mkdocs.yml                # docs site
├── vcpkg.json                # vcpkg manifest: the workspace's dependencies
├── vcpkg-configuration.json  # vcpkg registry, pinned to a commit; overlay ports
├── osv-scanner.toml          # exceptions of the dependency scan
├── .clang-format             # formatting
├── .clang-tidy               # naming and language rules
├── .codespellrc              # spelling (US English)
├── .clangd                   # CompilationDatabase: build/dev
├── .editorconfig             # editor settings matching .clang-format
├── .gitattributes            # LF in every checkout
├── .gitignore                # /build/, /CMakeUserPresets.json, /vcpkg_installed/, …
├── .gitmodules               # only with submodules
├── .github/                  # CI workflows, Dependabot, issue forms, scripts
├── libhello/                 # library package (section "Package layout")
├── hello/                    # program package
├── workspaces/               # nested workspaces only (section "Nested workspaces")
│   └── greet/                # a workspace of its own: libgreet/, greet/, its presets and manifest
├── third_party/              # only with submodules: one directory per foreign dependency
├── external/                 # only with submodules: one directory per own repository used at a release
└── build/                    # transient, ignored
```

## Package layout after P1204R0

Every package follows the layout of [P1204R0](https://open-std.org/JTC1/SC22/WG21/docs/papers/2018/p1204r0.html) unchanged: headers and sources sit side by side in a subdirectory named like the package. Functional tests live in `tests/`.

```
libhello/                       # package root: only build and project metadata
├── CMakeLists.txt
├── cmake/
│   ├── libhello-config.cmake.in
│   └── libhello-api-docs.cmake # API reference with Doxygen
├── docs/
│   └── libhello.dox            # main page and namespaces of the API reference
├── fuzz/
│   ├── regression_main.cpp     # replays a fuzz target's corpus in every test run
│   └── corpus/<target>/
├── libhello/                   # source directory = include prefix
│   ├── hello.hpp               # #include <libhello/hello.hpp>
│   ├── hello.cpp
│   ├── hello.test.cpp          # unit test, its own executable
│   ├── version.hpp.in          # generated into the binary dir
│   ├── core/                   # section "Subdirectories"
│   ├── details/                # publicly visible details, installed
│   │   ├── format.hpp
│   │   ├── format.cpp
│   │   └── format.test.cpp
│   └── private/                # never installed
└── tests/                      # functional tests, own project()
    ├── CMakeLists.txt
    └── basics/
        └── driver.cpp
```

**The source directory is named like the package.** *Reason:* the include prefix `<libhello/…>` then follows directly from the directory structure. The package root stays free for metadata such as `CMakeLists.txt`, `README`, `LICENSE`, `cmake/` and `tests/`. Tools find the sources in a fixed place.

**No split into `include/` and `src/`.** *Reason:* P1204R0 gives four reasons. The split makes navigation harder, costs a nesting level and complicates generated code. Moreover, it does not cleanly separate public from private at all, and it does not fit modules. In CMake, the file set decides what is public anyway, not the directory.

**Always include with `<>` and the package prefix, also within the package.** *Reason:* `""` falls back to the system paths and can find a foreign header of the same name there. The prefix prevents name collisions after installation, for example with `utility.hpp`. Build tree and installation use the same include lines.

**`details/` for publicly visible implementation details.** These headers are installed but are no API promise. *Reason:* public headers often need helper types, which must therefore be installed as well. The directory name makes clear to consumers that they should not rely on them.

**`private/` for true internals.** These headers go into a `PRIVATE` file set and are never installed. *Reason:* proprietary or platform-specific code must not leak out. A `PRIVATE` file set is not installed even when `install()` names it (tested).

**File extensions:** `.hpp` for headers, `.cpp` for sources, `.cppm` for module interfaces, `.test.cpp` for unit tests and `.fuzz.cpp` for fuzz targets. File names are `lower_case` with `_` (CONVENTION.md, section 3). *Reason:* apart from the module extension, this is the P1204R0 convention. P1204R0 suggests `.mpp`, but CLion reads module information only from `.ixx`, `.cppm` and `.mxx` files ([CLion documentation](https://www.jetbrains.com/help/clion/support-for-c-20-modules.html)). CMake 4.4.5 lists `.cppm` in `CMAKE_CXX_SOURCE_FILE_EXTENSIONS`, so a `LANGUAGE` property is unnecessary; GCC 14 and Clang 18 build and test such a module (tested). The pattern `*.test.cpp` is unambiguous; `*-test.cpp` would also match `midterm-test.cpp`.

**`#pragma once` in every header, no include guards.** P1204R0 leaves this open; the template requires `#pragma once` (CONVENTION.md, section 3). *Reason:* GCC, Clang and MSVC support it, and guard names cannot collide.

**`cmake/` contains only the package's own files,** such as the template for the package configuration. *Reason:* shared helpers would tie the packages to the workspace and violate the first principle.

## Subdirectories

A package's sources may live in subdirectories. A subdirectory gets a `CMakeLists.txt` of its own only if it is included conditionally, though; all others are listed by the package's `CMakeLists.txt`.

```
libhello/libhello/
├── hello.hpp  hello.cpp  hello.test.cpp
├── core/                   # sub-namespace hello::core, listed centrally
│   ├── text.hpp            # #include <libhello/core/text.hpp>
│   ├── text.cpp
│   └── text.test.cpp
├── details/
├── private/
│   └── platform.hpp        # internal, never installed
├── posix/                  # included conditionally: own CMakeLists.txt
│   ├── CMakeLists.txt
│   ├── platform.cpp
│   └── platform.test.cpp
└── generic/                # alternative to posix/
    ├── CMakeLists.txt
    ├── platform.cpp
    └── platform.test.cpp
```

**Subdirectories for sub-areas, includes with the full path.** `core/` gives `<libhello/core/text.hpp>` and the namespace `hello::core`. *Reason:* P1204R0 keeps subdirectories on installation. With the package root as `BASE_DIRS`, `text.hpp` ends up under `include/libhello/core/` (tested). When directory and namespace run in parallel, every include reveals where the file lives.

**The namespace determines the directory, not the other way round.** Every namespace has exactly one place in the tree, but not every directory opens a namespace. The rules are in `CONVENTION.md`, section "Namespaces and directories":

1. The top-level namespace is the package name without `lib`: `hello`, for public and internal names.
2. A nested namespace only for a public part of the API, one level deep, in the subdirectory of the same name: `hello::core` in `core/`.
3. Directories that only sort by visibility or platform (`details/`, `private/`, `posix/`, `generic/`) open no namespace; their code is in `hello::details`. In a library with several areas, each area may have a second level named `details` (its internals) or `extension` (the API for those who implement, such as backends and plugins), and no other: `hello::core::details`, `hello::core::extension`. Another area's `details` or `extension` is named fully qualified.
4. No nested namespace is named like a well-known top-level namespace (`std`, `testing`, `util`, `fmt`).
5. Programs use a top-level namespace of their own: the program package name plus `_app`, in the template `hello_app`.

*Reason:*

- P1204R0 only requires that a library's namespaces, public and internal alike, start with the library name without `lib`. The paper says nothing about mapping subdirectories to nested namespaces. It names the directories `details/` and `private/`, but no namespace for them; `details` as a namespace is this convention's choice.
- The depth is limited because unqualified name lookup searches all enclosing namespaces from the inside out and stops at the first hit. Abseil (Tip of the Week #130) therefore considers it a mistake to mirror package paths in namespaces. Counter-check for rule 4 (tested): with an empty `hello::testing`, code in `hello` no longer finds the type `::testing::Fixture` ("'Fixture' is not a member of 'hello::testing'").
- `private/` cannot be mirrored at all: `namespace hello::private` fails with "namespace name required before 'private'" (tested), because `private` is a keyword.
- Rule 5 deliberately deviates from P1204R0, which allows programs a namespace named after the project, here also `hello`. Test: library and program both define `hello::helper()`, and the library calls it in `greet()`. In the shared build, `greet()` called the program's function (symbol interposition), without a warning; in the static build, the linker stops with "multiple definition" (both tested).
- The exception to rule 3 keeps the internals of a large library apart by area and marks the interfaces that are implemented rather than called. Its cost is the same capture rule 2 limits, so only two fixed names are allowed, and relative lookup fails loudly: inside `hello::core`, `details::helper()` finds `hello::core::details` and stops ("no member named 'helper' in namespace 'hello::core::details'", GCC and Clang, tested).
- Practice is divided (from our own knowledge, not verified): Boost mirrors directories (`boost/asio/ip/tcp.hpp` → `boost::asio::ip::tcp`), Abseil and LLVM do not (`absl/strings/str_cat.h` → `absl::StrCat`). The rule lies in between: directories may be deeper than namespaces, namespaces never deeper than one level, apart from an area's `details` and `extension`.

No tool checks these rules; they are review rules.

**Default: the package's `CMakeLists.txt` lists all files, including those from subdirectories.**

```cmake
target_sources(libhello
  PRIVATE
    libhello/hello.cpp
    libhello/core/text.cpp
    libhello/details/format.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libhello/hello.hpp
      libhello/core/text.hpp
      libhello/details/format.hpp
  ...)
```

*Reason:* what belongs to the library is in one place; one file suffices for an API review. None of the three traps further below can occur then.

**A `CMakeLists.txt` of its own only for conditionally included directories,** such as platform code or optional features.

```cmake
# package root
set(LIBHELLO_PLATFORM "auto" CACHE STRING "Platform implementation: auto, posix or generic")
set_property(CACHE LIBHELLO_PLATFORM PROPERTY STRINGS auto posix generic)
if(LIBHELLO_PLATFORM STREQUAL "auto")
  if(UNIX)
    set(libhello_platform posix)
  else()
    set(libhello_platform generic)
  endif()
elseif(LIBHELLO_PLATFORM MATCHES "^(posix|generic)$")
  set(libhello_platform ${LIBHELLO_PLATFORM})
else()
  message(FATAL_ERROR "LIBHELLO_PLATFORM must be auto, posix or generic, not '${LIBHELLO_PLATFORM}'")
endif()
add_subdirectory(libhello/${libhello_platform})
```

```cmake
# libhello/libhello/posix/CMakeLists.txt
target_sources(libhello PRIVATE platform.cpp)
libhello_add_unit_test(platform.test.cpp)
```

*Reason:* an `add_subdirectory` behind a condition switches the directory's sources and unit tests on or off together. In the template, `LIBHELLO_PLATFORM` chooses between `posix/` and `generic/`. With `generic`, its test runs instead of the POSIX test, and an invalid value stops with a clear message (tested). The `CMakeLists.txt` in the subdirectory is not installed, because only listed headers are installed (tested).

**The package root owns target, file sets and properties; subdirectories only add sources, header `FILES` and tests.** *Reason (tested):* whoever deviates from this runs into one of three traps.

- **Base directory of the file set:** according to [target\_sources](https://cmake.org/cmake/help/latest/command/target_sources.html), CMake takes the current source directory if no `BASE_DIRS` are given when a file set is first created.
  - If a subdirectory creates the file set first and the package adds the root afterwards, configuring stops because base dirs are nested.
  - If there is only the file set from the subdirectory, it is worse: everything builds without a message, but the header is installed as `include/core.hpp`, without the prefix.
- **Source file properties:** `set_source_files_properties(… PROPERTIES …)` in the subdirectory does not reach the target from the package root. Only with `TARGET_DIRECTORY libhello` does it take effect.
- **Directory-wide commands:** `add_compile_definitions()` in the subdirectory only applies to targets created there, so not to `libhello`. Under principle 2, such commands do not belong there anyway.

**Register unit tests through a function of the package.**

```cmake
function(libhello_add_unit_test source)
  if(NOT libhello_unit_tests)
    return()
  endif()
  file(RELATIVE_PATH test_name ${PROJECT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/${source})
  string(REGEX REPLACE "\\.cpp$" "" test_name "${test_name}")
  string(REPLACE "/" "." test_name "${test_name}")
  add_executable(${test_name} ${source})
  target_link_libraries(${test_name} PRIVATE libhello)
  add_test(NAME ${test_name} COMMAND ${test_name})
endfunction()
```

*Reason:* the path is relative to the calling directory, the target name relative to the package root. This gives `libhello.posix.platform.test`, with the same scheme as in the package root. The function checks the condition "only in the static build" in one place; in the shared build, `posix/` registers no unit test either (tested). It belongs to the package and is not a shared helper, so principle 1 holds.

**If a subdirectory needs dependencies, settings or consumers of its own, it becomes a package of its own.** *Reason:* a second target in the package would have to be taken into account in export and installation. As a package in the workspace, the existing rules apply unchanged.

## Naming

A package carries the `lib` prefix in its package, target and macro names, but not in the file name, the export or the namespace. Consumers therefore always see `hello::hello`, in the workspace as well as after installation.

| Element | Example | Mechanism | Reason |
| --- | --- | --- | --- |
| Package, directory, `project()` | `libhello` | – | The prefix shows the package type and leaves room for a program `hello` (P1204R0) |
| CMake target | `libhello` | `add_library(libhello)` | Unique in the workspace, does not collide with the program target `hello` |
| Library file | `libhello.a`, `libhello.so.0` | `OUTPUT_NAME hello` | Without this property, `liblibhello.a` results (tested) |
| Debug library | `libhellod.a` | `DEBUG_POSTFIX d` | With a multi-config installation, Release otherwise overwrites Debug (tested) |
| Export and alias | `hello::hello` | `EXPORT_NAME hello`, `NAMESPACE hello::`, `add_library(hello::hello ALIAS libhello)` | The same name in the build tree and after installation; consumer code does not change |
| `find_package` name | `libhello` | `libhello-config.cmake` | Matches the package name |
| Macros | `LIBHELLO_EXPORT`, `LIBHELLO_VERSION_STR` | `generate_export_header(BASE_NAME libhello)` | P1204R0: macros start with the full package name, free of collisions |
| Namespace, modules | `hello`, `hello.core` | – | P1204R0: without `lib`, as consumers call the package |
| Program namespace | `hello_app` | – | A top-level namespace of its own instead of the library's; otherwise a program function of the same name replaces the library's in the shared build (tested) |
| Unit test targets | `libhello.details.format.test` | derived from the file path | Unique and filterable with `ctest -R` |
| Functional test targets | `libhello-tests.basics` | project name + test directory | Clearly distinguishable from unit tests |
| Test switch | `LIBHELLO_BUILD_TESTS` | `option()` | Switchable per package, name starts with the package name |

**Programs carry no prefix** (`hello`) and no `DEBUG_POSTFIX`. *Reason:* a program is invoked by its name. An installation usually contains only one variant of it.

## Headers and file sets

A library has up to three file sets: `HEADERS` for public headers from the source tree, `generated` for generated headers from the binary dir and `private` for internals. The first two are installed, the third never.

```cmake
target_sources(libhello
  PRIVATE
    libhello/hello.cpp
    libhello/details/format.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libhello/hello.hpp
      libhello/details/format.hpp
  PUBLIC FILE_SET generated TYPE HEADERS
    BASE_DIRS ${PROJECT_BINARY_DIR}
    FILES
      ${PROJECT_BINARY_DIR}/libhello/export.hpp
      ${PROJECT_BINARY_DIR}/libhello/version.hpp)
# headers under libhello/private/ would go into:
#   PRIVATE FILE_SET private TYPE HEADERS BASE_DIRS ${PROJECT_SOURCE_DIR} FILES ...
```

**Public headers: `PUBLIC FILE_SET HEADERS` with `BASE_DIRS` = package root.** *Reason:* `BASE_DIRS` determines two things: the include path in the build tree and the relative path on installation. With the package root as base, `<libhello/hello.hpp>` works in both cases. `install(TARGETS … FILE_SET HEADERS)` then installs the headers without an additional `install(FILES)`.

**Generated headers: a second file set `generated` with `BASE_DIRS` = binary dir.** The files are written to `${PROJECT_BINARY_DIR}/libhello/`. *Reason:* according to [target\_sources](https://cmake.org/cmake/help/latest/command/target_sources.html), the base dirs of a file set must not be nested. If `build/` lies below the source tree, a shared file set for source and binary dir stops at configure time (tested). Two file sets work, and the subfolder `libhello/` keeps the prefix.

**Private headers: `PRIVATE FILE_SET private`.** *Reason:* the headers then visibly belong to the target, for IDEs and for dependencies. They are not installed, even if `install()` names them (tested). A neighboring package in the workspace still reaches them; see "Workspace".

**List headers explicitly, no `file(GLOB)`.** *Reason:* a new public header is an API decision and should be visible in the diff. With explicit lists, CMake regenerates reliably.

**Generate content that depends only on the configuration at configure time.** `configure_file` and `generate_export_header` are there for that. *Reason:* the file then exists from the first configure on, for IDEs and clangd. It needs no rule in the build graph.

**Generate content that only arises during the build with `add_custom_command(OUTPUT …)`** and add the file to the file set `generated`. *Reason (tested):*

- `add_custom_command(OUTPUT)` generates the file only when needed. A second build without changes reports "no work to do".
- An `add_custom_target` that writes the file runs on every build. With and without `BYPRODUCTS`, it recompiles every including file.
- Without `BYPRODUCTS`, Ninja fails as soon as another rule points to the file via `DEPENDS`: "missing and no known rule to make it". Makefiles build through in this case. According to [add\_custom\_target](https://cmake.org/cmake/help/latest/command/add_custom_target.html), Ninja requires a build rule of its own for every generated file another rule depends on.
- A header that is only included does not fail even without a declaration. CMake then does not add it to the dependency graph at all.

## Library package: the CMakeLists.txt

A library's `CMakeLists.txt` has a fixed order: version, in-source guard, `project()`, test switch and options, target, generated files, sources, requirements, unit tests, fuzz targets, conditional subdirectories, API reference, installation, functional tests. File sets, installation, tests and fuzz targets have sections of their own; this one covers the rest.

**1. Version range instead of a fixed minimum version.**

```cmake
cmake_minimum_required(VERSION 3.28...4.4)
```

*Reason:* the syntax `<min>...<max>` only requires 3.28, but in newer versions sets all policies up to 4.4 to NEW. CMake 4.0 removed compatibility with versions before 3.5; a version range avoids such breaks in the future.

**2. In-source guard before `project()`.**

```cmake
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
```

*Reason:* in this layout, an in-source build puts `export.hpp` and `version.hpp` right next to the real headers (tested). There they are hard to tell apart and easily end up in a commit. Before `project()`, the run fails before CMake looks for the compiler. `CMAKE_CURRENT_*` instead of `CMAKE_*` also works when the package is included with `add_subdirectory`.

**3. `project()` with version.**

```cmake
project(libhello VERSION 0.1.0 LANGUAGES CXX)
```

*Reason:* the one version feeds `SOVERSION`, `version.hpp` and the package version for `find_package`.

**4. Test switch.**

```cmake
if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(LIBHELLO_BUILD_TESTS "Build libhello unit and functional tests" ${PROJECT_IS_TOP_LEVEL})
```

*Reason:* built on its own, a package tests itself. Whoever includes it with `add_subdirectory` or FetchContent does not build the tests along. The workspace sets the switch to `ON` explicitly.

**5. Target without a type and with explicit properties.**

```cmake
add_library(libhello)
add_library(hello::hello ALIAS libhello)
set_target_properties(libhello PROPERTIES
  OUTPUT_NAME               hello
  EXPORT_NAME               hello
  DEBUG_POSTFIX             d
  VERSION                   ${PROJECT_VERSION}
  SOVERSION                 ${PROJECT_VERSION_MAJOR}
  CXX_VISIBILITY_PRESET     hidden
  VISIBILITY_INLINES_HIDDEN ON)
```

*Reason:*

- Without a type, `BUILD_SHARED_LIBS` from the preset decides whether static or shared results. The package does not fix this.
- `hidden` exports only symbols marked `LIBHELLO_EXPORT`. On Linux, the same visibility then applies as with Windows DLLs, and accidental ABI promises disappear.
- `SOVERSION` = major version, matching the package compatibility `SameMajorVersion`.
- The naming properties are explained in the section "Naming".

**6. Generated files into the binary dir.**

```cmake
generate_export_header(libhello
  BASE_NAME        libhello
  EXPORT_FILE_NAME ${PROJECT_BINARY_DIR}/libhello/export.hpp)
configure_file(libhello/version.hpp.in ${PROJECT_BINARY_DIR}/libhello/version.hpp @ONLY)
```

*Reason:* generated files do not belong in the source tree. The subfolder `libhello/` keeps the include prefix.

**7. Language standard as a requirement, not as a global variable.**

```cmake
target_compile_features(libhello PUBLIC cxx_std_20)
if(NOT BUILD_SHARED_LIBS)
  target_compile_definitions(libhello PUBLIC LIBHELLO_STATIC_DEFINE)
endif()
```

*Reason:* `cxx_std_20` as a `PUBLIC` requirement travels to every consumer, also after installation. `CMAKE_CXX_STANDARD` would only apply in the package's own build. `LIBHELLO_STATIC_DEFINE` keeps consumers of a static library on Windows from seeing `dllimport`; this is not tested.

**8. API reference as an option of the package.**

```cmake
option(LIBHELLO_BUILD_API_DOCS "Add the target libhello_api_docs (requires Doxygen)" OFF)
...
if(LIBHELLO_BUILD_API_DOCS)
  include(cmake/libhello-api-docs.cmake)
endif()
```

*Reason:* Doxygen is needed only for the docs site; the preset `docs` switches the option on. The file belongs to the package (principle 1). It reads the public headers, the generated ones included, and `docs/libhello.dox`, and fails on every undocumented element of the public API (CONVENTION.md, section 8).

## Program package

A program package separates `main()` from the rest: everything else lives in an `OBJECT` library that the program and its unit tests link against. Layout, include rules and in-source guard apply as for the library.

```cmake
if(NOT TARGET hello::hello)
  find_package(libhello 0.1 CONFIG REQUIRED)
endif()

add_library(hello_objects OBJECT)
target_sources(hello_objects
  PRIVATE hello/utility.cpp
  PUBLIC FILE_SET HEADERS BASE_DIRS ${PROJECT_SOURCE_DIR} FILES hello/utility.hpp)
target_compile_features(hello_objects PUBLIC cxx_std_20)
target_link_libraries(hello_objects PUBLIC hello::hello)

add_executable(hello hello/hello.cpp)
target_link_libraries(hello PRIVATE hello_objects)

if(APPLE)
  set(hello_rpath_origin @loader_path)
else()
  set(hello_rpath_origin $ORIGIN)
endif()
file(RELATIVE_PATH hello_bin_to_lib ${CMAKE_INSTALL_FULL_BINDIR} ${CMAKE_INSTALL_FULL_LIBDIR})
set_target_properties(hello PROPERTIES INSTALL_RPATH ${hello_rpath_origin}/${hello_bin_to_lib})
install(TARGETS hello)
```

**Everything except `main()` into an `OBJECT` library.** *Reason:* a test executable cannot link against another executable; unit tests would otherwise need a second compilation of the same sources. The object library delivers the object files directly to the program and the tests. A program exports nothing, so there are no export costs.

**Header file set `PUBLIC` on the object library.** *Reason:* `main()` and the unit tests both need the include path `<hello/…>`. The headers are not installed, because only the program is installed.

**Obtain the library through `hello::hello` and `if(NOT TARGET …)`.** *Reason:* in the workspace, the alias already exists; built on its own, the target comes from the installation via `find_package`. The consumer code is identical in both cases (tested).

**Relative `INSTALL_RPATH`.** *Reason:* CMake removes the build RPATH on installation. The installed program therefore did not find `libhello.so.0`; this only showed up in the test against the installation. With `$ORIGIN/../lib` it runs, even after moving the whole installation (tested). `file(RELATIVE_PATH)` takes differing `CMAKE_INSTALL_LIBDIR` values such as `lib64` into account. `@loader_path` for macOS is not tested.

## Tests

There are two kinds of tests with separate tasks. Unit tests check internals and live next to the code. Functional tests check only the public API and also run against the installation.

|  | Unit tests | Functional tests |
| --- | --- | --- |
| Location | `*.test.cpp` next to the tested code | `tests/<name>/` in the package root |
| Sees | internals too, e.g. `details/` | only the public API |
| Project | part of the package project | own `project()` |
| Links against | `libhello` or `hello_objects` | `hello::hello` from the build tree or the installation |
| Runs for libraries | only in the static build | static and shared |

**Every unit test is an executable of its own; exit code 0 means success.** The files are listed explicitly, the target names derived from the path.

```cmake
# package root; libhello_add_unit_test() is defined in section "Subdirectories"
libhello_add_unit_test(libhello/hello.test.cpp)
libhello_add_unit_test(libhello/core/text.test.cpp)
libhello_add_unit_test(libhello/details/format.test.cpp)
```

*Reason:* P1204R0 puts unit tests directly next to the tested module, which keeps both together when changing them. CTest only evaluates the exit code, so a test framework is optional. Explicit lists instead of `file(GLOB)` for the same reason as with headers.

**Unit tests of libraries run only in the static build.** *Reason:* with `hidden` visibility, a shared library does not export its internals. The unit test for `details::decorate` then fails with "undefined reference" (tested). Functional tests use only exported symbols and run in both variants. The preset `dev` builds static, `shared` builds shared.

**Alternative for pure shared libraries: the `OBJECT` pattern.** The sources then live in an object library that library and unit tests link against. *Reason:* this also works in the shared build (tested). Without `OBJECTS DESTINATION`, CMake exports the object library as `INTERFACE IMPORTED` and installs no `.o` files (tested). The price: a second target per library, PIC and `libhello_EXPORTS` by hand, dependencies spread over two targets. This only pays off if the library never exists as a static one, as with plugins.

**Functional tests are a project of their own in `tests/`, one subdirectory per test.**

```cmake
cmake_minimum_required(VERSION 3.28...4.4)
# in-source guard as in every project() file
project(libhello-tests LANGUAGES CXX)
if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
if(NOT TARGET hello::hello)
  find_package(libhello 0.1 CONFIG REQUIRED)
endif()
```

*Reason:* the same test project runs in the build tree and against an installation, without code changes (tested, static and shared). Against the installation, errors show up that are invisible in the build tree. In the template, these were a missing RPATH and access to private headers.

**Functional tests for programs call the program.** In the build tree through `$<TARGET_FILE:hello>`, built on its own through `find_program`, checked with `PASS_REGULAR_EXPRESSION`. *Reason:* the generator expression is also right in multi-config trees, where the program lies under `Debug/` or `Release/`. A fixed path such as `${CMAKE_BINARY_DIR}/hello` would break there.

**Every test opens with a rationale block** (`What is tested:`, `Success criteria:`, `Why it matters:`), a test of a program in CMake as `#` comments above `add_test`. *Reason:* the test-evidence page of the docs site is generated from these blocks and a real test run; CI fails on a test without one (CONVENTION.md, section 9).

**Fuzz targets are registered through a second function of the package.** A fuzz target is a `*.fuzz.cpp` next to the code, like a unit test, and defines libFuzzer's entry point `LLVMFuzzerTestOneInput`.

```cmake
libhello_add_fuzz_target(libhello/core/text.fuzz.cpp)   # target libhello.core.text.fuzz
```

*Reason:* the same source runs in two ways. In every static test run and with every compiler, it is linked with `fuzz/regression_main.cpp` and replays the empty input and its corpus `fuzz/corpus/<target>/` as the test `libhello.core.text.fuzz`. With `LIBHELLO_FUZZING` (preset `fuzz`, Clang only), it becomes a libFuzzer executable that the nightly Fuzz workflow runs with ASan and UBSan. The name is derived from the path, as for unit tests; the rules for the code are in CONVENTION.md, section 9.

**CI additionally builds every package on its own and tests against the installation.** *Reason:* only this step uncovers includes of a neighboring package's private headers; in the workspace they compile (tested). `.github/scripts/standalone-build.sh` does it for every package the layout discovery finds, in build order, with the manifest of the package's workspace and a prefix per workspace (section "Nested workspaces").

## Installation and package export

An installed library provides a CMake package that `find_package(libhello)` finds and that provides the imported target `hello::hello` with all usage requirements. The installation is relocatable and can hold Debug and Release side by side.

```cmake
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

install(TARGETS libhello EXPORT libhello-targets
  FILE_SET HEADERS
  FILE_SET generated)
install(EXPORT libhello-targets
  NAMESPACE   hello::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libhello)
configure_package_config_file(cmake/libhello-config.cmake.in
  ${PROJECT_BINARY_DIR}/libhello-config.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libhello)
write_basic_package_version_file(${PROJECT_BINARY_DIR}/libhello-config-version.cmake
  COMPATIBILITY SameMajorVersion)
install(FILES
    ${PROJECT_BINARY_DIR}/libhello-config.cmake
    ${PROJECT_BINARY_DIR}/libhello-config-version.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libhello)
```

The template of the package configuration:

```cmake
@PACKAGE_INIT@
include(CMakeFindDependencyMacro)
# public dependencies of libhello, e.g. find_dependency(fmt 10)
include("${CMAKE_CURRENT_LIST_DIR}/libhello-targets.cmake")
check_required_components(libhello)
```

**Export instead of handwritten find modules.** *Reason:* `install(EXPORT)` writes include paths, language standard, definitions and dependencies from the target properties. None of it has to be maintained twice.

**Install headers through the file sets.** *Reason:* the structure under `include/` follows the base dirs automatically. A separate `install(DIRECTORY)` could accidentally take `private/` or source files along.

**`SameMajorVersion` as compatibility.** *Reason:* this matches `SOVERSION` = major version: a new major version means an ABI break, everything below is compatible.

**Public dependencies through `find_dependency` in the configuration.** *Reason:* the exported target refers to their targets. Without `find_dependency`, `find_package(libhello)` fails at the consumer on unknown targets.

**`GNUInstallDirs` for all destination paths.** *Reason:* distributions use different paths, such as `lib` or `lib64`. The variables follow the platform, and the RPATH computation in the program package uses the same values.

**`DEBUG_POSTFIX d` on every library.** *Reason (tested):* without a postfix, Debug and Release install the same `lib/libhello.a`. Afterwards, `libhello-targets-debug.cmake` and `-release.cmake` pointed to the same Release file, and a Debug consumer silently linked against Release. With the postfix, Debug links against `libhellod.a` and Release against `libhello.a`.

**No absolute paths in the link interface.** *Reason:* according to [target\_link\_libraries](https://cmake.org/cmake/help/latest/command/target_link_libraries.html), populating `INTERFACE_LINK_LIBRARIES` with absolute paths is not advisable. Dependencies are always given as targets; then the installation stays relocatable.

**Install staging per preset.** The `installDir` field of every preset points to `build/<preset>-install`. *Reason:* `cmake --install build/dev` then needs no `--prefix`. The tests against the installation find their target in a fixed place, and nothing ends up in `/usr/local` by accident.

## Workspace and dependencies between packages

The workspace is a pure superbuild: it combines the packages and switches on their tests, nothing more. No package depends on the workspace; each can be built on its own (tested).

```cmake
cmake_minimum_required(VERSION 3.28...4.4)
# in-source guard as in every project() file
project(hello-workspace VERSION 0.1.0 LANGUAGES CXX)   # the release version

include(CTest)

set(LIBHELLO_BUILD_TESTS ON)
set(HELLO_BUILD_TESTS ON)

add_subdirectory(workspaces/greet)   # nested workspaces first
add_subdirectory(libhello)           # producers before consumers
add_subdirectory(hello)
```

**The workspace version is the release version.** The tag `vX.Y.Z` and `version-semver` in `vcpkg.json` must match it; the packages keep their own versions ([RELEASE.md](RELEASE.md)).

**The top-level `CMakeLists.txt` contains no targets.** *Reason:* a target in the workspace would be part of no package and would be lost when a package is split off.

**`include(CTest)` in the workspace, test switches as normal variables.** *Reason:* the packages call `include(CTest)` only when they are top level. With policy CMP0077 (NEW from minimum version 3.13 on), `option()` takes over a normal variable set beforehand. This way the workspace switches the tests on without touching the cache.

**Include producers before consumers.** *Reason:* `if(NOT TARGET hello::hello)` only takes effect if `libhello` has already been processed. Otherwise `hello` looks for an installation via `find_package` and finds none or an outdated one. Nested workspaces come before the root's own packages: their packages may be producers of the root's, never consumers (section "Nested workspaces", rule R5).

**Packages refer to each other only through export names.** A package uses `hello::hello`, never `libhello`, a path or a variable of another package. *Reason:* only the export name exists in the workspace and after installation alike. Anything else ties the package to the workspace.

**No shared CMake helpers between packages.** Cross-cutting concerns go through presets. *Reason:* an `include(../cmake/…)` would make every package depend on the workspace and violate the first principle.

**Limit: private headers are reachable in the workspace.** A package's include path is its root, so a neighboring package also reaches `<libhello/private/…>` (tested). Only the standalone build against the installation fails. *Handling:* plan this build as a CI step. A workaround is possible: copy public headers with `configure_file(COPYONLY)` into a staging directory and export only that. It works (tested), but costs a CMake rerun on every header change, and consumers compile against copies. The template therefore does not use it.

## External dependencies

External dependencies preferably come prebuilt through `find_package`: from distribution packages or from vcpkg, which the template has enabled (subsection "Package manager: vcpkg"). If a dependency has to be built from source in the workspace, there are two ways: FetchContent or a Git submodule (subsection "Source code as a Git submodule"). Both need the same measures against the build policy from the presets: `SYSTEM` and a `block()`.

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

**Public external dependencies are listed in the package configuration.** One `find_dependency()` per dependency in `libhello-config.cmake.in`. *Reason:* see "Installation and package export"; without it, `find_package(libhello)` fails at the consumer.

### Source code as a Git submodule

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

### Package manager: vcpkg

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

**Rule V1: One manifest per workspace, none per package.** The root has one, and so has every nested workspace; a package built on its own uses the manifest of its enclosing workspace. *Reason (tested):* there is one version per dependency, as with submodules. Built on its own, a package finds the dependency only with `-DVCPKG_MANIFEST_DIR=<enclosing workspace>`. In a build of the whole repository only the root manifest takes effect, so it covers every nested one (section "Nested workspaces", check C5).

**Rule V2: Pin the registry in `vcpkg-configuration.json`, not with `builtin-baseline`.** Updates with `vcpkg x-update-baseline` as a commit of their own. *Reason (tested):* with a Git registry, vcpkg fetches the registry itself, so any vcpkg clone suffices, even a shallow one. `builtin-baseline`, in contrast, reads the history of the clone in `VCPKG_ROOT`; a shallow clone then fails with "failed to `git show` versions/baseline.json".

**Rule V3: Packages know only `find_package` and export names,** in the form `if(NOT TARGET …) find_package(…)` as with submodules (rule 8). *Reason (tested):* switching on changed no package file; adding a dependency changed only `find_package`, `target_link_libraries` and `find_dependency`. The dependencies come prebuilt as imported targets with system includes; `block()` and `SYSTEM` are not needed. `ci` with `-Werror` (and `-std=c++20`), `tidy`, `asan`, `shared` and `multi` are green; multi-config links `libfmtd.a` in Debug and `libfmt.a` in Release.

**Rule V4: An exported library calls `find_dependency` in its package configuration.** *Reason (tested):* consumers of the installation need the dependency themselves, as with submodules (rule 10).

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

## Presets and build policy

The build policy lives in one file, `CMakePresets.policy.json`, which every workspace's `CMakePresets.json` includes and which is the same, byte for byte, in every workspace. Three hidden building blocks provide what is shared: `base` (generator, directories, `CMAKE_CXX_EXTENSIONS=OFF`), `vcpkg` (toolchain, inherited by `base`) and `flags` (warnings). The visible presets combine them into concrete builds. `CMakePresets.json` adds only what names packages: the presets `docs` and `fuzz` with the packages' options.

| Preset | Generator | Configuration | Library | Tests | Purpose |
| --- | --- | --- | --- | --- | --- |
| `dev` | Ninja | Debug | static | unit + functional | daily work, clangd |
| `shared` | Ninja | Debug | shared | functional | checks exports and RPATH |
| `ci` | Ninja | Release | static | unit + functional | CI with `-Werror` and no absolute paths in the objects, as a workflow |
| `multi` | Ninja Multi-Config | Debug + Release | static | unit + functional | both configurations in one tree |
| `tidy` | Ninja | Debug | static | – | clang-tidy on every compiled file; in a pull request only on the affected files (`CONVENTION.md`, section 10) |
| `asan` | Ninja | Debug | static | unit + functional | AddressSanitizer + UndefinedBehaviorSanitizer |
| `docs` | Ninja | Debug | static | unit + functional | coverage, JUnit report and API reference for the docs site, as a workflow |
| `fuzz` | Ninja | Debug | static | – | Clang only: fuzz targets as libFuzzer executables |

```json
{
  "name": "base", "hidden": true,
  "inherits": ["vcpkg"],
  "generator": "Ninja",
  "binaryDir": "${sourceDir}/build/${presetName}",
  "installDir": "${sourceDir}/build/${presetName}-install",
  "cacheVariables": { "CMAKE_EXPORT_COMPILE_COMMANDS": "ON", "CMAKE_CXX_EXTENSIONS": "OFF" }
},
{
  "name": "flags", "hidden": true,
  "cacheVariables": { "CMAKE_CXX_FLAGS": "-Wall -Wextra -Wpedantic -Wconversion -Wdate-time" }
},
{
  "name": "ci", "inherits": ["base", "flags"],
  "cacheVariables": {
    "CMAKE_CXX_FLAGS": "-Wall -Wextra -Wpedantic -Wconversion -Wdate-time -ffile-prefix-map=${sourceDir}/=",
    "CMAKE_BUILD_TYPE": "Release",
    "BUILD_SHARED_LIBS": "OFF",
    "CMAKE_COMPILE_WARNING_AS_ERROR": "ON"
  }
}
```

`ci`, `asan`, `docs` and `fuzz` repeat the warning flags of `flags`, because a preset cannot append to `CMAKE_CXX_FLAGS`, only replace it. `ci` adds the prefix map for reproducible builds (CONVENTION.md, section 2).

**Shared settings in hidden base presets.** *Reason:* generator, directories and warnings are stated once. A new preset inherits them and names only what differs.

**Warnings through `CMAKE_CXX_FLAGS` in the preset, not in the packages.** *Reason:* the warning level is chosen by whoever builds. Packages without warning logic of their own stay self-contained, and consumers inherit no warnings. The downside: the flags also hit dependencies built from source (FetchContent, submodules), see "External dependencies".

**`-Werror` only in the preset `ci`, through `CMAKE_COMPILE_WARNING_AS_ERROR`.** *Reason:* local builds stay buildable when a new compiler brings new warnings. The variable is a CMake mechanism instead of a raw flag. As an escape hatch there is `cmake --compile-no-warning-as-error`.

**Static and shared as separate presets.** *Reason:* `BUILD_SHARED_LIBS` decides the library type at configure time. Only a tree of its own per variant tests both. The RPATH error only became visible with a shared build against the installation.

**CI through workflow presets.** `cmake --workflow --preset ci` configures, builds and tests in one call; `multi` and `docs` work the same way. *Reason:* CI needs no script of its own for these steps, and exactly the same runs locally.

**Personal settings in `CMakeUserPresets.json`.** The file is ignored and can inherit from `CMakePresets.json`. Example for ccache:

```json
{ "version": 6,
  "configurePresets": [ { "name": "dev-ccache", "inherits": "dev",
      "cacheVariables": { "CMAKE_CXX_COMPILER_LAUNCHER": "ccache" } } ] }
```

*Reason:* compiler cache, own build paths or local toolchains are decisions of individual developers. Tested: the second build gives 8 of 8 cache hits; the cache is under `~/.cache/ccache`.

**Ninja job pools as cache variables in the preset.** For example `CMAKE_JOB_POOLS=link=1` and `CMAKE_JOB_POOL_LINK=link`. *Reason:* a limit for parallel link steps with LTO or scarce RAM depends on the machine. Tested: all 6 link steps land in the pool; Makefiles ignore the variables with a warning.

**Presets apply only to the directory the file is in.** Single packages are built from the command line, with `-B build/<package>`; packages have no presets. *Reason:* presets of their own per package would duplicate the build policy. A workspace has presets: the root, and every nested workspace, which must build with them on its own before it moves out.

**The policy in `CMakePresets.policy.json`, identical in every workspace; package options in the workspace's `CMakePresets.json`.**

```json
{
  "version": 6,
  "include": ["CMakePresets.policy.json"],
  "configurePresets": [
    { "name": "docs", "inherits": ["docs-policy"],
      "cacheVariables": { "LIBHELLO_BUILD_API_DOCS": "ON", "LIBGREET_BUILD_API_DOCS": "ON" } },
    { "name": "fuzz", "inherits": ["fuzz-policy"],
      "cacheVariables": { "LIBHELLO_FUZZING": "ON" } }
  ],
  "buildPresets": [
    { "name": "docs", "configurePreset": "docs", "targets": ["all", "libhello_api_docs", "libgreet_api_docs"] },
    { "name": "fuzz", "configurePreset": "fuzz" }
  ]
}
```

The policy file holds `base`, `vcpkg`, `flags`, the presets `dev`, `shared`, `ci`, `multi`, `tidy` and `asan` with their build, test and workflow presets, and the hidden blocks `docs-policy` and `fuzz-policy` with the flags of `docs` and `fuzz`. The workspace file defines `docs` and `fuzz` with their build, test and workflow presets. *Reason:* a nested workspace needs the same policy as the root; one file copied byte for byte is checked exactly (check C2), a copy of the whole presets file could only be compared by telling package variables apart by name. `docs` and `fuzz` cannot live in the policy file: a preset may refer only to presets of its own file or of files it includes, and CMake stops with "is not reachable from the preset's file" when a test preset `docs` there names the configure preset `docs` of the including file (tested, CMake 4.5.1). The root builds the nested workspaces too, so its file also names their packages' options. A project without `workspaces/` may keep a single `CMakePresets.json` (section "Nested workspaces", "Backward compatibility").

## Nested workspaces

A nested workspace is a group of packages in `workspaces/<name>/` that builds inside the repository and on its own, and that can later move into a repository of its own with its history: a DSL library and its compiler program, for example. Without the container, such a group at the root could not be told from a program package. Its dependencies would be declared only in the root. Whether it stands on its own would be a convention, because CMake has no sandbox. The rules below make it a directory kind of its own, give it its own markers, and a checker verifies them. The decisions and the options that were rejected are in the [decision record 0001](decisions/0001-nested-workspaces.md).

```
repository/
├── CMakeLists.txt              # adds workspaces/greet first, then its own packages
├── CMakePresets.json           # includes the policy; docs/fuzz options of every package it builds
├── CMakePresets.policy.json    # the build policy
├── vcpkg.json                  # superset of every nested manifest
├── vcpkg-configuration.json    # the registry pin
├── libhello/  hello/           # the root's packages
└── workspaces/                 # nested workspaces, nothing else
    └── greet/                  # the name the repository gets after extraction
        ├── CMakeLists.txt      # project() and add_subdirectory(), no targets
        ├── CMakePresets.json   # includes the policy; LIBGREET_BUILD_API_DOCS
        ├── CMakePresets.policy.json   # byte-identical copy of the root's
        ├── vcpkg.json          # what greet's packages need; "name": "greet"
        ├── vcpkg-configuration.json   # the same pin as the root
        ├── libgreet/           # library package, export greet::greet
        └── greet/              # program package, uses greet::greet
```

**R1: Four kinds of directory.** A *workspace* is the repository root or a directory directly below `workspaces/`. A *package* is a directory directly below a workspace whose `CMakeLists.txt` calls `project()`. A *sub-area* is every other directory inside a package (`libhello/libhello/core/`, `tests/`). *Special* directories are neither packages nor workspaces: `docs/`, `third_party/`, `external/`, `build/`, `workspaces/`, `vcpkg-ports/` (overlay ports, VCPKG.md rule V6) and every directory whose name starts with `.` (tool settings such as `.github/`). *Reason:* every directory then has exactly one kind, so tools can find the packages by rule instead of by a list kept by hand.

**R2: Nested workspaces live in `workspaces/<name>/`, and nothing else does.** `<name>` is the name the repository would have after extraction. Packages carry no marker of autonomy in their name: every package is self-contained by definition, and the `lib` prefix denotes the kind of package, not its autonomy. *Reason:* the container separates a group that may leave from a program package at the root. It mirrors `external/`: `external/` holds self-contained units from outside (submodules, [THIRD_PARTY.md](THIRD_PARTY.md)), `workspaces/` holds self-contained units from inside that may leave. A workspace that was extracted and is included again as a submodule moves from `workspaces/<name>/` to `external/<name>/`.

**R3: The marker files decide; names and paths are only a readable copy.** A workspace always has a `CMakeLists.txt` that adds its packages with `add_subdirectory()` and defines no targets, and a `CMakePresets.json`. For a nested workspace both are required in every case. `CMakePresets.json` is the one unconditional marker that tells a workspace from a package: a package never has one. Two further markers are conditional (see "Backward compatibility" below): `CMakePresets.policy.json` once `workspaces/` exists, and `vcpkg.json` with `vcpkg-configuration.json` when the root uses vcpkg. A package has a `CMakeLists.txt` with `project()` and none of the other files. Like the root, a workspace's `CMakeLists.txt` may also hold the in-source guard, `include(CTest)` (in a nested workspace only when `PROJECT_IS_TOP_LEVEL`) and the test switches of its packages. *Reason:* a workspace must build on its own with the same policy; a package builds with the presets of its workspace.

**R4: One manifest per workspace, none per package.** Each workspace declares the third-party dependencies of its packages in its own `vcpkg.json`, test-only ones in a feature, as in the root. A package built on its own sets `VCPKG_MANIFEST_DIR` to its enclosing workspace (VCPKG.md, rule V1). The root manifest requests every port, feature and override a nested manifest requests. Every workspace pins the same registry (`default-registry`, `registries`). A nested manifest's `name` is `<name>` with `_` replaced by `-` (vcpkg allows only lowercase letters, digits and hyphens, tested). *Reason:* the vcpkg toolchain reads the manifest of the top-level source directory only. A nested manifest takes effect when that workspace is built on its own, and is ignored in a build of the whole repository, which installs what the root manifest requests; overrides, too, count only in the top-level manifest. vcpkg does not look for `vcpkg-configuration.json` in parent directories: without one next to the manifest, it took the ports from the `VCPKG_ROOT` checkout instead of the pinned registry (tested). The extraction unit is the workspace, not the package, so the package needs no manifest of its own. A package that must be able to leave alone goes into a nested workspace of its own.

**R5: A nested workspace depends only on itself.** A package inside `workspaces/<name>/` uses only packages of the same nested workspace and ports of its own `vcpkg.json`. Packages outside may consume its packages, through their export names; the root adds the nested workspace before its own packages. *Reason:* after the extraction, nothing else is there. The standalone build in CI installs every workspace into a prefix of its own, and a nested package sees only its workspace's prefix, so such a dependency fails the build.

**R6: Paths stay inside the directory.** The CMake files of workspaces and packages never use `CMAKE_SOURCE_DIR` or `CMAKE_BINARY_DIR`, never a `../` path and never `include()` a file from outside their directory; sources never `#include "../…"`. *Reason:* in a build of the whole repository, `CMAKE_SOURCE_DIR` and `CMAKE_BINARY_DIR` point to the root, not to the workspace or package; a path that leaves the directory breaks when the directory moves. `PROJECT_SOURCE_DIR`, `PROJECT_BINARY_DIR` and the `CMAKE_CURRENT_*` variables are right in both builds.

**R7: One level.** A nested workspace contains no `workspaces/`. *Reason:* one level covers the case; deeper nesting would need a rule for which root's manifest and presets apply.

**R8: The extraction unit is `workspaces/<name>/`.** Either repeatably on a branch, `git subtree split --prefix=workspaces/<name> -b <branch>`, or once in a fresh clone, `git filter-repo --subdirectory-filter workspaces/<name>/`. Neither tool follows renames: create the nested workspace *before* code lands in it. A package moved in later loses its extractable history; with `git filter-repo`, the old and the new path must both be given. The repository-wide files (`.clang-format`, `.clang-tidy`, `.editorconfig`, `.gitignore`, the CI workflows) are copied into the new repository by hand; the workspace's presets, manifest and pin are already there.

### Checks

`.github/scripts/check-layout.cmake` checks the rules in CMake's script mode, without a tool of its own. It reads manifests with `string(JSON)` (CMake 3.19, within the range `3.28...4.4`). Workspaces and packages come from `.github/scripts/layout.cmake`, the one discovery that the CI matrix, the standalone build, `tidy-changed.py`, the test-evidence page, the SBOM, the coverage filters, the API references and the list of fuzz targets use as well. It lists files with `git ls-files --cached --others --exclude-standard`, so ignored build output never counts, and it therefore needs a git checkout.

| Check | What fails |
| --- | --- |
| C1 | a workspace without one of its markers; a file directly in `workspaces/`; a target defined in a workspace's `CMakeLists.txt`; a package or nested workspace its workspace does not add, or adds twice; a nested manifest whose `name` does not follow R4 |
| C2 | `CMakePresets.json` or `CMakePresets.policy.json` outside a workspace root; with `workspaces/`, a policy file that is missing in the root or a nested workspace, or that differs from the root's |
| C3 | a `workspaces/` directory inside a nested workspace (R7) |
| C4 | a directory at workspace level that is neither special nor a package; a `vcpkg.json` or `vcpkg-configuration.json` in a package |
| C5 | a nested manifest that requests a port, a feature (also of a feature's dependencies) or an override the root manifest lacks; a registry pin that differs from the root's; a nested manifest when the root has none |
| C6 | R6: `CMAKE_SOURCE_DIR`, `CMAKE_BINARY_DIR`, `../` or an `include()` of an absolute path or of a variable other than `CMAKE_CURRENT_LIST_DIR`, `CMAKE_CURRENT_SOURCE_DIR` and `PROJECT_SOURCE_DIR`, in the CMake files of workspaces and packages; `#include "../…"` in a source |
| C7 | R5: a package of a nested workspace that names a package outside its workspace in `find_package()` or `find_dependency()`; a root that adds one of its own packages before a nested workspace |

**Limits of the heuristics.** C6 and C7 read text, not CMake's evaluation. Comments are removed line by line (`#` to the end of the line), so a `#` inside a quoted argument hides the rest of the line, and only the first line of a bracket comment `#[[ … ]]` is removed. Paths built from variables (`set(dir ..)` and then `${dir}/x`) and `get_filename_component(… DIRECTORY)` are not followed. C7 sees only the names in `find_package()` and `find_dependency()`: a target linked without them passes, and the names are not mapped to vcpkg ports, which often differ (`nlohmann_json` against the port `nlohmann-json`); that a nested workspace uses only ports of its own manifest is shown by its own standalone build instead. Both builds in CI (below) are the real check of R5 and R4; the heuristics only report early, with a file name.

**Tests of the checker.** `.github/scripts/check-layout-fixtures.cmake` runs it on the trees in `.github/layout-fixtures/`. `valid-nested`, `valid-flat` (a project without `workspaces/`) and `valid-no-vcpkg` must pass; every other fixture describes one violation as a change to a valid tree and must fail with exactly its own check. `valid-nested` and the C5 fixtures use real ports and features (`fmt`, `curl[ssl]`, `catch2` in a feature `tests`, an override of `fmt`), resolved by vcpkg at the pinned baseline (tested with `vcpkg install --dry-run`). The fixture tests run in CI only, in the job "Layout": the workspace defines no tests of its own, and the checker belongs to the repository's tooling, not to a package.

**The fixtures are excluded explicitly.** Their trees break the rules on purpose, so they must never count as part of the repository's layout:

- The discovery drops every file below `.github/layout-fixtures/` (`LAYOUT_EXCLUDED_TREES` in `layout.cmake`) before it looks for workspaces and packages. C1 to C7, the CI matrix, the standalone build, the SBOM, the coverage filters, the API references, the test-evidence page and the fuzz targets never see them, independent of the rule that `.github/` is special.
- `tidy-changed.py` ignores a changed file there (`FIXTURES`): no build compiles the fixtures, and their presets, manifests and build files change nothing of the real build. The full clang-tidy run does not reach them either, because it analyzes what `compile_commands.json` lists.
- The vcpkg cache key (`.github/actions/setup-vcpkg`) and Dependabot watch the manifests of the root and of `workspaces/*` only, never a fixture's. A fixture's registry pin therefore stays where it is; the fixture tests need no vcpkg.
- Formatting and spelling do check them: `clang-format` checks every tracked `*.cpp` and `*.hpp`, the few fixture sources included, and `codespell` reads every file. Fixtures are written in the repository's style like any other file.

**In CI** (`.github/workflows/build.yml`): the job "Layout" runs the checker and its fixture tests on every pull request. The job "Standalone against an installation" builds every package on its own, with its workspace's manifest and a prefix per workspace. The job "Workspace <name> standalone" builds every nested workspace with its own presets (`cmake --workflow --preset ci` in its directory): the proof that its manifest lists what it needs.

### Backward compatibility

A project without `workspaces/` stays valid without any change: the layout of this template before nested workspaces existed passes the checker (tested on a checkout of that state, and kept so by the fixture `valid-flat`). `CMakePresets.policy.json` is required only once `workspaces/` exists. Without it, a single `CMakePresets.json` is valid, and so is the split. The vcpkg markers of a nested workspace are required only when the root has a manifest. A project that switched vcpkg off ([VCPKG.md](VCPKG.md)) has none, and then a nested manifest is a finding: the root would not install what it requests.

### Adding a first nested workspace to an existing project

1. **Switch every tool that depends on the layout to the marker-based discovery first:** the CI matrix and the standalone build, `tidy-changed.py`, the SBOM, the test-evidence page, the coverage filters, the API reference copy and the list of fuzz targets (take `layout.cmake`, `discover-layout.cmake`, `layout.py` and their callers from the template). Copies from before the discovery assume the root layout and would handle a nested workspace wrongly without any error: its packages would be missing from the standalone build, and its libraries would be analyzed as programs.
2. **Extract the policy** into `CMakePresets.policy.json` and include it from `CMakePresets.json`.
3. **Move the project's options** (`<PKG>_BUILD_API_DOCS`, `<PKG>_FUZZING`, the API reference targets) into the presets `docs` and `fuzz` of `CMakePresets.json`, inheriting `docs-policy` and `fuzz-policy`.
4. **Create `workspaces/<name>/`** with its markers (R3), a copy of the policy file and of `vcpkg-configuration.json`, and add it to the root before the root's own packages. Then let code land in it, so that its history stays extractable (R8). Add the checker and its job to CI.

## Generators and C++ modules

The directory structure is independent of the generator: the template builds with Ninja, Ninja Multi-Config and Unix Makefiles without changes (tested). The default is Ninja with one configuration per tree; modules require Ninja or Visual Studio.

| Generator | Configurations per tree | C++ modules | `compile_commands.json` | Status |
| --- | --- | --- | --- | --- |
| Ninja | one (`CMAKE_BUILD_TYPE`) | yes | yes | default, tested |
| Ninja Multi-Config | several, chosen at build time | yes | yes, every file once per configuration | preset `multi`, tested |
| Unix Makefiles | one | no, stops at configure time | yes | tested |
| Visual Studio 17 2022 / 18 2026 | several | yes | no | according to the documentation, not tested |

**Ninja (single-config) as the default.** *Reason:* one tree corresponds to exactly one configuration, and `compile_commands.json` contains every file once. Ninja compares command lines, not just timestamps, and reliably rebuilds after flag changes.

**Ninja Multi-Config in addition, for frequent switches between Debug and Release.** *Reason:* both configurations share one configured tree. Tested along the way:

- `CMAKE_BUILD_TYPE` is ignored; CMake warns with "unused".
- `build-Debug.ninja` and `build-Release.ninja` are created; the artifacts are under `<target-dir>/Debug/` or `Release/`.
- `ctest` without `-C` does not run the tests; the test presets therefore set `"configuration"`.
- `compile_commands.json` lists every file twice; `.clangd` therefore points to `build/dev`.

**Fix the generator in the preset.** *Reason:* an existing tree cannot be switched over; CMake stops with "Does not match the generator used previously" (tested). One preset per generator with its own `binaryDir` rules this out.

**Always call `cmake --build`, `ctest` and `cmake --install`, never `ninja` or `make` directly.** *Reason (tested):* a bare `ninja` builds only Debug in the multi-config tree and finds no `build.ninja` in a Makefiles tree. `cmake --build` works in every tree and takes `--config`.

**`compile_commands.json` exists only with Makefile and Ninja generators.** *Reason:* according to [CMAKE\_EXPORT\_COMPILE\_COMMANDS](https://cmake.org/cmake/help/latest/variable/CMAKE_EXPORT_COMPILE_COMMANDS.html), other generators ignore the option. With Visual Studio, clangd would get no database.

**C++ modules: Ninja 1.11 or newer and a supported compiler.** According to [cmake-cxxmodules](https://cmake.org/cmake/help/latest/manual/cmake-cxxmodules.7.html), these are the MSVC toolset 14.34+, Clang 16+ and GCC 14+. *Reason (tested):*

- GCC 13.3 is rejected: the compiler cannot determine the import graph.
- GCC 14.2 and Clang 18.1 build and test a module in a `CXX_MODULES` file set.
- Unix Makefiles reject modules at configure time.

```cmake
target_sources(libmod
  PRIVATE libmod/core.cpp
  PUBLIC  FILE_SET CXX_MODULES BASE_DIRS ${PROJECT_SOURCE_DIR} FILES libmod/core.cppm)
```

**Do not plan on `import std;` yet.** *Reason:* the CMake documentation on modules describes the support as experimental even in version 4.4, enabled through `CMAKE_EXPERIMENTAL_CXX_IMPORT_STD`. No project structure should build on it.

## Transient directories

Everything a build creates lives under exactly one ignored directory `build/` in the workspace root; nothing is created in the package directories. After all builds of the tests, no new file existed outside `build/` (tested). The docs site is the exception: it is built into `site/`, from pages generated into `docs/tests/` and `docs/project/`, all three ignored and never checked in.

```
build/
├── dev/              # binaryDir: CMakeCache.txt, CMakeFiles/, generated headers,
│                     #   Testing/, _deps/, vcpkg_installed/, compile_commands.json
├── dev-install/      # installDir: target of the tests against the installation
├── shared/  shared-install/
├── ci/      ci-install/
├── multi/            # build-Debug.ninja, build-Release.ninja, …/Debug/, …/Release/
├── multi-install/
├── tidy/  asan/  docs/  fuzz/   # and their *-install/ directories
├── libhello/ …       # builds of single packages: cmake -S libhello -B build/libhello
├── standalone/       # .github/scripts/standalone-build.sh: every package on its own
└── layout-fixtures/  # the layout checker's fixture trees, put together for its tests

workspaces/greet/build/<preset>/   # a nested workspace built on its own with its presets
```

```
# .gitignore
/build/
/workspaces/*/build/
/CMakeUserPresets.json
/workspaces/*/CMakeUserPresets.json
/vcpkg_installed/
/workspaces/*/vcpkg_installed/
/.cache/
/.idea/
/.vs/
/cmake-build-*/
/site/
/docs/tests/
/docs/project/
```

**One `build/` in the workspace instead of next to the source tree.** *Reason:* presets, IDEs and clangd find everything without additional configuration, and `.gitignore` needs one line. A dev container or Docker volume that mounts only the workspace also contains the builds. The downside: tools that do not respect `.gitignore` see the artifacts; Docker needs a `.dockerignore`.

**Build trees outside only through a user preset.** For example with `"binaryDir": "${sourceParentDir}/${sourceDirName}-build/${presetName}"` (tested). *Reason:* this is a personal preference and therefore does not belong in the shared presets.

**In-source guard in every file with `project()`.** This concerns the workspace, the packages and the `tests/` projects, five files in the template. *Reason:* an in-source build otherwise runs through without a warning and puts generated headers next to the real ones (tested). `CMAKE_DISABLE_IN_SOURCE_BUILD` is no alternative: the variable is missing from the CMake 4.4.5 documentation, and it has no effect, neither in the `CMakeLists.txt` nor through `-D` (tested). One limitation remains: when the run stops, `CMakeCache.txt` and `CMakeFiles/` already exist, which is why the message names them.

**Build single packages into `build/<package>`.** *Reason:* then the one `.gitignore` line covers them too. A build tree below the package root would work thanks to the second file set, but would lie in the public include path.

**clangd through a committed `.clangd`.**

```yaml
CompileFlags:
  CompilationDatabase: build/dev
```

*Reason (tested):* with it, clangd loads `build/dev/compile_commands.json` and reports 0 errors. Without `.clangd`, it falls back to a default command and reports 3 errors. A symlink in the source tree is not needed. The index ends up in `.cache/clangd/`, which is ignored.

**Compiler caches outside the tree.** ccache and sccache keep their default location. *Reason:* the cache benefits all workspaces and build trees on the machine. Tested: `~/.cache/ccache`; nothing was created in the workspace.

**vcpkg dependencies per preset under `build/`.** Every preset installs into `build/<preset>/vcpkg_installed/`; binary and registry cache stay in `~/.cache/vcpkg/`. *Reason (tested):* the rule "everything transient under `build/`" holds, and the binary cache saves the rebuild per preset. `/vcpkg_installed/` is still in `.gitignore`, because a manually run `vcpkg install` in the workspace root creates it there.

**CTest output stays in the build tree.** `Testing/` is created in the respective `binaryDir`. *Reason:* test results belong to exactly one build and disappear with it.

## IDE support

The structure is IDE-neutral: presets, `.clang-format` and `.clang-tidy` control every tool. CLion and VS Code handle it with minor limitations; for Visual Studio, problems are to be expected. Only the tools themselves are tested; the IDE findings come from the vendor documentation (as of December 2026).

| IDE | Topic | Finding | Handling |
| --- | --- | --- | --- |
| CLion | Presets | Only configure and build presets, versions 2 to 10 | Tests through CLion's CTest run configurations, workflows on the command line |
| CLion | Default profile | May additionally create a profile "Debug" with `cmake-build-debug/` in the source tree (user report, not checked with 2026.x) | `/cmake-build-*/` is in `.gitignore`; remove the profile under *Settings for New Projects* |
| CLion | clang-tidy | The bundled clang-tidy is usually newer than in CI. From version 21 on, `portability-avoid-pragma-once` collides with `#pragma once`; from 23 on, `cppcoreguidelines-pro-bounds-avoid-unchecked-container-access` reports every `operator[]` (tested) | Both checks excluded by name, clean with every clang-tidy version listed in TOOLSET.md (tested); for an exact match, set the CI binary in CLion |
| CLion | C++ modules | Module information only from `.ixx`, `.cppm` and `.mxx` | Extension `.cppm` instead of `.mpp` |
| CLion | `.clang-format`, `.clang-tidy` | Read per directory | The overrides of the C packages take effect in the IDE too |
| VS Code | Presets | CMake Tools 1.17 and newer supports version 6 including workflow presets | Nothing needed; `.clangd` is used by the clangd extension |
| Visual Studio | Schema version | Documented up to version 5 (Visual Studio 2022 17.5); an invalid file leads to a fallback to the default configure presets | Deliberately kept at version 6; check on first opening |
| Visual Studio | Preset integration | Switched off by default | *Tools > Options > CMake > General > Always use CMakePresets.json* |
| Visual Studio | Compiler flags | `flags` and the presets that repeat its flags set GCC/Clang flags; MSVC needs `/W4 /permissive-`, and its `/fsanitize` offers no UBSan | MSVC presets of their own; conditions only with `equals`/`notEquals`, because CLion knows no others |
| Visual Studio | Fallback | – | Developer Command Prompt with `cmake --preset …`, or VS Code with CMake Tools |
| all | vcpkg | The IDE process needs VCPKG\_ROOT; without a shell environment it is missing | User preset with environment.VCPKG\_ROOT (tested) |

**The presets stay at schema version 6.** *Reason:* CI builds with `cmake --workflow --preset ci`, and workflow presets exist only from version 6 on. The Visual Studio problems are expected, not observed.

Sources: [CLion: CMake Presets](https://www.jetbrains.com/help/clion/cmake-presets.html), [CLion: C++20 Modules](https://www.jetbrains.com/help/clion/support-for-c-20-modules.html), [CLion: Clang-Tidy](https://www.jetbrains.com/help/clion/clang-tidy-checks-support.html), [Visual Studio: CMake Presets](https://learn.microsoft.com/en-us/cpp/build/cmake-presets-vs), [CMake Tools 1.17](https://devblogs.microsoft.com/cppblog/?p=33670).

## Known limits and untested points

Nine limits are known and have a defined handling. Four points are not tested.

| Limit | Effect | Handling |
| --- | --- | --- |
| Private headers reachable in the workspace | A neighboring package compiles with `<libhello/private/…>`; only the installation fails | CI step against the installation; staging workaround only if needed |
| Unit tests of libraries only in the static build | Internals of a shared library stay untested in the shared build | Functional tests in both variants; for pure shared libraries the `OBJECT` pattern |
| A missing export macro shows only in the shared build | `dev` and `ci` build static; a public function without `LIBHELLO_EXPORT` links there | Preset `shared` in CI; what is marked: CONVENTION.md, section 6 |
| Static libraries pass `PRIVATE` dependencies on, shared ones do not | A program that uses a dependency of the library without linking it links statically, not shared | Link the dependency where it is used (MIGRATION.md, *Adapt the code*) |
| Preset warnings and clang-tidy hit embedded dependencies | Foreign code breaks the build under `-Werror` and in the preset `tidy` | `SYSTEM` + `block()` with `-w` and an empty `CMAKE_CXX_CLANG_TIDY` |
| `-w` is compiler-specific | MSVC needs `/w` | Case distinction in the `block()`, not tested |
| In-source guard leaves files behind | `CMakeCache.txt` and `CMakeFiles/` remain in the source tree | The error message names them for deletion |
| `compile_commands.json` duplicated in the multi-config tree | Tools see every file twice | `.clangd` points to the single-config tree `build/dev` |
| Presets only in workspaces | Single packages have no presets | Command line with `-B build/<package>`, or `.github/scripts/standalone-build.sh` for all of them |
| vcpkg dependencies without sanitizers | ASan finds no errors in their code | Own triplet with -fsanitize, not tested |
| Public vcpkg registry not tested | The proxy of the test environment blocks release archives from GitHub | Tested through an overlay port that fetches via Git |

**Not tested:**

- **macOS:** the `@loader_path` RPATH in the program package.
- **Windows:** the Visual Studio generator, `dllexport`/`dllimport` with `LIBHELLO_STATIC_DEFINE` and `/w` for dependencies. A project built on this template that ships DLLs can start from NewGUI, which builds its libraries as DLLs with MSVC 2022 and Ninja in CI ([ADR-131](https://github.com/dirkjink/NewGUI/blob/main/docs/adr/131-export-macros-and-hidden-visibility.md)). There the same export headers, with the static define, work in the static build and in the DLL build. NewGUI solves the following points as listed; whether MSVC reports the warning or error without the measure, its CI does not show:
  - **C4251** ("needs to have dll-interface") for every member of an exported class whose type is not exported, such as `std::string`: off (`/wd4251`) in the DLL preset only. The DLLs and their programs must use the same compiler and standard library anyway.
  - **C2280** ("attempting to reference a deleted function"): `dllexport` creates every special member function of a class, including an implicit copy that cannot be compiled. An example is the copy of a `std::vector<std::unique_ptr<T>>` member. Such a class deletes its copy operations itself.
  - **Nested classes:** `dllexport` on a class does not export the members of its nested classes. A nested class with members in a source file carries the macro itself.
  - **`main()`:** a library that provides a program's `main()`, such as a test main, stays static.
  - **Finding the DLLs:** Windows has no RPATH. The DLL preset sets `CMAKE_RUNTIME_OUTPUT_DIRECTORY` to one `bin/` for programs and DLLs, so that tests run without a changed `PATH`.
- **Installed modules:** building and testing a module in the build tree is checked; consuming an installed module from another project is not.
- **`import std;`:** still experimental in CMake and therefore deliberately left out.

## Checklist for a new package

A new package is fully set up when all items are met and it has been built on its own and tested against its installation.

- [ ] Package root with `CMakeLists.txt`, source directory of the same name and `tests/`
- [ ] `cmake_minimum_required(VERSION 3.28...4.4)` and in-source guard before `project()`, also in `tests/CMakeLists.txt`
- [ ] `project()` with `VERSION`
- [ ] `include(CTest)` only at top level, `option(<PKG>_BUILD_TESTS … ${PROJECT_IS_TOP_LEVEL})`
- [ ] `add_library()` without a type, alias `<ns>::<name>`, `OUTPUT_NAME`, `EXPORT_NAME`, `DEBUG_POSTFIX d`
- [ ] `CXX_VISIBILITY_PRESET hidden`, `VISIBILITY_INLINES_HIDDEN ON`, export header into the binary dir
- [ ] File sets: `HEADERS` (package root), `generated` (binary dir), `private` if needed; all files listed explicitly
- [ ] Includes everywhere `<package/…>`, also internally
- [ ] Subdirectories listed in the package `CMakeLists.txt`; a `CMakeLists.txt` of their own only for a conditional `add_subdirectory`, containing only `target_sources` and `<pkg>_add_unit_test`
- [ ] Language standard through `target_compile_features`, no `CMAKE_CXX_STANDARD`
- [ ] No warning flags and no `-Werror` in the `CMakeLists.txt`
- [ ] Installation with `install(TARGETS … EXPORT … FILE_SET …)`, config and version file, `find_dependency` for public dependencies
- [ ] Programs: `OBJECT` library for everything except `main()`, relative `INSTALL_RPATH`
- [ ] Unit tests as `*.test.cpp`, functional tests with `if(NOT TARGET …) find_package(…)`, every test with its rationale block
- [ ] Code that processes outside data: fuzz targets as `*.fuzz.cpp` through `<pkg>_add_fuzz_target()`, corpus in `fuzz/corpus/<target>/`
- [ ] Libraries: API reference through `cmake/<pkg>-api-docs.cmake` and `docs/<pkg>.dox`, option `<PKG>_BUILD_API_DOCS`, switched on in the preset `docs`
- [ ] Foreign code from source only through the workspace root (submodule) or with `SYSTEM` and `block()` (FetchContent); in the package only the export name
- [ ] Dependencies from package managers without package-manager-specific code: `if(NOT TARGET …) find_package(…)` in the package, `find_dependency` in the package configuration
- [ ] New namespaces according to `CONVENTION.md`: nested only for a public part of the API, one level deep, in the subdirectory of the same name (a second level only as an area's `details` or `extension`); programs in `<program>_app`
- [ ] Included in the workspace after its producers with `add_subdirectory`, test switch set
- [ ] No `vcpkg.json` and no presets in the package; its ports in the manifest of its workspace (and, in a nested workspace, also in the root's)
- [ ] In a nested workspace: `find_package` only for packages of the same nested workspace
- [ ] No `CMAKE_SOURCE_DIR`, `CMAKE_BINARY_DIR` or `../` in its CMake files, no `#include "../…"`
- [ ] Built on its own, installed, and `tests/` green against the installation, static and shared
- [ ] `cmake -P .github/scripts/check-layout.cmake` green

## Checklist for a new nested workspace

- [ ] `workspaces/<name>/` created before code lands in it, `<name>` the name of the future repository
- [ ] `CMakeLists.txt` with in-source guard, `project(<name>-workspace VERSION …)`, `include(CTest)` only when top level, the test switches of its packages, `add_subdirectory()` per package, producers first, no targets
- [ ] `CMakePresets.json` that includes `CMakePresets.policy.json` and defines `docs` and `fuzz` with its packages' options; the policy file a byte-identical copy of the root's
- [ ] `vcpkg.json` (`"name"`: `<name>` with `-` for `_`) with its packages' ports, test-only ones in a feature; the same ports, features and overrides in the root manifest; `vcpkg-configuration.json` a copy of the root's
- [ ] Added by the root's `CMakeLists.txt` before the root's own packages; its packages' options in the root's presets `docs` and `fuzz` as well
- [ ] `cmake --workflow --preset ci` green in `workspaces/<name>/`; `cmake -P .github/scripts/check-layout.cmake` green

## Sources

- [P1204R0: Canonical Project Structure](https://open-std.org/JTC1/SC22/WG21/docs/papers/2018/p1204r0.html), Boris Kolpackov, 2018
- [CMake: target\_sources](https://cmake.org/cmake/help/latest/command/target_sources.html)
- [CMake: target\_link\_libraries](https://cmake.org/cmake/help/latest/command/target_link_libraries.html)
- [CMake: add\_custom\_target](https://cmake.org/cmake/help/latest/command/add_custom_target.html)
- [CMake: CMAKE\_EXPORT\_COMPILE\_COMMANDS](https://cmake.org/cmake/help/latest/variable/CMAKE_EXPORT_COMPILE_COMMANDS.html)
- [CMake: cmake-cxxmodules(7)](https://cmake.org/cmake/help/latest/manual/cmake-cxxmodules.7.html)
- [Effective Modern CMake](https://gist.github.com/mbinna/c61dbb39bca0e4fb7d1f73b0d66a4fd1), summary by Manuel Binna, around 2017
- [HSF Training: Project Structure](https://hsf-training.github.io/hsf-training-cmake-webpage/06-projectstructure/index.html)
- [Git: gitmodules(5)](https://git-scm.com/docs/gitmodules)
- [Git 2.10 Release Notes](https://www.kernel.org/pub/software/scm/git/docs/RelNotes/2.10.0.adoc) (`shallow` in `.gitmodules`) and [Git 2.14 Release Notes](https://www.kernel.org/pub/software/scm/git/docs/RelNotes/2.14.0.adoc) (`submodule.recurse`)
- [NVD: CVE-2024-32002](https://nvd.nist.gov/vuln/detail/CVE-2024-32002), recursive clones
- [The State of C++ 2025](https://lp.jetbrains.com/the-state-of-cpp-2025/), JetBrains: managing libraries
- [vcpkg: CMake integration](https://learn.microsoft.com/vcpkg/users/buildsystems/cmake-integration) and [vcpkg: manifest mode](https://learn.microsoft.com/vcpkg/concepts/manifest-mode)
- [vcpkg: privacy](https://learn.microsoft.com/vcpkg/about/privacy), telemetry
- [Conan: CMakeToolchain](https://docs.conan.io/2/reference/tools/cmake/cmaketoolchain.html)
- [Abseil Tip of the Week #130: Namespace Naming](https://abseil.io/tips/130), against deeply mirrored namespaces
- [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html), section Namespace Names
- Own tests with the template `cmake-canonical` (CMake 4.4.5, Git 2.43, GCC 13.3 and 14.2, Clang 18.1, vcpkg 2026-11-30, Conan 2.32, Linux)
