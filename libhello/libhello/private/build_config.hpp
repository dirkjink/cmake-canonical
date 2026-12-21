#pragma once

// Internal: the one file of libhello that tests the macros the compiler and
// the platform predefine (_WIN32, __linux__, __clang__, __GNUC__, ...),
// rule CODE-40. Everything else reads its flags through LIBHELLO_IS() (rule
// CODE-41):
//
//   #if LIBHELLO_IS(OS_LINUX)
//
// A flag name that does not exist, or a file that uses LIBHELLO_IS() without
// including this header, does not compile. An #ifdef or a macro defined as 0
// or 1 would compile and silently take the wrong branch
// (docs/guide/code.md, "Platform code"). Never installed.
//
// The flag name is macro-expanded before it is pasted: a name that is a macro
// itself, such as `linux` with GNU extensions, gives a hard error, not a
// silent one.

// The flags must be macros: only the preprocessor can steer an #include or a
// declaration that does not compile on every target, which constexpr cannot.
// They expand to true or false, which #if evaluates as 1 and 0 in C++ and the
// constants below take without a conversion.
// NOLINTBEGIN(cppcoreguidelines-macro-usage)
#define LIBHELLO_CAT_(a, b) a##b
#define LIBHELLO_CAT(a, b) LIBHELLO_CAT_(a, b)
#define LIBHELLO_IS(flag) (LIBHELLO_CAT(LIBHELLO_FLAG_, flag)())

// Operating system: exactly one flag is true. The workspace supports Linux only
// (rule TOOL-2); a project that adds a platform adds its flag here, with a
// test. Android defines __linux__ as well and is no supported platform.
#if defined(__linux__) && !defined(__ANDROID__)
#define LIBHELLO_FLAG_OS_LINUX() true
#else
#error "libhello: unsupported operating system, Linux only (TOOL-2)"
#endif

// Compiler: exactly one flag is true. Clang defines __GNUC__ as well, so it is
// tested first; GCC and Clang are the supported compilers (rule TOOL-5).
#if defined(__clang__)
#define LIBHELLO_FLAG_COMPILER_CLANG() true
#define LIBHELLO_FLAG_COMPILER_GCC() false
#elif defined(__GNUC__)
#define LIBHELLO_FLAG_COMPILER_CLANG() false
#define LIBHELLO_FLAG_COMPILER_GCC() true
#else
#error "libhello: unsupported compiler, GCC and Clang only (TOOL-5)"
#endif
// NOLINTEND(cppcoreguidelines-macro-usage)

namespace hello::details {
// The flags as constants, for code that compiles on every target and only
// behaves differently: if constexpr instead of #if.
inline constexpr bool os_linux = LIBHELLO_IS(OS_LINUX);
inline constexpr bool compiler_clang = LIBHELLO_IS(COMPILER_CLANG);
inline constexpr bool compiler_gcc = LIBHELLO_IS(COMPILER_GCC);
}  // namespace hello::details
