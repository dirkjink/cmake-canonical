// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

/// \file
/// \brief Text building blocks.

#include <libhello/export.hpp>

#include <string>
#include <string_view>

namespace hello::core {
/// \brief Encloses \p text in \p prefix and \p suffix.
/// \param prefix Put in front of \p text.
/// \param text The text to enclose.
/// \param suffix Put after \p text.
/// \return `prefix + text + suffix`; empty if all three are empty.
LIBHELLO_EXPORT std::string enclose(std::string_view prefix,
                                    std::string_view text,
                                    std::string_view suffix);
}  // namespace hello::core
