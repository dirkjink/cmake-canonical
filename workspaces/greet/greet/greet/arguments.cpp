// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <greet/arguments.hpp>

#include <libtrim/libtrim.h>

#include <span>
#include <string_view>

namespace greet_app {
std::string_view addressee(std::span<char* const> args) {
  if (args.size() < 2) {
    return "World";
  }
  const std::string_view name = args[1];
  const trim_text trimmed = trim_blanks(name.data(), name.size());
  return {trimmed.data, trimmed.size};
}
}  // namespace greet_app
