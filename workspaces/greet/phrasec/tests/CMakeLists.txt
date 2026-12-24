# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Functional tests of the program: in-tree against the built target, or
# standalone against an installed binary:
#   cmake -S workspaces/greet/phrasec/tests -B build/phrasec-tests -DCMAKE_PROGRAM_PATH=<install-prefix>/bin
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(phrasec-tests LANGUAGES NONE)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
if(TARGET phrasec)
  set(phrasec_exe $<TARGET_FILE:phrasec>)
else()
  # Only the given CMAKE_PROGRAM_PATH, never the PATH, and looked up anew
  # on every configure: a stale or system-wide phrasec would test the wrong
  # binary.
  find_program(phrasec_exe phrasec REQUIRED NO_CACHE NO_DEFAULT_PATH
    PATHS ${CMAKE_PROGRAM_PATH})
endif()

# Each test runs the program on a file next to this one through
# expect-files.cmake, which checks the exit code, stderr and the files
# written.
set(expect ${CMAKE_COMMAND} -DPROGRAM=${phrasec_exe} -DROOT=${CMAKE_CURRENT_SOURCE_DIR}
  -DOUTPUT=${CMAKE_CURRENT_BINARY_DIR}/generated)
set(expect_script -P ${CMAKE_CURRENT_SOURCE_DIR}/expect-files.cmake)

# What is tested: the program translates a file.
# Success criteria: it exits with 0, prints nothing on stderr and writes
#   exactly hello.phrases.hpp and hello.phrases.cpp into the output
#   directory, which did not exist before.
# Why it matters: a build declares these two names before the program runs
#   (rule CMK-20); another name or a third file would not be compiled.
add_test(NAME phrasec-tests.basics
  COMMAND ${expect} -DINPUT=hello.phrases
    "-DFILES=hello.phrases.cpp;hello.phrases.hpp" -DEXIT_CODE=0 -DERROR=
    ${expect_script})

# What is tested: the program on a malformed file.
# Success criteria: it exits with 1, names the file and the line on stderr
#   and writes nothing.
# Why it matters: a half-written output would be newer than its input, and
#   the next build would take it for complete.
add_test(NAME phrasec-tests.malformed-input
  COMMAND ${expect} -DINPUT=malformed.phrases -DFILES= -DEXIT_CODE=1
    "-DERROR=phrasec: malformed.phrases:3: expected {name} exactly once\n"
    ${expect_script})
