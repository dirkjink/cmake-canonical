// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <libhello/core/text.hpp>

#include <string>
#include <string_view>

namespace hello::core {
std::string enclose(std::string_view prefix, std::string_view text,
                    std::string_view suffix) {
  std::string result;
  result.reserve(prefix.size() + text.size() + suffix.size());
  result.append(prefix).append(text).append(suffix);
  return result;
}
}  // namespace hello::core
