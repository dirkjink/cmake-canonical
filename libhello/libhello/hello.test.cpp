#include <libhello/hello.hpp>

int main() { return hello::greet("World") == "Hello, <World>!" ? 0 : 1; }
