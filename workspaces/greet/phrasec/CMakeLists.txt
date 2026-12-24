# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(phrasec VERSION 0.1.0 LANGUAGES CXX)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(PHRASEC_BUILD_TESTS "Build phrasec unit and functional tests" ${PROJECT_IS_TOP_LEVEL})

include(CMakePackageConfigHelpers)
include(GNUInstallDirs)

# Everything except main() goes into an object library, so unit tests can link
# the program's internals without a second compilation.
add_library(phrasec_objects OBJECT)
target_sources(phrasec_objects
  PRIVATE
    phrasec/translate.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES phrasec/translate.hpp)
target_compile_features(phrasec_objects PUBLIC cxx_std_20)

# libgreet runs this program in its build. It knows it as greet::phrasec, in
# the workspace through this alias and built on its own through the installed
# package (rule CMK-22).
add_executable(phrasec phrasec/phrasec.cpp)
add_executable(greet::phrasec ALIAS phrasec)
target_link_libraries(phrasec PRIVATE phrasec_objects)

# A relative install RPATH, as in every program package (rule CMK-12).
file(RELATIVE_PATH phrasec_bin_to_lib
  ${CMAKE_INSTALL_FULL_BINDIR} ${CMAKE_INSTALL_FULL_LIBDIR})
set_target_properties(phrasec PROPERTIES
  INSTALL_RPATH $ORIGIN/${phrasec_bin_to_lib})

# --- Installation and package export -------------------------------------------
# During 0.x a minor version may change the language or the generated code.
install(TARGETS phrasec EXPORT phrasec-targets)
install(EXPORT phrasec-targets
  NAMESPACE   greet::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/phrasec)
configure_package_config_file(cmake/phrasec-config.cmake.in
  ${PROJECT_BINARY_DIR}/phrasec-config.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/phrasec)
write_basic_package_version_file(${PROJECT_BINARY_DIR}/phrasec-config-version.cmake
  COMPATIBILITY SameMinorVersion)
install(FILES
    ${PROJECT_BINARY_DIR}/phrasec-config.cmake
    ${PROJECT_BINARY_DIR}/phrasec-config-version.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/phrasec)
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/phrasec)

# No fuzz target: the input is a file of the repository that is being built,
# not data from outside (rule TEST-8).
if(BUILD_TESTING AND PHRASEC_BUILD_TESTS)
  add_executable(phrasec.translate.test phrasec/translate.test.cpp)
  target_link_libraries(phrasec.translate.test PRIVATE phrasec_objects)
  add_test(NAME phrasec.translate.test COMMAND phrasec.translate.test)

  add_subdirectory(tests)
endif()
