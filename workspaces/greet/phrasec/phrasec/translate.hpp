// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

#include <string>
#include <string_view>

namespace phrasec_app {
// The C++ sources generated from one .phrases file.
struct Sources {
  std::string header;
  std::string source;
};

// Translates the text of a .phrases file into C++. path is the file's path
// relative to the root of its package, with '/': the generated header is
// included as <path.hpp>.
//
// A .phrases file names the namespace of the generated functions, then one
// function per line, each with the text it returns; {name} stands for the
// function's argument and occurs exactly once. Empty lines and lines that
// start with '#' are skipped:
//
//   namespace greet::details
//   goodbye = Goodbye, {name}.
//
// Throws std::runtime_error with the path and the line number if the text is
// malformed.
Sources translate(std::string_view text, std::string_view path);
}  // namespace phrasec_app
