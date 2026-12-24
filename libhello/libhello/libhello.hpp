// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

/// \file
/// \brief The greeting and the platform libhello was built for.

#include <libhello/export.hpp>

#include <string>
#include <string_view>

namespace hello {
/// \brief Greets \p name.
/// \param name Who is greeted; may be empty.
/// \return `"Hello, <name>!"`.
LIBHELLO_EXPORT std::string greet(std::string_view name);

/// \brief The platform implementation libhello was built with.
/// \return `"posix"` or `"generic"`, chosen by the CMake cache variable
///         `LIBHELLO_PLATFORM`.
LIBHELLO_EXPORT std::string_view platform();
}  // namespace hello
