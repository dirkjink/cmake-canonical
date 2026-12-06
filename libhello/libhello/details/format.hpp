#pragma once

#include <string>
#include <string_view>

// Public-facing implementation detail: installed, but not exported from a
// shared library and not part of the supported API.
namespace hello::details {
std::string decorate(std::string_view s);
}
