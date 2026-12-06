#include <hello/utility.hpp>

#include <array>
#include <string>

int main() {
  std::string program = "hello";
  std::string name = "Ada";
  const std::array<char*, 2> with_name{program.data(), name.data()};
  const std::array<char*, 1> without_name{program.data()};

  if (hello::pick_name(with_name) != "Ada") {
    return 1;
  }
  if (hello::pick_name(without_name) != "World") {
    return 2;
  }
  return 0;
}
