#include <libhello/hello.hpp>

int main() {
  // What is tested: hello::greet() builds the greeting around the name.
  // Success criteria: greet("World") returns exactly "Hello, <World>!".
  // Why it matters: the greeting is the library's contract; the program and
  //   every other consumer print it unchanged.
  return hello::greet("World") == "Hello, <World>!" ? 0 : 1;
}
