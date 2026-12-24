// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libtrim/libtrim.h>

#include <stddef.h>

// Not isspace(): its answer depends on the locale, and a negative char is
// undefined behavior there.
static bool is_blank(char c) { return c == ' ' || (c >= '\t' && c <= '\r'); }

struct trim_text trim_blanks(const char *data, size_t size) {
  size_t first = 0;
  while (first < size && is_blank(data[first])) {
    ++first;
  }
  size_t last = size;
  while (last > first && is_blank(data[last - 1])) {
    --last;
  }
  // Without the condition, the empty text would add 0 to a null pointer,
  // which is undefined in C (unlike in C++).
  const struct trim_text result = {
      .data = first == 0 ? data : data + first,
      .size = last - first,
  };
  return result;
}
