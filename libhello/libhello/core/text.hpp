#pragma once

#include <libhello/export.hpp>

#include <string>
#include <string_view>

namespace hello::core {
// Returns prefix + text + suffix.
LIBHELLO_EXPORT std::string enclose(std::string_view prefix,
                                    std::string_view text,
                                    std::string_view suffix);
}  // namespace hello::core
