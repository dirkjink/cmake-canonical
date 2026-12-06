#pragma once

#include <libhello/export.hpp>

#include <string>
#include <string_view>

namespace hello {
// Returns "Hello, <name>!".
LIBHELLO_EXPORT std::string greet(std::string_view name);

// Returns the platform implementation libhello was built with
// ("posix" or "generic").
LIBHELLO_EXPORT std::string_view platform();
}  // namespace hello
