#pragma once

// A program keeps its header in private/ as well (CODE-40).
#if defined(__clang__)
#define APP_FLAG_COMPILER_CLANG() true
#else
#define APP_FLAG_COMPILER_CLANG() false
#endif
