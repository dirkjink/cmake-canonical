#pragma once

#include <string_view>

// Internal: implemented once per platform in libhello/posix/ or
// libhello/generic/, selected by LIBHELLO_PLATFORM. Never installed.
namespace hello::details {
std::string_view platform_name();
}
