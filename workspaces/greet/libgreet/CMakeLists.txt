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

# --- Library target -----------------------------------------------------------
# libgreet.a / libgreet.so, imported as greet::greet.
add_library(libgreet)
add_library(greet::greet ALIAS libgreet)
set_target_properties(libgreet PROPERTIES
  OUTPUT_NAME               greet
  EXPORT_NAME               greet
  DEBUG_POSTFIX             d
  VERSION                   ${PROJECT_VERSION}
  SOVERSION                 ${PROJECT_VERSION_MAJOR}
  CXX_VISIBILITY_PRESET     hidden
  VISIBILITY_INLINES_HIDDEN ON)

generate_export_header(libgreet
  BASE_NAME        libgreet
  EXPORT_FILE_NAME ${PROJECT_BINARY_DIR}/libgreet/export.hpp)

target_sources(libgreet
  PRIVATE
    libgreet/farewell.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES
      libgreet/farewell.hpp
  PUBLIC FILE_SET generated TYPE HEADERS
    BASE_DIRS ${PROJECT_BINARY_DIR}
    FILES
      ${PROJECT_BINARY_DIR}/libgreet/export.hpp)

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

# libgreet/farewell.test.cpp -> target libgreet.farewell.test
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

libgreet_add_unit_test(libgreet/farewell.test.cpp)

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
  COMPATIBILITY SameMajorVersion)
install(FILES
    ${PROJECT_BINARY_DIR}/libgreet-config.cmake
    ${PROJECT_BINARY_DIR}/libgreet-config-version.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/libgreet)

# --- Functional tests -------------------------------------------------------------
if(BUILD_TESTING AND LIBGREET_BUILD_TESTS)
  if(NOT libgreet_unit_tests)
    message(STATUS "libgreet: shared build, unit tests skipped (functional tests still run)")
  endif()
  add_subdirectory(tests)
endif()
