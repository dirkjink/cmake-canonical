# Functional tests of the program: in-tree against the built target, or
# standalone against an installed binary:
#   cmake -S hello/tests -B build/hello-tests -DCMAKE_PROGRAM_PATH=<install-prefix>/bin
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then configure with -B <dir> or a preset.")
endif()
project(hello-tests LANGUAGES NONE)

if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()
if(TARGET hello)
  set(hello_exe $<TARGET_FILE:hello>)
else()
  find_program(hello_exe hello REQUIRED)
endif()

# What is tested: the program greets the name given as its first argument.
# Success criteria: `hello CMake` prints a line starting with
#   "Hello, <CMake>!".
# Why it matters: it runs the built or the installed binary, as a user does.
add_test(NAME hello-tests.basics COMMAND ${hello_exe} CMake)
set_tests_properties(hello-tests.basics PROPERTIES
  PASS_REGULAR_EXPRESSION "^Hello, <CMake>!")

# What is tested: the program without arguments greets the default name.
# Success criteria: `hello` prints a line starting with "Hello, <World>!".
# Why it matters: the default is documented behavior; it must not turn into
#   an empty name or a crash on a missing argument.
add_test(NAME hello-tests.default-name COMMAND ${hello_exe})
set_tests_properties(hello-tests.default-name PROPERTIES
  PASS_REGULAR_EXPRESSION "^Hello, <World>!")
