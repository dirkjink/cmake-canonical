#include <libhello/details/format.hpp>

int main() { return hello::details::decorate("x") == "<x>" ? 0 : 1; }
