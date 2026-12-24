// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

#include <span>
#include <string_view>

namespace greet_app {
// Returns the first command line argument after the program name, without
// the blanks around it, or "World" if there is none.
std::string_view addressee(std::span<char* const> args);
}  // namespace greet_app
