#include <libgreet/libgreet.hpp>

#include <string>
#include <string_view>

namespace greet {
std::string farewell(std::string_view name) {
  std::string result = "Goodbye, ";
  result.append(name).append(".");
  return result;
}
}  // namespace greet
