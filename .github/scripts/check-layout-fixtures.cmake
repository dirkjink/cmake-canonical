# Copyright (c) 2026 dirkjink
# Distributed under the terms of the MIT License.
# SPDX-License-Identifier: MIT

# Tests check-layout.cmake on the fixture trees in .github/layout-fixtures/.
#
# - valid-*: complete trees that must pass. valid-flat is the layout of a
#   project without workspaces/ (main before nested workspaces existed),
#   valid-no-vcpkg one that switched vcpkg off, valid-nested one with a
#   nested workspace and real vcpkg ports and features.
# - every other fixture is a violation, named after the rule it violates:
#   fixture.txt names the valid tree it starts from ("base:"), the rule ID
#   the checker must report ("expect:", docs/spec/), files to delete
#   ("remove:") and what is wrong; the other files of the fixture replace
#   or add to the base. It passes only if the checker fails with exactly
#   that rule and no other.
#
# Each tree is put together below build/layout-fixtures/ and made a git
# repository of its own, because the checker lists files with git.
#
# Runs in CI only (job "Layout" of the Build workflow), not as a CTest test:
# the workspace defines no tests of its own, and the checker is tooling of
# the repository, not part of a package.
#
# Usage: cmake -P .github/scripts/check-layout-fixtures.cmake

cmake_minimum_required(VERSION 3.28...4.4)

# Every fixture, by name; a fixture directory not listed here fails the run,
# so none is silently skipped.
set(fixtures
  valid-flat
  valid-nested
  valid-no-vcpkg
  lay-1-not-a-package
  lay-6-parent-include
  lay-6-parent-path
  lay-6-source-dir
  lay-6-environment
  lay-8-missing-presets
  lay-9-target-in-workspace
  lay-9-uppercase
  lay-10-package-not-added
  lay-11-root-order
  lay-12-depth
  lay-13-cross-workspace
  lay-13-other-case
  pre-2-presets-in-package
  pre-3-policy-differs
  pre-3-policy-missing
  dep-1-package-manifest
  dep-2-feature-missing
  dep-2-override-missing
  dep-2-port-missing
  dep-2-root-feature-only
  dep-2-test-port-missing
  dep-3-pin-differs)

get_filename_component(source "${CMAKE_CURRENT_LIST_DIR}/../layout-fixtures" ABSOLUTE)
set(work "${CMAKE_CURRENT_SOURCE_DIR}/build/layout-fixtures")
set(checker "${CMAKE_CURRENT_LIST_DIR}/check-layout.cmake")
find_program(GIT git REQUIRED)

execute_process(COMMAND "${GIT}" ls-files --cached --others --exclude-standard
                WORKING_DIRECTORY "${source}" OUTPUT_VARIABLE listed RESULT_VARIABLE result)
if(NOT result EQUAL 0)
  message(FATAL_ERROR "cannot list ${source}")
endif()
# One path per list element. Line by line, not with ^ in a repeated
# search: before CMake 4.1 (policy CMP0186), string(REGEX MATCHALL) and
# string(REGEX REPLACE) match ^ again where each search continues.
string(REGEX REPLACE "\n$" "" listed "${listed}")
string(REPLACE "\n" ";" listed "${listed}")
set(failures "")
foreach(path IN LISTS listed)
  string(FIND "${path}" "/" slash)
  if(slash LESS 1)
    continue()
  endif()
  string(SUBSTRING "${path}" 0 ${slash} dir)
  if(NOT dir IN_LIST fixtures AND NOT dir IN_LIST failures)
    list(APPEND failures "${dir}")
    message("fixtures: ${dir} is not listed in check-layout-fixtures.cmake")
  endif()
endforeach()

file(REMOVE_RECURSE "${work}")
foreach(fixture IN LISTS fixtures)
  set(tree "${work}/${fixture}")
  set(expect "")
  set(remove "")
  set(meta "${source}/${fixture}/fixture.txt")
  if(NOT IS_DIRECTORY "${source}/${fixture}")
    message("fixtures: ${fixture} is listed but does not exist")
    list(APPEND failures "${fixture}")
    continue()
  endif()
  if(EXISTS "${meta}")
    file(STRINGS "${meta}" lines)
    set(base "")
    foreach(line IN LISTS lines)
      if(line MATCHES "^base: (.+)$")
        set(base "${CMAKE_MATCH_1}")
      elseif(line MATCHES "^expect: ([A-Z]+-[0-9]+)$")
        set(expect "${CMAKE_MATCH_1}")
      elseif(line MATCHES "^remove: (.+)$")
        list(APPEND remove "${CMAKE_MATCH_1}")
      endif()
    endforeach()
    if(base STREQUAL "" OR expect STREQUAL "")
      message("fixtures: ${fixture}/fixture.txt needs \"base:\" and \"expect:\"")
      list(APPEND failures "${fixture}")
      continue()
    endif()
    file(COPY "${source}/${base}/" DESTINATION "${tree}")
    # File by file: file(COPY) skips a target with the same time stamp,
    # which a replaced base file may well have.
    string(LENGTH "${fixture}/" prefix_length)
    foreach(path IN LISTS listed)
      string(FIND "${path}" "${fixture}/" at)
      if(NOT at EQUAL 0)
        continue()
      endif()
      string(SUBSTRING "${path}" ${prefix_length} -1 path)
      if(NOT path STREQUAL "fixture.txt")
        get_filename_component(dir "${tree}/${path}" DIRECTORY)
        file(MAKE_DIRECTORY "${dir}")
        file(COPY_FILE "${source}/${fixture}/${path}" "${tree}/${path}")
      endif()
    endforeach()
    foreach(path IN LISTS remove)
      file(REMOVE "${tree}/${path}")
    endforeach()
  else()
    file(COPY "${source}/${fixture}/" DESTINATION "${tree}")
  endif()
  execute_process(COMMAND "${GIT}" init -q WORKING_DIRECTORY "${tree}" RESULT_VARIABLE result)
  if(NOT result EQUAL 0)
    message(FATAL_ERROR "git init failed in ${tree}")
  endif()

  execute_process(COMMAND "${CMAKE_COMMAND}" -D "LAYOUT_ROOT=${tree}" -P "${checker}"
                  OUTPUT_VARIABLE output ERROR_VARIABLE output RESULT_VARIABLE result)
  string(REGEX MATCHALL "\\[[A-Z]+-[0-9]+\\]" found "${output}")
  list(REMOVE_DUPLICATES found)
  list(TRANSFORM found REPLACE "[][]" "")
  if(expect STREQUAL "")
    if(result EQUAL 0 AND found STREQUAL "")
      message("fixtures: ${fixture}: passes, as expected")
      continue()
    endif()
    message("fixtures: ${fixture}: must pass, but:\n${output}")
  else()
    if(NOT result EQUAL 0 AND found STREQUAL expect)
      message("fixtures: ${fixture}: fails with ${expect}, as expected")
      continue()
    endif()
    message("fixtures: ${fixture}: must fail with ${expect} only, but:\n${output}")
  endif()
  list(APPEND failures "${fixture}")
endforeach()

list(LENGTH failures count)
if(count GREATER 0)
  message(FATAL_ERROR "fixtures: ${count} failed: ${failures}")
endif()
list(LENGTH fixtures count)
message("fixtures: all ${count} as expected")
