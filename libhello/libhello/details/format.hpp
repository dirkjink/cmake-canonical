// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#pragma once

#include <libhello/export.hpp>

#include <string>
#include <string_view>

// Public-facing implementation detail: installed and, as every function of
// an installed header that a source file defines, exported (CODE-25), so a
// build that uses it links in the static and the shared variant alike. It
// is no API promise: the directory details/ says so (LAY-4).
namespace hello::details {
LIBHELLO_EXPORT std::string decorate(std::string_view s);
}
