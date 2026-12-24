// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

/// \file
/// \brief Trimming of blanks.

#include <libtrim/export.h>

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/// \brief A part of a text that somebody else owns; not zero-terminated.
struct trim_text {
  /// \brief The first character; null only if the whole text was null.
  const char *data;
  /// \brief The number of characters.
  size_t size;
};

/// \brief Leaves out the blanks at both ends of a text.
///
/// Blanks are the ASCII characters space, `\t`, `\n`, `\v`, `\f` and `\r`,
/// whatever the locale. Nothing is copied: the result points into \p data
/// and is valid as long as it is.
/// \param data The text; may be null if \p size is 0.
/// \param size The number of characters of the text.
/// \return The text without the blanks at its ends; its size is 0 if the
/// text holds nothing else.
[[nodiscard]] LIBTRIM_EXPORT struct trim_text trim_blanks(const char *data,
                                                          size_t size);

#ifdef __cplusplus
}
#endif
