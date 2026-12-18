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
  find_program(greet_exe greet REQUIRED)
endif()

# What is tested: the program bids farewell to the name given as its first
#   argument.
# Success criteria: `greet CMake` prints a line starting with
#   "Goodbye, CMake.".
# Why it matters: it runs the built or the installed binary, as a user does.
add_test(NAME greet-tests.basics COMMAND ${greet_exe} CMake)
set_tests_properties(greet-tests.basics PROPERTIES
  PASS_REGULAR_EXPRESSION "^Goodbye, CMake\\.")

# What is tested: the program without arguments addresses the default name.
# Success criteria: `greet` prints a line starting with "Goodbye, World.".
# Why it matters: the default is documented behavior; it must not turn into
#   an empty name or a crash on a missing argument.
add_test(NAME greet-tests.default-name COMMAND ${greet_exe})
set_tests_properties(greet-tests.default-name PROPERTIES
  PASS_REGULAR_EXPRESSION "^Goodbye, World\\.")
