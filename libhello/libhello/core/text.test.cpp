#include <libhello/core/text.hpp>

int main() {
  if (hello::core::enclose("[", "x", "]") != "[x]") {
    return 1;
  }
  if (!hello::core::enclose("", "", "").empty()) {
    return 2;
  }
  return 0;
}
