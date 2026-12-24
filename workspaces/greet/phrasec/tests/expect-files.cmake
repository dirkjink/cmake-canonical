# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Runs phrasec on one input and checks its exit code, its whole stderr and
# the files it writes, for the functional tests in CMakeLists.txt next to
# this file.
#
#   cmake -DPROGRAM=<path> -DROOT=<dir> -DOUTPUT=<dir> -DINPUT=<file>
#         "-DFILES=<file>;..." -DEXIT_CODE=<n> "-DERROR=<text>"
#         -P expect-files.cmake
#
# The output directory is <dir>/<file>, so that tests can run in parallel,
# and is removed first.
set(output "${OUTPUT}/${INPUT}")
file(REMOVE_RECURSE "${output}")
execute_process(
  COMMAND "${PROGRAM}" "${ROOT}" "${output}" "${INPUT}"
  RESULT_VARIABLE result
  ERROR_VARIABLE error)
if(NOT result STREQUAL "${EXIT_CODE}")
  message(FATAL_ERROR "${PROGRAM} exited with '${result}', expected ${EXIT_CODE}: ${error}")
endif()
if(NOT error STREQUAL "${ERROR}")
  message(FATAL_ERROR "${PROGRAM} printed '${error}' on stderr, expected '${ERROR}'")
endif()
file(GLOB_RECURSE files RELATIVE "${output}" "${output}/*")
list(SORT files)
if(NOT files STREQUAL "${FILES}")
  message(FATAL_ERROR "${PROGRAM} wrote '${files}', expected '${FILES}'")
endif()
