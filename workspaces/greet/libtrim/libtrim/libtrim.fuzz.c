// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libtrim/libtrim.h>

#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// libFuzzer's entry point; the name is fixed by libFuzzer.
// NOLINTNEXTLINE(readability-identifier-naming)
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size);

static bool is_blank(char c) { return strchr(" \t\n\v\f\r", c) && c != '\0'; }

// NOLINTNEXTLINE(readability-identifier-naming)
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  // What is tested: trim_blanks() with arbitrary bytes, embedded zero bytes
  //   and bytes above 127 included.
  // Success criteria: the result lies inside the text, neither of its ends
  //   is a blank, and everything left out is one.
  // Why it matters: it computes bounds for a text from outside; a wrong one
  //   reads beyond the text or drops characters.
  const char *text = (const char *)data;
  const struct trim_text result = trim_blanks(text, size);

  if (size == 0) {
    if (result.size != 0) {
      abort();
    }
    return 0;
  }
  if (result.data < text || result.data > text + size) {
    abort();
  }
  const size_t before = (size_t)(result.data - text);
  if (result.size > size - before) {
    abort();
  }
  if (result.size > 0 &&
      (is_blank(result.data[0]) || is_blank(result.data[result.size - 1]))) {
    abort();
  }
  for (size_t i = 0; i < size; ++i) {
    const bool left_out = i < before || i >= before + result.size;
    if (left_out && !is_blank(text[i])) {
      abort();
    }
  }
  return 0;
}
