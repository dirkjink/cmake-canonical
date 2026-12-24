// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

// Black-box test: uses only the public API, exactly as a consumer would.
#include <libgreet/libgreet.hpp>
#include <libgreet/version.hpp>

#include <string>

int main() {
  // What is tested: the public API as a consumer sees it: farewell() and the
  //   generated version header, linked as greet::greet.
  // Success criteria: farewell("CMake") returns "Goodbye, CMake.", and
  //   LIBGREET_VERSION_STR is "major.minor.patch" of the three version
  //   macros.
  // Why it matters: it runs against the build tree and, in CI, against the
  //   installation of the nested workspace's package, so it catches what the
  //   package forgets to install or export.
  if (greet::farewell("CMake") != "Goodbye, CMake.") {
    return 1;
  }
  if (std::to_string(LIBGREET_VERSION_MAJOR) + "." +
          std::to_string(LIBGREET_VERSION_MINOR) + "." +
          std::to_string(LIBGREET_VERSION_PATCH) !=
      LIBGREET_VERSION_STR) {
    return 2;
  }
  return 0;
}
