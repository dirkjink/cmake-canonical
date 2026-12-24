// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

// Black-box test: uses only the public API, exactly as a consumer would.
#include <libtrim/libtrim.h>
#include <libtrim/version.h>

#include <stdio.h>
#include <string.h>

int main(void) {
  // What is tested: the public API as a consumer in C sees it: trim_blanks()
  //   and the generated version header, linked as trim::trim.
  // Success criteria: trim_blanks(" CMake ") gives "CMake", and
  //   LIBTRIM_VERSION_STR is "major.minor.patch" of the three version
  //   macros.
  // Why it matters: it runs against the build tree and, in CI, against the
  //   installation of a package in C, so it catches what the package forgets
  //   to install or export.
  const char *text = " CMake ";
  const struct trim_text result = trim_blanks(text, strlen(text));
  if (result.size != 5 || memcmp(result.data, "CMake", 5) != 0) {
    return 1;
  }
  char version[64];
  (void)snprintf(version, sizeof version, "%d.%d.%d", LIBTRIM_VERSION_MAJOR,
                 LIBTRIM_VERSION_MINOR, LIBTRIM_VERSION_PATCH);
  if (strcmp(version, LIBTRIM_VERSION_STR) != 0) {
    return 2;
  }
  return 0;
}
