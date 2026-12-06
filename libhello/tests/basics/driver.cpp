// Black-box test: uses only the public API, exactly as a consumer would.
#include <libhello/core/text.hpp>
#include <libhello/hello.hpp>
#include <libhello/version.hpp>

#include <cstring>

int main() {
  if (hello::greet("CMake") != "Hello, <CMake>!") {
    return 1;
  }
  if (std::strlen(LIBHELLO_VERSION_STR) == 0) {
    return 2;
  }
  if (hello::core::enclose("(", "x", ")") != "(x)") {
    return 3;
  }
  if (hello::platform().empty()) {
    return 4;
  }
  return 0;
}
