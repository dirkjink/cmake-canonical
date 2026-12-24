// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

/// \file
/// \brief The farewell.

#include <libgreet/export.hpp>

#include <string>
#include <string_view>

namespace greet {
/// \brief Bids farewell to \p name.
/// \param name Who is addressed; may be empty.
/// \return `"Goodbye, name."`.
LIBGREET_EXPORT std::string farewell(std::string_view name);
}  // namespace greet
