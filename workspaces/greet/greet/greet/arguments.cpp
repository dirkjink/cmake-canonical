#include <greet/arguments.hpp>

#include <span>
#include <string_view>

namespace greet_app {
std::string_view addressee(std::span<char* const> args) {
  return args.size() > 1 ? std::string_view(args[1])
                         : std::string_view("World");
}
}  // namespace greet_app
