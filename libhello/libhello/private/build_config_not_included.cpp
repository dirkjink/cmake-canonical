// Not a test: the input of the test libhello.private.build_config.not-included
// in libhello/CMakeLists.txt, which passes only if this file does not compile.
// It reads a flag without including <libhello/private/build_config.hpp>, the
// mistake that an #ifdef or a flag defined as 0 or 1 would let pass
// (rule CODE-41).
#if LIBHELLO_IS(OS_LINUX)
int main() { return 0; }
#endif
