// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/private/platform.hpp>

#include <string_view>

// Portable fallback without any platform API.
namespace hello::details {
std::string_view platform_name() { return "generic"; }
}  // namespace hello::details
