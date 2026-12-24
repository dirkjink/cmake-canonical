// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/details/format.hpp>

int main() {
  // What is tested: hello::details::decorate() wraps a name in angle
  //   brackets.
  // Success criteria: decorate("x") returns "<x>".
  // Why it matters: it is the internal step that gives the greeting its
  //   brackets; a unit test reaches it directly, as unit tests reach every
  //   internal (docs/spec/testing.md, TEST-1).
  return hello::details::decorate("x") == "<x>" ? 0 : 1;
}
