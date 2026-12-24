# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Added conditionally from the package root (LIBHELLO_PLATFORM).
# Contributes sources and unit tests to the package target only: the target,
# its file sets and all properties are owned by the package root.
target_sources(libhello PRIVATE platform.cpp)
libhello_add_unit_test(platform.test.cpp)
