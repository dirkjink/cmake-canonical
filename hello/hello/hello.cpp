#include <hello/utility.hpp>
#include <libhello/hello.hpp>

#include <cstddef>
#include <iostream>
#include <span>

int main(int argc, char** argv) {
  const std::span<char* const> args(argv, static_cast<std::size_t>(argc));
  std::cout << hello::greet(hello_app::pick_name(args)) << '\n';
  return 0;
}
