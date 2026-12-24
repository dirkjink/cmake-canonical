// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libtrim/libtrim.h>

#include <stddef.h>
#include <string.h>

static bool trims_to(const char *text, const char *expected) {
  const struct trim_text result = trim_blanks(text, strlen(text));
  return result.size == strlen(expected) &&
         memcmp(result.data, expected, result.size) == 0;
}

int main(void) {
  // What is tested: trim_blanks() leaves out blanks at both ends only, and
  //   accepts a text without any other character.
  // Success criteria: "\t Ada \r\n" gives "Ada"; "Ada Lovelace" stays as it
  //   is; " \v\f " and "" give size 0; a null text of size 0 gives null and
  //   size 0.
  // Why it matters: callers read exactly size characters from data; a bound
  //   that is off by one drops a letter or reads outside the text.
  if (!trims_to("\t Ada \r\n", "Ada")) {
    return 1;
  }
  if (!trims_to("Ada Lovelace", "Ada Lovelace")) {
    return 2;
  }
  if (!trims_to(" \v\f ", "") || !trims_to("", "")) {
    return 3;
  }
  const struct trim_text empty = trim_blanks(nullptr, 0);
  if (empty.data != nullptr || empty.size != 0) {
    return 4;
  }
  return 0;
}
