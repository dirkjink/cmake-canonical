// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/libhello.hpp>

#include <libhello/core/text.hpp>
#include <libhello/details/format.hpp>
#include <libhello/private/platform.hpp>

#include <string>
#include <string_view>

namespace hello {
std::string greet(std::string_view name) {
  return core::enclose("Hello, ", details::decorate(name), "!");
}

std::string_view platform() { return details::platform_name(); }
}  // namespace hello
