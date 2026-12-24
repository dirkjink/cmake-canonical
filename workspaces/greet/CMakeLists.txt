# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Nested workspace (superbuild) "greet": composes its packages like the
# repository root does, and builds on its own with its own presets and
# manifest. workspaces/greet/ is the unit that can move into a repository
# of its own (docs/guide/nested-workspaces.md); its packages
# depend only on each other and on the ports of its vcpkg.json.
cmake_minimum_required(VERSION 3.28...4.4)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_CURRENT_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported. Remove CMakeCache.txt "
                      "and CMakeFiles/, then use a preset: cmake --preset dev")
endif()
# Both languages, because the presets set the flags of both.
project(greet-workspace VERSION 0.1.0 LANGUAGES C CXX)

# Top level on its own; in the repository's build the root has done it.
if(PROJECT_IS_TOP_LEVEL)
  include(CTest)
endif()

# In a workspace, the packages' tests are on (as in the root).
set(PHRASEC_BUILD_TESTS ON)
set(LIBGREET_BUILD_TESTS ON)
set(LIBTRIM_BUILD_TESTS ON)
set(GREET_BUILD_TESTS ON)

# Producers first.
add_subdirectory(phrasec)
add_subdirectory(libgreet)
add_subdirectory(libtrim)
add_subdirectory(greet)
