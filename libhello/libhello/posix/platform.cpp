#include <libhello/private/platform.hpp>

#include <unistd.h>

#include <string_view>

static_assert(_POSIX_VERSION > 0, "libhello/posix requires a POSIX system");

namespace hello::details {
std::string_view platform_name() { return "posix"; }
}  // namespace hello::details
