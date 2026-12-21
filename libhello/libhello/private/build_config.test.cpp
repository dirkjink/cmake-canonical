#include <libhello/private/build_config.hpp>

// The flags CMake expects, LIBHELLO_TEST_EXPECTED_OS and
// LIBHELLO_TEST_EXPECTED_COMPILER, are given by libhello/CMakeLists.txt from
// its own view of the toolchain. Read in #if, as code reads them; the same
// file without the header, or with a flag name that does not exist, must not
// compile (the tests libhello.private.build_config.*).
#if LIBHELLO_IS(LIBHELLO_TEST_EXPECTED_OS)
constexpr bool expected_os_is_set = true;
#else
constexpr bool expected_os_is_set = false;
#endif

#if LIBHELLO_IS(LIBHELLO_TEST_EXPECTED_COMPILER)
constexpr bool expected_compiler_is_set = true;
#else
constexpr bool expected_compiler_is_set = false;
#endif

int main() {
  // What is tested: the build configuration header reports the operating
  //   system and the compiler that CMake found for this build.
  // Success criteria: the flags of CMake's operating system and compiler
  //   are true in #if, and exactly one of the compiler constants in
  //   hello::details is true.
  // Why it matters: Clang defines __GNUC__ as well. A header that tested
  //   __GNUC__ first would report GCC in the Clang jobs, and code behind
  //   LIBHELLO_IS(COMPILER_GCC) would compile there without a message.
  //
  // Given the constants for code that branches with if constexpr
  constexpr bool one_compiler =
      hello::details::compiler_clang != hello::details::compiler_gcc;
  // Then the flags CMake expects are set, and one compiler is named
  const bool passed =
      expected_os_is_set && expected_compiler_is_set && one_compiler;
  return passed ? 0 : 1;
}
