# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

cmake_minimum_required(VERSION 3.28...4.4)

# In-source builds would drop the generated export.hpp right next to the
# real headers in libgreet/libgreet/. Checked before project() so it fails
# before compiler detection.
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()

project(libgreet VERSION 0.1.0
  DESCRIPTION "Bids farewell by name; the library package of the nested workspace greet"
  LANGUAGES CXX)

# Tests are on by default only when this package is the top-level project;
# a workspace switches them on explicitly.
if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(LIBGREET_BUILD_TESTS "Build libgreet unit and functional tests" ${PROJECT_IS_TOP_LEVEL})
option(LIBGREET_BUILD_API_DOCS "Add the target libgreet_api_docs (requires Doxygen)" OFF)

include(GenerateExportHeader)
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

# --- Version compatibility ------------------------------------------------------
# Semantic versioning: a new major version may break the API and ABI, and so
# may every new minor version while the major version is 0. The soname and
# the installed package's compatibility follow that: libgreet.so.0.1 and
# SameMinorVersion during 0.x, libgreet.so.1 and SameMajorVersion from 1.0 on.
# A consumer built against 0.1 then neither loads nor finds 0.2 (CMK-8,
# CMK-14).
if(PROJECT_VERSION_MAJOR EQUAL 0)
  set(libgreet_soversion 0.${PROJECT_VERSION_MINOR})
  set(libgreet_compatibility SameMinorVersion)
else()
  set(libgreet_soversion ${PROJECT_VERSION_MAJOR})
  set(libgreet_compatibility SameMajorVersion)
endif()

# --- Library target -----------------------------------------------------------
# libgreet.a / libgreet.so, imported as greet::greet.
add_library(libgreet)
add_library(greet::greet ALIAS libgreet)
set_target_properties(libgreet PROPERTIES
  OUTPUT_NAME               greet
  EXPORT_NAME               greet
  DEBUG_POSTFIX             d
  VERSION                   ${PROJECT_VERSION}
  SOVERSION                 ${libgreet_soversion}
  CXX_VISIBILITY_PRESET     hidden
  VISIBILITY_INLINES_HIDDEN ON)

generate_export_header(libgreet
  BASE_NAME        libgreet
  EXPORT_FILE_NAME ${PROJECT_BINARY_DIR}/libgreet/export.hpp)
configure_file(libgreet/version.hpp.in ${PROJECT_BINARY_DIR}/libgreet/version.hpp @ONLY)

# --- Sources generated from an input --------------------------------------------
# phrasec translates texts.phrases during the build. The build system compiles
# what is declared here, not what it finds afterwards: every file phrasec
# writes stands in OUTPUT and in target_sources() below (CMK-20). They go
# below generated/, at the path of their input (CMK-19). clang-tidy skips the
# source through SKIP_LINTING and the header because generated/ is a SYSTEM
# include directory (QA-12).
if(NOT TARGET greet::phrasec)
  find_package(phrasec 0.1 CONFIG REQUIRED)
endif()
set(libgreet_input libgreet/private/texts.phrases)
set(libgreet_output ${PROJECT_BINARY_DIR}/generated/${libgreet_input})
add_custom_command(
  OUTPUT  ${libgreet_output}.hpp ${libgreet_output}.cpp
  COMMAND greet::phrasec ${PROJECT_SOURCE_DIR} ${PROJECT_BINARY_DIR}/generated ${libgreet_input}
  DEPENDS greet::phrasec ${PROJECT_SOURCE_DIR}/${libgreet_input}
  COMMENT "Translating ${libgreet_input}"
  VERBATIM)
set_source_files_properties(${libgreet_output}.cpp PROPERTIES SKIP_LINTING ON)
target_include_directories(libgreet SYSTEM PRIVATE ${PROJECT_BINARY_DIR}/generated)

target_sources(libgreet
  PRIVATE
    libgreet/libgreet.cpp
    ${libgreet_input}
    ${libgreet_output}.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libgreet/libgreet.hpp
  PUBLIC FILE_SET generated TYPE HEADERS
    BASE_DIRS ${PROJECT_BINARY_DIR}
    FILES
      ${PROJECT_BINARY_DIR}/libgreet/export.hpp
      ${PROJECT_BINARY_DIR}/libgreet/version.hpp
  # PRIVATE, because a header of private/ is never installed (LAY-4).
  PRIVATE FILE_SET tool_generated TYPE HEADERS
    BASE_DIRS ${PROJECT_BINARY_DIR}/generated
    FILES
      ${libgreet_output}.hpp)

target_compile_features(libgreet PUBLIC cxx_std_20)
if(NOT BUILD_SHARED_LIBS)
  target_compile_definitions(libgreet PUBLIC LIBGREET_STATIC_DEFINE)
endif()

# --- Unit tests -------------------------------------------------------------------
# Static configurations only: hidden visibility keeps internals out of a
# shared library (as in every library package of the template).
get_target_property(libgreet_type libgreet TYPE)
if(BUILD_TESTING AND LIBGREET_BUILD_TESTS AND libgreet_type STREQUAL "STATIC_LIBRARY")
  set(libgreet_unit_tests ON)
else()
  set(libgreet_unit_tests OFF)
endif()

# libgreet/libgreet.test.cpp -> target libgreet.libgreet.test
function(libgreet_add_unit_test source)
  if(NOT libgreet_unit_tests)
    return()
  endif()
  file(RELATIVE_PATH test_name ${PROJECT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/${source})
  string(REGEX REPLACE "\\.cpp$" "" test_name "${test_name}")
  string(REPLACE "/" "." test_name "${test_name}")
  add_executable(${test_name} ${source})
  target_link_libraries(${test_name} PRIVATE libgreet)
  add_test(NAME ${test_name} COMMAND ${test_name})
endfunction()

libgreet_add_unit_test(libgreet/libgreet.test.cpp)

# No fuzz target: libgreet does not parse outside data, it only puts the
# name it is given between fixed text.

# --- API reference ----------------------------------------------------------------
if(LIBGREET_BUILD_API_DOCS)
  include(cmake/libgreet-api-docs.cmake)
endif()

# --- Installation and package export -------------------------------------------
install(TARGETS libgreet EXPORT libgreet-targets
  FILE_SET HEADERS
  FILE_SET generated)
install(EXPORT libgreet-targets
  NAMESPACE   greet::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libgreet)
configure_package_config_file(cmake/libgreet-config.cmake.in
  ${PROJECT_BINARY_DIR}/libgreet-config.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libgreet)
write_basic_package_version_file(${PROJECT_BINARY_DIR}/libgreet-config-version.cmake
  COMPATIBILITY ${libgreet_compatibility})
install(FILES
    ${PROJECT_BINARY_DIR}/libgreet-config.cmake
    ${PROJECT_BINARY_DIR}/libgreet-config-version.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libgreet)
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/libgreet)

# --- Functional tests -------------------------------------------------------------
if(BUILD_TESTING AND LIBGREET_BUILD_TESTS)
  if(NOT libgreet_unit_tests)
    message(STATUS "libgreet: shared build, unit tests skipped (functional tests still run)")
  endif()
  add_subdirectory(tests)
endif()
