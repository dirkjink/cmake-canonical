# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(hello VERSION 0.1.0 LANGUAGES CXX)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
option(HELLO_BUILD_TESTS "Build hello unit and functional tests" ${PROJECT_IS_TOP_LEVEL})

include(GNUInstallDirs)

# In a workspace build the target comes from the sibling package; standalone
# it is found as an installed package. Same name in both cases.
if(NOT TARGET hello::hello)
  find_package(libhello 0.1 CONFIG REQUIRED)
endif()

# Everything except main() goes into an object library, so unit tests can link
# the program's internals without a second compilation.
add_library(hello_objects OBJECT)
target_sources(hello_objects
  PRIVATE
    hello/utility.cpp
  PUBLIC FILE_SET HEADERS
    BASE_DIRS ${PROJECT_SOURCE_DIR}
    FILES hello/utility.hpp)
target_compile_features(hello_objects PUBLIC cxx_std_20)
target_link_libraries(hello_objects PUBLIC hello::hello)

add_executable(hello hello/hello.cpp)
target_link_libraries(hello PRIVATE hello_objects)

# CMake strips the build RPATH on install. A relative install RPATH keeps a
# shared libhello in the same prefix loadable and the install relocatable
# ($ORIGIN: Linux, at present the only supported platform, TOOL-2).
file(RELATIVE_PATH hello_bin_to_lib
  ${CMAKE_INSTALL_FULL_BINDIR} ${CMAKE_INSTALL_FULL_LIBDIR})
set_target_properties(hello PROPERTIES
  INSTALL_RPATH $ORIGIN/${hello_bin_to_lib})

install(TARGETS hello)
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/hello)

if(BUILD_TESTING AND HELLO_BUILD_TESTS)
  add_executable(hello.utility.test hello/utility.test.cpp)
  target_link_libraries(hello.utility.test PRIVATE hello_objects)
  add_test(NAME hello.utility.test COMMAND hello.utility.test)

  add_subdirectory(tests)
endif()
