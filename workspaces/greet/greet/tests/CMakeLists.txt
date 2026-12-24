# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Functional tests of the program: in-tree against the built target, or
# standalone against an installed binary:
#   cmake -S workspaces/greet/greet/tests -B build/greet-tests -DCMAKE_PROGRAM_PATH=<install-prefix>/bin
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(greet-tests LANGUAGES NONE)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
if(TARGET greet)
  set(greet_exe $<TARGET_FILE:greet>)
else()
  # Only the given CMAKE_PROGRAM_PATH, never the PATH, and looked up anew
  # on every configure: a stale or system-wide greet would test the wrong
  # binary.
  find_program(greet_exe greet REQUIRED NO_CACHE NO_DEFAULT_PATH
    PATHS ${CMAKE_PROGRAM_PATH})
endif()

# Each test runs the program through expect-output.cmake, which checks the
# exit code and the whole output.
set(expect ${CMAKE_COMMAND} -DPROGRAM=${greet_exe})
set(expect_script -P ${CMAKE_CURRENT_SOURCE_DIR}/expect-output.cmake)

# What is tested: the program bids farewell to the name given as its first
#   argument.
# Success criteria: `greet CMake` prints exactly the line "Goodbye, CMake."
#   and exits with 0.
# Why it matters: it runs the built or the installed binary, as a user does.
add_test(NAME greet-tests.basics
  COMMAND ${expect} -DARGS=CMake "-DEXPECTED=Goodbye, CMake." ${expect_script})

# What is tested: the program without arguments addresses the default name.
# Success criteria: `greet` prints exactly the line "Goodbye, World." and
#   exits with 0.
# Why it matters: the default is documented behavior; it must not turn into
#   an empty name or a crash on a missing argument.
add_test(NAME greet-tests.default-name
  COMMAND ${expect} "-DEXPECTED=Goodbye, World." ${expect_script})
