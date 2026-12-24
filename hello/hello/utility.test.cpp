// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <hello/utility.hpp>

#include <array>
#include <string>

int main() {
  // What is tested: hello_app::pick_name() takes the first argument after the
  //   program name and falls back to "World" without one.
  // Success criteria: {"hello", "Ada"} gives "Ada"; {"hello"} gives "World".
  // Why it matters: it is the program's whole command line handling, and an
  //   off-by-one here would greet the program itself.
  std::string program = "hello";
  std::string name = "Ada";
  const std::array<char*, 2> with_name{program.data(), name.data()};
  const std::array<char*, 1> without_name{program.data()};

  if (hello_app::pick_name(with_name) != "Ada") {
    return 1;
  }
  if (hello_app::pick_name(without_name) != "World") {
    return 2;
  }
  return 0;
}
