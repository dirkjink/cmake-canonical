# Licensing explained

How the repository states copyright, license and authorship, why it does
it this way, and how to do it in a new file. The rules are in the
specification: [licensing](../spec/licensing.md). This page explains the
rules of the repository; it is no legal advice.

## In short

A new file starts with this header, in the comment syntax of its format:

```cpp
// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT
```

`reuse` writes it into a file without one, and checks every file:

```sh
pip install --require-hashes -r .github/requirements.txt   # in a venv
reuse annotate --copyright "<holder>" --year <year> --license <identifier> <file>...
reuse lint
```

For a file name it does not know, such as `version.hpp.in` or
`libhello.dox`, `annotate` needs the comment syntax: `--style cppsingle`
for `//`, `--style python` for `#`.

## Headers and `REUSE.toml` {#headers}

**Why every file** ([LIC-1](../spec/licensing.md#lic-1)): files are copied
one at a time, into other projects and other repositories, and the
`LICENSE` in the root does not travel with them. With the header, the file
itself says who holds the copyright and what may be done with it.

**Why the REUSE form:** the [REUSE specification](https://reuse.software/)
is read by people and by tools: `reuse lint` checks that no file is
missing, and license scanners understand the SPDX lines without guessing
from prose.

**Why `REUSE.toml` for the rest:** JSON has no comments, a header in a
fuzz corpus file or a test input changes the test, and in Markdown it would
be noise at the top of every page. For these, `REUSE.toml` states holder
and license by path. Its annotation has `precedence = "override"`: the
files are not searched for SPDX lines, because a documentation page like
this one shows them as examples. A file with a header is not listed there.

When a script or a program contains such a line as text, not as its own
statement, `reuse lint` reads it all the same. Build the string from two
parts, as `adopt-template.py` does, or put the lines between
`REUSE-IgnoreStart` and `REUSE-IgnoreEnd` in comments.

## The header {#header}

**One line per holder** ([LIC-2](../spec/licensing.md#lic-2)). The tag may
occur more than once in a file:

```cpp
// SPDX-FileCopyrightText: 2024-2026 Dirk Example
// SPDX-FileCopyrightText: 2025 Max Mustermann <max@example.org>
// SPDX-FileCopyrightText: Example GmbH
//
// SPDX-License-Identifier: MIT
```

Another holder is one more line, and no existing line changes. The empty
comment line separates who from what, and is what `reuse annotate` writes
as well *(tested)*.

| Tag | Says | More than once |
| --- | --- | --- |
| `SPDX-FileCopyrightText` | who holds the copyright | yes, one line per holder |
| `SPDX-FileContributor` | who worked on the file without holding the copyright | yes, one line per person |
| `SPDX-License-Identifier` | the license | REUSE allows it; here one line with an expression |

**Years are optional.** These forms are all valid *(tested with reuse
6.3.0)*: `2026 <holder>`, `2020-2026 <holder>`,
`2020, 2022, 2024-2026 <holder>` and `<holder>`. The year is that of the
first publication; nobody has to raise it every January, and Git knows the
rest.

**An e-mail address is optional too.** In a public repository it is
public for good, in every copy of the file: leave it out unless the holder
wants it there.

**One license line, because several are ambiguous to a reader.** Two lines
do not say whether both licenses apply or the user may choose; the
expression does: `MIT AND Apache-2.0` or `MIT OR Apache-2.0`.

## Holders, contributors and authors {#authors}

**The holder is not always the author.** Who writes code for an employer
usually does not hold the copyright: the company is the holder, the people
can be named as contributors:

```cpp
// SPDX-FileCopyrightText: 2024-2026 Example GmbH
// SPDX-FileContributor: Dirk Example
// SPDX-FileContributor: Max Mustermann
//
// SPDX-License-Identifier: Apache-2.0
```

**No list of authors** ([LIC-6](../spec/licensing.md#lic-6)): who wrote
what is in the Git history, which is always complete; a file `AUTHORS`
goes stale with the first forgotten entry. `SPDX-FileContributor` is for a
name that should stay with the file when it leaves the repository.

**Contributions come under the project's license,** and contributors keep
their copyright. That is what GitHub's terms of service say for a public
repository with a license; `CONTRIBUTING.md` says it for every other way a
change can arrive. A small change needs no line of its own. There is no
contributor agreement and no sign-off (DCO): a project that needs proof of
origin adds the DCO check to its required checks.

## License texts {#texts}

[LIC-3](../spec/licensing.md#lic-3) puts the same text in three places,
each for another reader:

- **`LICENSE`** in the root, for people and for GitHub, which shows the
  license of the repository from it;
- **`LICENSES/<identifier>.txt`**, for REUSE: the text of every license a
  file names. `reuse lint` fails on a missing and on an unused one;
  `reuse download <identifier>` fetches it. It is the general text; the
  holder is in the files;
- **`LICENSE` in each package,** because a package installs it
  ([LIC-4](../spec/licensing.md#lic-4)) and uses no path outside its
  directory ([LAY-6](../spec/layout.md#lay-6)). The standalone build
  compares the installed copy with the one in the root, so a copy that was
  forgotten in a change fails.

The SBOM takes the license of the project from `license` in `vcpkg.json`.

## Installation {#installation}

The MIT License, like most others, wants its text to go along with every
copy, also a compiled one. A package therefore installs it with its
library or program:

```cmake
install(FILES LICENSE
  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/libhello)
```

`CMAKE_INSTALL_DOCDIR` would be the other candidate, but it is a cache
variable named after the first project that includes `GNUInstallDirs`: in a
build of the whole workspace, every package would install into the same
directory.

**Not solved: the licenses of linked dependencies.** A program that links
a vcpkg port statically contains its code and needs its notice as well.
vcpkg puts the texts into
`vcpkg_installed/<triplet>/share/<port>/copyright`, and the
[SBOM](vcpkg.md#sbom) names the licenses; whoever ships binaries adds the
texts to the package. The release of this repository contains sources only
([releasing](releasing.md)).

## Foreign code {#foreign-code}

A library comes in as a [dependency](dependencies.md) with its own license
file, and the register of submodules and `license` in an overlay port name
it. A single file or function copied from elsewhere keeps its
license, and its statements are converted into the header
([LIC-5](../spec/licensing.md#lic-5)), so that people and `reuse lint` find
them in the same form in every file:

| Original | In the header |
| --- | --- |
| `Copyright (c) 2015-2019 Jane Roe <jane@example.org>` | `SPDX-FileCopyrightText: 2015-2019 Jane Roe <jane@example.org>` |
| `Author: Max Mustermann`, who is not named as a holder | `SPDX-FileContributor: Max Mustermann` |
| "Distributed under the Boost Software License, Version 1.0", or its full text | `SPDX-License-Identifier: BSL-1.0`, the text in `LICENSES/BSL-1.0.txt` |
| "Modified 2021: faster lookup", an exception to the license, a required attribution, a disclaimer the license text does not contain | no SPDX line says it: stays in its wording |

```cpp
// SPDX-FileCopyrightText: 2015-2019 Jane Roe <jane@example.org>
// SPDX-FileContributor: Max Mustermann
//
// SPDX-License-Identifier: BSL-1.0

// Modified 2021: faster lookup.
```

1. Check that its license may be combined with the project's.
2. Compare the license text with the one SPDX lists. Only if they agree,
   apart from the names and years in the copyright line, does the
   identifier stand for it. A changed text gets `LicenseRef-<name>`, and
   its own wording goes into `LICENSES/LicenseRef-<name>.txt`.
3. Convert the statements by hand, and read the diff: every name, year and
   condition of the old comment is in the new one. When in doubt, keep the
   original wording.
4. If you change the file, add your own holder line. If your part is under
   another license, the expression names both: `MIT AND BSL-1.0`.
5. `reuse download <identifier>` puts the text into `LICENSES/`.

**Do not use `reuse annotate` on such a file.** It replaces the first
comment: it kept the old copyright lines, unconverted, and silently
dropped the author, the note about the modification and a permission notice
*(tested with reuse 6.3.0)*. It is for files without a comment at the top.

## Another license for the project {#another-license}

A project made from the template chooses its license at the adoption, with
`--license` and `--license-file` of `adopt-template.py`. Later, these places
name it: `LICENSE` in the root and in every package, `LICENSES/`, the
headers (`SPDX-License-Identifier`), `REUSE.toml`, `license` in every
`vcpkg.json`, and the README. Contributions from others came under the old
license and stay under its terms: a permissive one such as MIT lets them go
along if its notices stay, for anything else their holders have to agree.

A license that SPDX does not list, a proprietary one for example, gets the
identifier `LicenseRef-<name>` and its text in
`LICENSES/LicenseRef-<name>.txt`.

<!-- template:begin -->
## Code taken from the template {#template-code}

The template is under the MIT License, which wants its copyright notice to
stay in copies. For projects made from it, the copyright holder of
cmake-canonical, dirkjink, permits more: **the notice
`2026 dirkjink` may be replaced by the project's own, and the files may be
put under another license.** The adoption script does just that. The
permission covers dirkjink's copyright only: a line that names another
holder stays ([LIC-5](../spec/licensing.md#lic-5)).

<!-- template:end -->
## Checking {#checking}

`reuse lint` runs in the job "Format, spelling and submodules"
([license check](../spec/enforcement.md#license-check)). It reads every
file Git does not ignore, except submodules and the license files
themselves. It does not see whether the named holder is the right one, nor
whether two licenses may be combined; that stays with the
[review](../spec/enforcement.md#review).
