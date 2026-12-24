// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/core/text.hpp>

int main() {
  // What is tested: hello::core::enclose() puts the text between prefix and
  //   suffix, also when the text or all three are empty.
  // Success criteria: enclose("[", "x", "]") is "[x]"; enclose("[", "", "]")
  //   is "[]"; enclose("", "", "") is empty.
  // Why it matters: greet() is built on it; an empty part must not add
  //   anything, or the greeting changes for an empty name.
  if (hello::core::enclose("[", "x", "]") != "[x]") {
    return 1;
  }
  if (hello::core::enclose("[", "", "]") != "[]") {
    return 2;
  }
  if (!hello::core::enclose("", "", "").empty()) {
    return 3;
  }
  return 0;
}
