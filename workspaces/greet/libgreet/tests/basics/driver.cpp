// Black-box test: uses only the public API, exactly as a consumer would.
#include <libgreet/farewell.hpp>

int main() {
  // What is tested: the public API as a consumer sees it: farewell(), linked
  //   as greet::greet.
  // Success criteria: farewell("CMake") returns "Goodbye, CMake.".
  // Why it matters: it runs against the build tree and, in CI, against the
  //   installation of the nested workspace's package, so it catches what the
  //   package forgets to install or export.
  return greet::farewell("CMake") == "Goodbye, CMake." ? 0 : 1;
}
