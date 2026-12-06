# Workspace (superbuild): composes independent packages. Each package below
# also builds on its own; nothing here is required by them.
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then use a preset: cmake --preset dev")
endif()
project(hello-workspace LANGUAGES CXX)

include(CTest)

# Packages enable their tests by default only when top-level; in the
# workspace we want all of them.
set(LIBHELLO_BUILD_TESTS ON)
set(HELLO_BUILD_TESTS ON)

# Order matters only for if(NOT TARGET ...) lookups: producers first.
add_subdirectory(libhello)
add_subdirectory(hello)
