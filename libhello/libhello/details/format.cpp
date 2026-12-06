#include <libhello/details/format.hpp>

#include <libhello/core/text.hpp>

#include <string>
#include <string_view>

namespace hello::details {
std::string decorate(std::string_view s) { return core::enclose("<", s, ">"); }
}  // namespace hello::details
