// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libgreet/libgreet.hpp>

int main() {
  // What is tested: greet::farewell() puts the name between the fixed text.
  // Success criteria: farewell("World") returns exactly "Goodbye, World.",
  //   and farewell("") returns "Goodbye, .".
  // Why it matters: the farewell is the library's contract; the program
  //   prints it unchanged, an empty name included.
  if (greet::farewell("World") != "Goodbye, World.") {
    return 1;
  }
  if (greet::farewell("") != "Goodbye, .") {
    return 2;
  }
  return 0;
}
