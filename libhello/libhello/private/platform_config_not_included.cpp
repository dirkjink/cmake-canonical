// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

// Not a test: the input of the test
// libhello.private.platform_config.not-included in libhello/CMakeLists.txt,
// which passes only if this file does not compile. It reads a flag without
// including <libhello/private/platform_config.hpp>, the mistake that an
// #ifdef or a flag defined as 0 or 1 would let pass (rule PLAT-5).
#if LIBHELLO_IS(OS_LINUX)
int main() { return 0; }
#endif
