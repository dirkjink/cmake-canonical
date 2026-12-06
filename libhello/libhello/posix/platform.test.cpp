#include <libhello/private/platform.hpp>

int main() { return hello::details::platform_name() == "posix" ? 0 : 1; }
