// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/private/platform.hpp>

int main() {
  // What is tested: the generic implementation of the internal platform layer
  //   reports its own name.
  // Success criteria: hello::details::platform_name() returns "generic".
  // Why it matters: LIBHELLO_PLATFORM selects one implementation at
  //   configure time; this shows that the selected one was built in.
  return hello::details::platform_name() == "generic" ? 0 : 1;
}
