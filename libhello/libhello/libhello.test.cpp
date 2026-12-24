// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/libhello.hpp>

int main() {
  // What is tested: hello::greet() builds the greeting around the name.
  // Success criteria: greet("World") returns exactly "Hello, <World>!";
  //   greet("") returns "Hello, <>!".
  // Why it matters: the greeting is the library's contract; the program and
  //   every other consumer print it unchanged. The API allows an empty
  //   name, which must keep the brackets and add nothing else.
  if (hello::greet("World") != "Hello, <World>!") {
    return 1;
  }
  if (hello::greet("") != "Hello, <>!") {
    return 2;
  }
  return 0;
}
