# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

cmake_minimum_required(VERSION 3.28...4.4)

# In-source builds would drop the generated export.h right next to the
# real headers in libtrim/libtrim/. Checked before project() so it fails
# before compiler detection.
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()

project(libtrim VERSION 0.1.0
  DESCRIPTION "Trims blanks; the package in C of the nested workspace greet"
  LANGUAGES C)

# Tests are on by default only when this package is the top-level project;
# a workspace switches them on explicitly.
if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(LIBTRIM_BUILD_TESTS "Build libtrim unit and functional tests" ${PROJECT_IS_TOP_LEVEL})
option(LIBTRIM_BUILD_API_DOCS "Add the target libtrim_api_docs (requires Doxygen)" OFF)
option(LIBTRIM_FUZZING "Build the fuzz targets as libFuzzer executables (Clang)" OFF)
if(LIBTRIM_FUZZING AND NOT CMAKE_C_COMPILER_ID MATCHES "Clang")
  message(FATAL_ERROR "LIBTRIM_FUZZING requires Clang (libFuzzer); use the preset fuzz with CC=clang CXX=clang++")
endif()

include(GenerateExportHeader)
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

# --- Version compatibility ------------------------------------------------------
# Semantic versioning: a new major version may break the API and ABI, and so
# may every new minor version while the major version is 0. The soname and
# the installed package's compatibility follow that: libtrim.so.0.1 and
# SameMinorVersion during 0.x, libtrim.so.1 and SameMajorVersion from 1.0 on.
# A consumer built against 0.1 then neither loads nor finds 0.2 (CMK-8,
# CMK-14).
if(PROJECT_VERSION_MAJOR EQUAL 0)
  set(libtrim_soversion 0.${PROJECT_VERSION_MINOR})
  set(libtrim_compatibility SameMinorVersion)
else()
  set(libtrim_soversion ${PROJECT_VERSION_MAJOR})
  set(libtrim_compatibility SameMajorVersion)
endif()

# --- Library target -----------------------------------------------------------
# A library in C: libtrim.a / libtrim.so, imported as trim::trim. Code in C++
# links it like any other; the header has the extern "C" guards (CODE-11).
add_library(libtrim)
add_library(trim::trim ALIAS libtrim)
set_target_properties(libtrim PROPERTIES
  OUTPUT_NAME            trim
  EXPORT_NAME            trim
  DEBUG_POSTFIX          d
  VERSION                ${PROJECT_VERSION}
  SOVERSION              ${libtrim_soversion}
  C_VISIBILITY_PRESET    hidden)

generate_export_header(libtrim
  BASE_NAME        libtrim
  EXPORT_FILE_NAME ${PROJECT_BINARY_DIR}/libtrim/export.h)
configure_file(libtrim/version.h.in ${PROJECT_BINARY_DIR}/libtrim/version.h @ONLY)

target_sources(libtrim
  PRIVATE
    libtrim/libtrim.c
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libtrim/libtrim.h
  PUBLIC FILE_SET generated TYPE HEADERS
    BASE_DIRS ${PROJECT_BINARY_DIR}
    FILES
      ${PROJECT_BINARY_DIR}/libtrim/export.h
      ${PROJECT_BINARY_DIR}/libtrim/version.h)

target_compile_features(libtrim PUBLIC c_std_23)
if(NOT BUILD_SHARED_LIBS)
  target_compile_definitions(libtrim PUBLIC LIBTRIM_STATIC_DEFINE)
endif()

# --- Unit tests -------------------------------------------------------------------
# Static configurations only: hidden visibility keeps internals out of a
# shared library (as in every library package of the template).
get_target_property(libtrim_type libtrim TYPE)
if(BUILD_TESTING AND LIBTRIM_BUILD_TESTS AND libtrim_type STREQUAL "STATIC_LIBRARY")
  set(libtrim_unit_tests ON)
else()
  set(libtrim_unit_tests OFF)
endif()

# libtrim/libtrim.test.c -> target libtrim.libtrim.test
function(libtrim_add_unit_test source)
  if(NOT libtrim_unit_tests)
    return()
  endif()
  file(RELATIVE_PATH test_name ${PROJECT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/${source})
  string(REGEX REPLACE "\\.c$" "" test_name "${test_name}")
  string(REPLACE "/" "." test_name "${test_name}")
  add_executable(${test_name} ${source})
  target_link_libraries(${test_name} PRIVATE libtrim)
  add_test(NAME ${test_name} COMMAND ${test_name})
endfunction()

libtrim_add_unit_test(libtrim/libtrim.test.c)

# --- Fuzz targets -------------------------------------------------------------------
# A fuzz target (*.fuzz.c next to the code, like a unit test) defines
# libFuzzer's entry point LLVMFuzzerTestOneInput and checks the invariants
# of the code under test (docs/spec/testing.md, TEST-8). It is built one of two
# ways:
# - regression, in every test run and with any compiler: linked with
#   fuzz/regression_main.c, it replays the empty input and its corpus
#   fuzz/corpus/<target>/ (static configurations only, as unit tests);
# - with LIBTRIM_FUZZING (Clang, preset "fuzz"): a libFuzzer executable,
#   run by the nightly Fuzz workflow.
# libtrim/libtrim.fuzz.c -> target libtrim.libtrim.fuzz
function(libtrim_add_fuzz_target source)
  file(RELATIVE_PATH name ${PROJECT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/${source})
  string(REGEX REPLACE "\\.c$" "" name "${name}")
  string(REPLACE "/" "." name "${name}")
  if(LIBTRIM_FUZZING)
    add_executable(${name} ${source})
    target_link_libraries(${name} PRIVATE libtrim)
    target_link_options(${name} PRIVATE -fsanitize=fuzzer)
  elseif(libtrim_unit_tests)
    add_executable(${name} ${source} ${PROJECT_SOURCE_DIR}/fuzz/regression_main.c)
    target_link_libraries(${name} PRIVATE libtrim)
    # scandir() of regression_main.c (CODE-2).
    target_compile_definitions(${name} PRIVATE _POSIX_C_SOURCE=200809L)
    add_test(NAME ${name} COMMAND ${name} ${PROJECT_SOURCE_DIR}/fuzz/corpus/${name})
  endif()
endfunction()

libtrim_add_fuzz_target(libtrim/libtrim.fuzz.c)

# --- API reference ----------------------------------------------------------------
if(LIBTRIM_BUILD_API_DOCS)
  include(cmake/libtrim-api-docs.cmake)
endif()

# --- Installation and package export -------------------------------------------
install(TARGETS libtrim EXPORT libtrim-targets
  FILE_SET HEADERS
  FILE_SET generated)
install(EXPORT libtrim-targets
  NAMESPACE   trim::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libtrim)
configure_package_config_file(cmake/libtrim-config.cmake.in
  ${PROJECT_BINARY_DIR}/libtrim-config.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libtrim)
write_basic_package_version_file(${PROJECT_BINARY_DIR}/libtrim-config-version.cmake
  COMPATIBILITY ${libtrim_compatibility})
install(FILES
    ${PROJECT_BINARY_DIR}/libtrim-config.cmake
    ${PROJECT_BINARY_DIR}/libtrim-config-version.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libtrim)
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/libtrim)

# --- Functional tests -------------------------------------------------------------
if(BUILD_TESTING AND LIBTRIM_BUILD_TESTS)
  if(NOT libtrim_unit_tests)
    message(STATUS "libtrim: shared build, unit tests skipped (functional tests still run)")
  endif()
  add_subdirectory(tests)
endif()
