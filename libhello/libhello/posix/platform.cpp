// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/private/platform.hpp>

#include <string_view>

#include <unistd.h>

static_assert(_POSIX_VERSION > 0, "libhello/posix requires a POSIX system");

namespace hello::details {
std::string_view platform_name() { return "posix"; }
}  // namespace hello::details
