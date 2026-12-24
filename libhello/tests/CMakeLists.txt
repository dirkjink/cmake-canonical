# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Functional tests: build in-tree (via add_subdirectory) or standalone against
# an installed libhello:
#   cmake -S libhello/tests -B build/tests -DCMAKE_PREFIX_PATH=<install-prefix>
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(libhello-tests LANGUAGES CXX)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
# In-tree the alias already exists; standalone it comes from the package.
if(NOT TARGET hello::hello)
  find_package(libhello 0.1 CONFIG REQUIRED)
endif()

foreach(test IN ITEMS basics)
  add_executable(libhello-tests.${test} ${test}/driver.cpp)
  target_link_libraries(libhello-tests.${test} PRIVATE hello::hello)
  add_test(NAME libhello-tests.${test} COMMAND libhello-tests.${test})
endforeach()
