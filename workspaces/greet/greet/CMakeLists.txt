# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(greet VERSION 0.1.0 LANGUAGES CXX)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(GREET_BUILD_TESTS "Build greet unit and functional tests" ${PROJECT_IS_TOP_LEVEL})

include(GNUInstallDirs)

# In a workspace build the targets come from the sibling packages; standalone
# they are found as installed packages. Same names in both cases.
if(NOT TARGET greet::greet)
  find_package(libgreet 0.1 CONFIG REQUIRED)
endif()
if(NOT TARGET trim::trim)
  find_package(libtrim 0.1 CONFIG REQUIRED)
endif()

# Everything except main() goes into an object library, so unit tests can link
# the program's internals without a second compilation.
add_library(greet_objects OBJECT)
target_sources(greet_objects
  PRIVATE
    greet/arguments.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES greet/arguments.hpp)
target_compile_features(greet_objects PUBLIC cxx_std_20)
target_link_libraries(greet_objects
  PUBLIC greet::greet
  PRIVATE trim::trim)

add_executable(greet greet/greet.cpp)
target_link_libraries(greet PRIVATE greet_objects)

# A relative install RPATH keeps shared libraries in the same prefix
# loadable and the install relocatable ($ORIGIN: Linux, the only supported
# platform, docs/spec/toolset.md).
file(RELATIVE_PATH greet_bin_to_lib
  ${CMAKE_INSTALL_FULL_BINDIR} ${CMAKE_INSTALL_FULL_LIBDIR})
set_target_properties(greet PROPERTIES
  INSTALL_RPATH $ORIGIN/${greet_bin_to_lib})

install(TARGETS greet)
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/greet)

if(BUILD_TESTING AND GREET_BUILD_TESTS)
  add_executable(greet.arguments.test greet/arguments.test.cpp)
  target_link_libraries(greet.arguments.test PRIVATE greet_objects)
  add_test(NAME greet.arguments.test COMMAND greet.arguments.test)

  add_subdirectory(tests)
endif()
