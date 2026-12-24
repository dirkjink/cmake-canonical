# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Functional tests: build in-tree (via add_subdirectory) or standalone against
# an installed libtrim:
#   cmake -S workspaces/greet/libtrim/tests -B build/libtrim-tests -DCMAKE_PREFIX_PATH=<install-prefix>
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(libtrim-tests LANGUAGES C)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
# In-tree the alias already exists; standalone it comes from the package.
if(NOT TARGET trim::trim)
  find_package(libtrim 0.1 CONFIG REQUIRED)
endif()

foreach(test IN ITEMS basics)
  add_executable(libtrim-tests.${test} ${test}/driver.c)
  target_link_libraries(libtrim-tests.${test} PRIVATE trim::trim)
  add_test(NAME libtrim-tests.${test} COMMAND libtrim-tests.${test})
endforeach()
