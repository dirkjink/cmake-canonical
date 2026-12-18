#include <greet/arguments.hpp>
#include <libgreet/farewell.hpp>

#include <cstddef>
#include <iostream>
#include <span>

int main(int argc, char** argv) {
  const std::span<char* const> args(argv, static_cast<std::size_t>(argc));
  std::cout << greet::farewell(greet_app::addressee(args)) << '\n';
  return 0;
}
