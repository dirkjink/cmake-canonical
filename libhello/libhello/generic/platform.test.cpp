#include <libhello/private/platform.hpp>

int main() { return hello::details::platform_name() == "generic" ? 0 : 1; }
