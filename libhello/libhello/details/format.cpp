// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/details/format.hpp>

#include <libhello/core/text.hpp>

#include <string>
#include <string_view>

namespace hello::details {
std::string decorate(std::string_view s) { return core::enclose("<", s, ">"); }
}  // namespace hello::details
