# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

cmake_minimum_required(VERSION 3.28...4.4)

# In-source builds would drop generated headers (export.hpp, version.hpp)
# right next to the real ones in libhello/libhello/. Checked before project()
# so it fails before compiler detection.
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()

project(libhello VERSION 0.1.0
  DESCRIPTION "Greets by name; the library package of the template workspace"
  LANGUAGES CXX)

# Tests are on by default only when this package is the top-level project.
# A workspace (superbuild) switches them on explicitly; a third-party
# consumer pulling libhello in via add_subdirectory/FetchContent does not.
if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(LIBHELLO_BUILD_TESTS "Build libhello unit and functional tests" ${PROJECT_IS_TOP_LEVEL})
option(LIBHELLO_BUILD_API_DOCS "Add the target libhello_api_docs (requires Doxygen)" OFF)
option(LIBHELLO_FUZZING "Build the fuzz targets as libFuzzer executables (Clang)" OFF)
if(LIBHELLO_FUZZING AND NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  message(FATAL_ERROR "LIBHELLO_FUZZING requires Clang (libFuzzer); use the preset fuzz with CC=clang CXX=clang++")
endif()

include(GenerateExportHeader)
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

# --- Version compatibility ------------------------------------------------------
# Semantic versioning: a new major version may break the API and ABI, and so
# may every new minor version while the major version is 0. The soname and
# the installed package's compatibility follow that: libhello.so.0.1 and
# SameMinorVersion during 0.x, libhello.so.1 and SameMajorVersion from 1.0 on.
# A consumer built against 0.1 then neither loads nor finds 0.2 (CMK-8,
# CMK-14).
if(PROJECT_VERSION_MAJOR EQUAL 0)
  set(libhello_soversion 0.${PROJECT_VERSION_MINOR})
  set(libhello_compatibility SameMinorVersion)
else()
  set(libhello_soversion ${PROJECT_VERSION_MAJOR})
  set(libhello_compatibility SameMajorVersion)
endif()

# --- Library target -----------------------------------------------------------
# Target name keeps the lib prefix (unique in a workspace), the file name and
# the exported name drop it: libhello.a / libhello.so, imported as hello::hello.
add_library(libhello)
add_library(hello::hello ALIAS libhello)
set_target_properties(libhello PROPERTIES
  OUTPUT_NAME               hello
  EXPORT_NAME               hello
  # Debug and Release installed into one prefix (multi-config) must not
  # overwrite each other: libhellod.a next to libhello.a.
  DEBUG_POSTFIX             d
  VERSION                   ${PROJECT_VERSION}
  SOVERSION                 ${libhello_soversion}
  CXX_VISIBILITY_PRESET     hidden
  VISIBILITY_INLINES_HIDDEN ON)

# Generated headers live in the binary tree but keep the <libhello/...> prefix.
generate_export_header(libhello
  BASE_NAME        libhello
  EXPORT_FILE_NAME ${PROJECT_BINARY_DIR}/libhello/export.hpp)
configure_file(libhello/version.hpp.in ${PROJECT_BINARY_DIR}/libhello/version.hpp @ONLY)

# All file sets are created here, in the package root, with explicit base dirs.
# A subdirectory that created one first would get its own directory as base
# dir and silently install its headers without the <libhello/...> prefix.
target_sources(libhello
  PRIVATE
    libhello/libhello.cpp
    libhello/core/text.cpp
    libhello/details/format.cpp
  # Public API and public-facing details. Base dir is the package root, so the
  # include path is <libhello/...> in the build tree and after installation;
  # subdirectories are kept: <libhello/core/text.hpp>.
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libhello/libhello.hpp
      libhello/core/text.hpp
      libhello/details/format.hpp
  # Generated headers need their own file set: base dirs of one file set must
  # not nest, and the binary dir usually sits below the source dir.
  PUBLIC FILE_SET generated TYPE HEADERS
    BASE_DIRS ${PROJECT_BINARY_DIR}
    FILES
      ${PROJECT_BINARY_DIR}/libhello/export.hpp
      ${PROJECT_BINARY_DIR}/libhello/version.hpp
  # Internal headers: usable while building, never installed.
  PRIVATE FILE_SET private TYPE HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libhello/private/platform_config.hpp
      libhello/private/platform.hpp)

target_compile_features(libhello PUBLIC cxx_std_20)
if(NOT BUILD_SHARED_LIBS)
  target_compile_definitions(libhello PUBLIC LIBHELLO_STATIC_DEFINE)
endif()

# --- Unit tests -------------------------------------------------------------------
# Unit tests (*.test.cpp next to the code) exercise internals. With hidden
# visibility those symbols are not exported from a shared library, so unit
# tests run in static configurations only; functional tests run in both.
get_target_property(libhello_type libhello TYPE)
if(BUILD_TESTING AND LIBHELLO_BUILD_TESTS AND libhello_type STREQUAL "STATIC_LIBRARY")
  set(libhello_unit_tests ON)
else()
  set(libhello_unit_tests OFF)
endif()

# libhello_add_unit_test(<source>): <source> is relative to the calling
# directory, so subdirectories can register their own tests.
# libhello/details/format.test.cpp -> target libhello.details.format.test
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

libhello_add_unit_test(libhello/libhello.test.cpp)
libhello_add_unit_test(libhello/core/text.test.cpp)
libhello_add_unit_test(libhello/details/format.test.cpp)

# --- Fuzz targets -------------------------------------------------------------------
# A fuzz target (*.fuzz.cpp next to the code, like a unit test) defines
# libFuzzer's entry point LLVMFuzzerTestOneInput and checks the invariants
# of the code under test (docs/spec/testing.md, TEST-8). It is built one of two
# ways:
# - regression, in every test run and with any compiler: linked with
#   fuzz/regression_main.cpp, it replays the empty input and its corpus
#   fuzz/corpus/<target>/ (static configurations only, as unit tests);
# - with LIBHELLO_FUZZING (Clang, preset "fuzz"): a libFuzzer executable,
#   run by the nightly Fuzz workflow.
# libhello/core/text.fuzz.cpp -> target libhello.core.text.fuzz
function(libhello_add_fuzz_target source)
  file(RELATIVE_PATH name ${PROJECT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/${source})
  string(REGEX REPLACE "\\.cpp$" "" name "${name}")
  string(REPLACE "/" "." name "${name}")
  if(LIBHELLO_FUZZING)
    add_executable(${name} ${source})
    target_link_libraries(${name} PRIVATE libhello)
    target_link_options(${name} PRIVATE -fsanitize=fuzzer)
  elseif(libhello_unit_tests)
    add_executable(${name} ${source} ${PROJECT_SOURCE_DIR}/fuzz/regression_main.cpp)
    target_link_libraries(${name} PRIVATE libhello)
    add_test(NAME ${name} COMMAND ${name} ${PROJECT_SOURCE_DIR}/fuzz/corpus/${name})
  endif()
endfunction()

libhello_add_fuzz_target(libhello/core/text.fuzz.cpp)

# --- Platform-specific implementation ---------------------------------------------
# The one place where a subdirectory gets its own CMakeLists.txt: it is added
# conditionally. It only contributes sources and unit tests to libhello; target,
# file sets and properties stay here.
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

# --- Platform configuration ---------------------------------------------------------
# libhello/private/platform_config.hpp is the one file that tests the
# compiler's and the platform's macros (PLAT-4); code reads its flags with
# LIBHELLO_IS(<flag>) (PLAT-5). Its unit test compares the flags with what
# CMake found; the tests below it show that a mistake does not compile and,
# with Clang, that the header names every target it knows (PLAT-6). They call
# the compiler directly with GCC's and Clang's options, so not with MSVC's
# (TOOL-5).
if(libhello_unit_tests)
  if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
    set(libhello_expected_os OS_LINUX)
  elseif(CMAKE_SYSTEM_NAME STREQUAL "Darwin")
    set(libhello_expected_os OS_MACOS)
  elseif(CMAKE_SYSTEM_NAME STREQUAL "Windows")
    set(libhello_expected_os OS_WINDOWS)
  else()
    set(libhello_expected_os UNSUPPORTED_OS)
  endif()
  if(CMAKE_CXX_COMPILER_ID MATCHES "^(Clang|AppleClang|IntelLLVM)$")
    set(libhello_expected_compiler COMPILER_CLANG)
  elseif(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    set(libhello_expected_compiler COMPILER_GCC)
  elseif(CMAKE_CXX_COMPILER_ID STREQUAL "MSVC")
    set(libhello_expected_compiler COMPILER_MSVC)
  else()
    set(libhello_expected_compiler UNSUPPORTED_COMPILER)
  endif()
  # CMAKE_CXX_COMPILER_VERSION as hello::details::compiler_version counts:
  # major * 10'000'000 + minor * 100'000 + patch (13.3.0, 19.40.33811.0).
  string(REGEX MATCH "^([0-9]+)(\\.([0-9]+))?(\\.([0-9]+))?" unused "${CMAKE_CXX_COMPILER_VERSION}")
  set(libhello_version_parts "${CMAKE_MATCH_1}" "${CMAKE_MATCH_3}" "${CMAKE_MATCH_5}")
  list(TRANSFORM libhello_version_parts REPLACE "^$" "0")
  list(GET libhello_version_parts 0 libhello_major)
  list(GET libhello_version_parts 1 libhello_minor)
  list(GET libhello_version_parts 2 libhello_patch)
  math(EXPR libhello_expected_compiler_version
    "${libhello_major} * 10000000 + ${libhello_minor} * 100000 + ${libhello_patch}")
  libhello_add_unit_test(libhello/private/platform_config.test.cpp)
  target_compile_definitions(libhello.private.platform_config.test PRIVATE
    LIBHELLO_TEST_EXPECTED_OS=${libhello_expected_os}
    LIBHELLO_TEST_EXPECTED_COMPILER=${libhello_expected_compiler}
    LIBHELLO_TEST_EXPECTED_COMPILER_VERSION=${libhello_expected_compiler_version})
endif()
if(libhello_unit_tests AND NOT MSVC)
  set(libhello_compile_check ${CMAKE_COMMAND}
    -DCOMPILER=${CMAKE_CXX_COMPILER} -DINCLUDE_DIR=${PROJECT_SOURCE_DIR})
  set(libhello_compile_check_script -P ${PROJECT_SOURCE_DIR}/cmake/libhello-expect-compile-error.cmake)

  # What is tested: a flag name that does not exist, read in #if.
  # Success criteria: platform_config.test.cpp with the flag OS_LINUXX does
  #   not compile, and the diagnostic is the preprocessor's (GCC: "missing
  #   binary operator", Clang: the undefined LIBHELLO_FLAG_OS_LINUXX).
  # Why it matters: with #ifdef or a flag defined as 0 or 1, a mistyped name
  #   is false and the code silently takes the other branch (PLAT-5).
  add_test(NAME libhello.private.platform_config.unknown-flag
    COMMAND ${libhello_compile_check}
      "-DOPTIONS=-DLIBHELLO_TEST_EXPECTED_OS=OS_LINUXX -DLIBHELLO_TEST_EXPECTED_COMPILER=${libhello_expected_compiler}"
      -DSOURCE=${PROJECT_SOURCE_DIR}/libhello/private/platform_config.test.cpp
      "-DEXPECTED=missing binary operator|LIBHELLO_FLAG_OS_LINUXX"
      ${libhello_compile_check_script})

  # What is tested: a file that reads a flag without including the header.
  # Success criteria: platform_config_not_included.cpp does not compile, and
  #   the diagnostic is the preprocessor's (GCC: "missing binary operator",
  #   Clang: the undefined LIBHELLO_IS).
  # Why it matters: a forgotten include would otherwise make every flag false
  #   in that file, the mistake -Wundef catches only where whoever builds
  #   switches it on (PLAT-5).
  add_test(NAME libhello.private.platform_config.not-included
    COMMAND ${libhello_compile_check}
      -DSOURCE=${PROJECT_SOURCE_DIR}/libhello/private/platform_config_not_included.cpp
      "-DEXPECTED=missing binary operator|LIBHELLO_IS"
      ${libhello_compile_check_script})

  # What is tested: the header on a target it does not know, simulated by
  #   removing the macros it recognizes an operating system by (__linux__,
  #   __APPLE__, _WIN32), so that the test holds on each of them.
  # Success criteria: platform_config.test.cpp does not compile, with the
  #   header's own message "unsupported operating system".
  # Why it matters: a target the header does not know must stop the build,
  #   not leave every operating system flag undefined or false (PLAT-4).
  add_test(NAME libhello.private.platform_config.unsupported-os
    COMMAND ${libhello_compile_check}
      "-DOPTIONS=-U__linux__ -U__APPLE__ -U_WIN32 -DLIBHELLO_TEST_EXPECTED_OS=${libhello_expected_os} -DLIBHELLO_TEST_EXPECTED_COMPILER=${libhello_expected_compiler}"
      -DSOURCE=${PROJECT_SOURCE_DIR}/libhello/private/platform_config.test.cpp
      "-DEXPECTED=unsupported operating system"
      ${libhello_compile_check_script})
endif()
if(libhello_unit_tests AND NOT MSVC AND CMAKE_CXX_COMPILER_ID MATCHES "^(Clang|AppleClang)$")
  # What is tested: the header compiled for Linux, macOS, Windows with
  #   clang-cl and with MinGW, MSVC and GCC simulated there, and for Android
  #   and iOS, with Clang's --target (cmake/libhello-check-targets.cmake).
  # Success criteria: each known target compiles with the flags of its
  #   operating system and compiler, checked by a static_assert, and Android
  #   and iOS stop with "unsupported operating system".
  # Why it matters: CI builds on Linux only at present (TOOL-2); this is the
  #   one check that the macOS and Windows branches name their targets,
  #   from the macros Clang predefines for them (PLAT-6).
  add_test(NAME libhello.private.platform_config.targets
    COMMAND ${CMAKE_COMMAND}
      -DCOMPILER=${CMAKE_CXX_COMPILER} -DINCLUDE_DIR=${PROJECT_SOURCE_DIR}
      -DSOURCE=${PROJECT_SOURCE_DIR}/libhello/private/platform_config.test.cpp
      -P ${PROJECT_SOURCE_DIR}/cmake/libhello-check-targets.cmake)
endif()

# --- API reference ----------------------------------------------------------------
if(LIBHELLO_BUILD_API_DOCS)
  include(cmake/libhello-api-docs.cmake)
endif()

# --- Installation and package export -------------------------------------------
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
  COMPATIBILITY ${libhello_compatibility})
install(FILES
    ${PROJECT_BINARY_DIR}/libhello-config.cmake
    ${PROJECT_BINARY_DIR}/libhello-config-version.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libhello)
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/libhello)

# --- Functional tests -------------------------------------------------------------
if(BUILD_TESTING AND LIBHELLO_BUILD_TESTS)
  if(NOT libhello_unit_tests)
    message(STATUS "libhello: shared build, unit tests skipped (functional tests still run)")
  endif()
  add_subdirectory(tests)
endif()
