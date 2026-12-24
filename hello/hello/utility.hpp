// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

#include <span>
#include <string_view>

namespace hello_app {
// Returns the first command line argument after the program name, or "World"
// if there is none.
std::string_view pick_name(std::span<char* const> args);
}  // namespace hello_app
