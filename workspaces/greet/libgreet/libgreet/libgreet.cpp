#include <libgreet/libgreet.hpp>

#include <libgreet/private/texts.phrases.hpp>

#include <string>
#include <string_view>

namespace greet {
std::string farewell(std::string_view name) { return details::goodbye(name); }
}  // namespace greet
