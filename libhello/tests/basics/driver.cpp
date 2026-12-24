// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

// Black-box test: uses only the public API, exactly as a consumer would.
#include <libhello/core/text.hpp>
#include <libhello/libhello.hpp>
#include <libhello/version.hpp>

#include <string>

int main() {
  // What is tested: the public API as a consumer sees it: greet(), enclose(),
  //   platform() and the generated version header, linked as hello::hello.
  // Success criteria: each call returns its documented result, and
  //   LIBHELLO_VERSION_STR is "major.minor.patch" of the three version
  //   macros.
  // Why it matters: it runs against the build tree and, in CI, against the
  //   installation, so it catches what the package forgets to install or
  //   export.
  if (hello::greet("CMake") != "Hello, <CMake>!") {
    return 1;
  }
  if (std::to_string(LIBHELLO_VERSION_MAJOR) + "." +
          std::to_string(LIBHELLO_VERSION_MINOR) + "." +
          std::to_string(LIBHELLO_VERSION_PATCH) !=
      LIBHELLO_VERSION_STR) {
    return 2;
  }
  if (hello::core::enclose("(", "x", ")") != "(x)") {
    return 3;
  }
  if (hello::platform().empty()) {
    return 4;
  }
  return 0;
}
