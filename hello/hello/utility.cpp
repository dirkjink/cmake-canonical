// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <hello/utility.hpp>

#include <span>
#include <string_view>

namespace hello_app {
std::string_view pick_name(std::span<char* const> args) {
  return args.size() > 1 ? std::string_view(args[1])
                         : std::string_view("World");
}
}  // namespace hello_app
