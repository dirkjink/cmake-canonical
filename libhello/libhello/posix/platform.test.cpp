// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/private/platform.hpp>

int main() {
  // What is tested: the posix implementation of the internal platform layer
  //   reports its own name.
  // Success criteria: hello::details::platform_name() returns "posix".
  // Why it matters: LIBHELLO_PLATFORM selects one implementation at
  //   configure time; this shows that the selected one was built in.
  return hello::details::platform_name() == "posix" ? 0 : 1;
}
