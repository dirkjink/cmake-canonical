# cmake-canonical

A CMake workspace of independent packages, each following the P1204R0 layout
(Canonical Project Structure): a library (`libhello`) and a program (`hello`)
that build, test and install on their own or together.

| Page | Contents |
| --- | --- |
| [Toolset](TOOLSET.md) | supported and tested versions of CMake, compilers and code quality tools |
| [Third-party code](THIRD_PARTY.md) | choosing a dependency source; git submodules: inventory, rules, recipes |
| [vcpkg](VCPKG.md) | the vcpkg integration: setup, rules, recipes |

Layout, conventions and usage:
[README](https://github.com/dirkjink/cmake-canonical#readme);
coding conventions: [CONVENTION.md](https://github.com/dirkjink/cmake-canonical/blob/main/CONVENTION.md).
