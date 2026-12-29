#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT
"""Turn a copy of the cmake-canonical template into a project of its own.

Run once, in the root of a repository created from the template
(docs/guide/template.md). It rewrites every text file and renames every path:

- the repository: dirkjink/cmake-canonical -> <owner>/<repo>, the Pages
  site dirkjink.github.io/cmake-canonical -> <owner>.github.io/<repo>, and
  the copyright holder "2026 dirkjink" in LICENSE, REUSE.toml and the file
  headers -> "<year> <holder>";
- the license, with --license: the file headers, REUSE.toml, "license" in
  the manifests and the README badge name it, and the text given with
  --license-file replaces LICENSE, the packages' LICENSE files and
  LICENSES/MIT.txt. Without it, the project stays under the MIT License;
- the example packages, by the template's one naming pattern: library
  libhello -> lib<name>, namespace, exported target and program hello ->
  <name>, macros LIBHELLO_* / HELLO_* -> LIB<NAME>_* / <NAME>_*. The greeting
  "Hello, <World>!" starts with a capital letter and stays;
- the description in vcpkg.json and mkdocs.yml, if given;
- the links to the specification, the guide and the decision records, which
  stay in the template (docs/decisions/0006-documents-stay-in-the-template.md):
  they lead to the template's published pages, in the navigation of the
  site too.

Then it removes what only the template needs: every block between a line
containing "template:begin" and one containing "template:end" (the template
check in build.yml, the documents in the site's navigation and start page,
the README section), docs/spec/, docs/guide/, docs/decisions/, the tests of the layout checker (check-layout-fixtures.cmake with its trees in
.github/layout-fixtures/) and this script. The checker itself stays: the
project checks its own layout with it.

The example of a nested workspace, workspaces/greet/, goes too, unless
--keep-nested-example is given: its directory, every block between
"nested-example:begin" and "nested-example:end" (its add_subdirectory() in
the top-level CMakeLists.txt, its API reference link), and its options and
targets in CMakePresets.json (LIBGREET_*, LIBTRIM_* and the like). The policy file
CMakePresets.policy.json and its include stay: a project without
workspaces/ is valid with them (docs/spec/presets.md, PRE-3). With --keep-nested-example only the marker lines go.

Binary files (fuzz corpus inputs with zero bytes) are left as they are.
A name of another length moves the continuation lines of a wrapped
declaration out of place, so the C and C++ sources are formatted at the
end, with the first clang-format 19 or newer on the PATH (rule TOOL-6);
without one, the script says so and the sources are to be formatted
before the first commit. Nothing is committed: review with `git status` and `git diff`, build with
`cmake --workflow --preset ci`, then commit.

Usage: python3 .github/scripts/adopt-template.py --owner <owner> --repo <repo>
           --name <name> [--holder <copyright holder>] [--year <year>]
           [--license <SPDX id> --license-file <text>]
           [--description <text>] [--keep-nested-example]
"""

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

OLD_OWNER = "dirkjink"
OLD_REPO = "cmake-canonical"
OLD_COPYRIGHT = "2026 dirkjink"
OLD_LICENSE = "MIT"
# One SPDX identifier, or LicenseRef-<name> for a license SPDX does not list.
LICENSE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]*$")
SELF = Path(".github/scripts/adopt-template.py")
TEMPLATE_ONLY = [Path(".github/scripts/test-adopt-template.py"),
                 Path(".github/scripts/check-layout-fixtures.cmake"), SELF]
# The trees that the layout checker is tested on; it changes only in the
# template, so only the template tests it.
LAYOUT_FIXTURES = Path(".github/layout-fixtures")
# The documents that a project links to instead of keeping a copy, and the
# address of the site that publishes them. CONVENTION.md goes with the project.
DOCUMENTS = ("spec", "guide", "decisions")
TEMPLATE_SITE = f"{OLD_OWNER}.github.io/{OLD_REPO}"
DOCUMENT_LINK_RE = re.compile(
    r"\]\((?:\.\./|docs/)?(" + "|".join(DOCUMENTS) + r")/([a-z0-9-]+)\.md(#[^)\s]*)?\)")
TEST_CATALOG = Path(".github/scripts/generate-test-catalog.py")
TEMPLATE_DIRS = [LAYOUT_FIXTURES, *(Path("docs", name) for name in DOCUMENTS)]
BEGIN, END = "template:begin", "template:end"
# The example of a nested workspace and what names it outside its directory.
NESTED_EXAMPLE = Path("workspaces/greet")
NESTED_BEGIN, NESTED_END = "nested-example:begin", "nested-example:end"
NESTED_PRESET_PREFIXES = ("LIBGREET_", "libgreet_", "LIBTRIM_", "libtrim_")
# Names of its packages and targets, not available while it is kept.
NESTED_NAMES = {"greet", "phrasec", "trim"}
# A package name is a C++ namespace, a CMake target and a file name at once.
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
# vcpkg's rule for the manifest's "name", which is the repository's name.
REPO_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?$")
# C++20 keywords and names reserved by CMake/CTest or the standard library.
RESERVED_NAMES = set("""
alignas alignof and and_eq asm auto bitand bitor bool break case catch char
char8_t char16_t char32_t class compl concept const consteval constexpr constinit
const_cast continue co_await co_return co_yield decltype default delete do double
dynamic_cast else enum explicit export extern false float for friend goto if
inline int long mutable namespace new noexcept not not_eq nullptr operator or
or_eq private protected public register reinterpret_cast requires return short
signed sizeof static static_assert static_cast struct switch template this
thread_local throw true try typedef typeid typename union unsigned using virtual
void volatile wchar_t while xor xor_eq std main all clean help install test package
package_source edit_cache rebuild_cache uninstall
""".split())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--owner", required=True, help="GitHub user or organization")
    parser.add_argument("--repo", required=True, help="repository name: lowercase, digits, '-'")
    parser.add_argument("--name", required=True, help="package name: library lib<name>, program <name>")
    parser.add_argument("--holder", help="copyright holder (default: the owner)")
    parser.add_argument("--year", type=int, default=datetime.date.today().year)
    parser.add_argument("--license", default=OLD_LICENSE, help="SPDX identifier (default: MIT)")
    parser.add_argument("--license-file", type=Path, help="the text of a license other than MIT")
    parser.add_argument("--description", help="one sentence for vcpkg.json and the docs site")
    parser.add_argument("--keep-nested-example", action="store_true",
                        help="keep the example nested workspace workspaces/greet/")
    args = parser.parse_args()
    if not OWNER_RE.fullmatch(args.owner):
        parser.error(f"--owner {args.owner!r} is not a GitHub user or organization name")
    if not REPO_RE.fullmatch(args.repo):
        parser.error(f"--repo {args.repo!r}: lowercase letters, digits and single '-' only (vcpkg's rule)")
    if not NAME_RE.fullmatch(args.name) or args.name.startswith("lib") or "hello" in args.name:
        parser.error(f"--name {args.name!r}: lowercase letters, digits and '_', not starting with 'lib'")
    if args.name in RESERVED_NAMES or "__" in args.name:
        parser.error(f"--name {args.name!r} is reserved by C++, CMake or CTest")
    if not LICENSE_RE.fullmatch(args.license):
        parser.error(f"--license {args.license!r} is not a single SPDX identifier")
    if (args.license != OLD_LICENSE) != (args.license_file is not None):
        parser.error("--license other than MIT and --license-file go together")
    if args.keep_nested_example and args.name in NESTED_NAMES:
        parser.error(f"--name {args.name!r} conflicts with --keep-nested-example")
    return args


def replacements(args: argparse.Namespace) -> list[tuple[str, str]]:
    """Ordered (old, new) pairs: the longer, more specific ones first, for
    replace_all()."""
    holder = args.holder or args.owner
    name = args.name
    pairs = [
        # The links that link_documents() has written stay as they are.
        *((f"{TEMPLATE_SITE}/{document}/",) * 2 for document in DOCUMENTS),
        (OLD_COPYRIGHT, f"{args.year} {holder}"),
        # In two parts, so that "reuse lint" does not read them as the
        # license of this script.
        ("SPDX-License-" + f"Identifier: {OLD_LICENSE}", "SPDX-License-" + f"Identifier: {args.license}"),
        ("SPDX-License-" + f'Identifier = "{OLD_LICENSE}"', "SPDX-License-" + f'Identifier = "{args.license}"'),
        (f"[{OLD_LICENSE}](LICENSE)", f"[{args.license}](LICENSE)"),
        (f"badge/License-{OLD_LICENSE}-", f"badge/License-{args.license.replace('-', '--')}-"),
        (f"{OLD_OWNER}.github.io/{OLD_REPO}", f"{args.owner.lower()}.github.io/{args.repo}"),
        (f"{OLD_OWNER}/{OLD_REPO}", f"{args.owner}/{args.repo}"),
        (OLD_REPO, args.repo),
        (OLD_OWNER, args.owner),
        ("LIBHELLO", f"LIB{name.upper()}"),
        ("libhello", f"lib{name}"),
        ("HELLO", name.upper()),
        ("hello", name),
    ]
    return pairs


def replace_all(text: str, pairs: list[tuple[str, str]]) -> str:
    """\\a text with every old string of \\a pairs replaced, in one pass: a
    replacement is never replaced again, so an owner "hello-org" stays
    "hello-org" and does not become "<name>-org". Where several old strings
    match at the same place, the first pair wins; the leftmost match
    always does, so "2026 dirkjink" goes before "dirkjink"."""
    table = dict(pairs)
    pattern = re.compile("|".join(re.escape(old) for old, _ in pairs))
    return pattern.sub(lambda match: table[match.group(0)], text)


def link_documents(text: str) -> str:
    """\a text with every Markdown link to a page of DOCUMENTS leading to the
    template's site: docs/spec/code.md#code-9 -> <site>/spec/code/#code-9."""
    def link(match: re.Match) -> str:
        document, page, anchor = match.groups()
        path = f"{document}/" if page == "index" else f"{document}/{page}/"
        return f"](https://{TEMPLATE_SITE}/{path}{anchor or ''})"
    return DOCUMENT_LINK_RE.sub(link, text)


def link_navigation(text: str) -> str:
    """The navigation in mkdocs.yml, whose pages of the specification and the
    guide are gone with their template blocks: one link each instead."""
    new, count = re.subn(r"^(  - (?:Specification|Guide)):$",
                         lambda match: f"{match[1]}: https://{TEMPLATE_SITE}/"
                                       + ("spec/" if "Spec" in match[1] else "guide/"),
                         text, flags=re.MULTILINE)
    if count != 2:
        sys.exit("error: mkdocs.yml must have the navigation groups Specification and Guide")
    return new


FORMATTED = (".hpp", ".cpp", ".cppm", ".h", ".c")


def find_clang_format() -> str | None:
    """The first clang-format on the PATH of version 19 or newer, the
    version the include order needs (MainIncludeChar, rule CODE-10):
    clang-format, then clang-format-<n> from the newest; None if there is
    none."""
    for name in ["clang-format"] + [f"clang-format-{n}" for n in range(40, 18, -1)]:
        path = shutil.which(name)
        if path is None:
            continue
        version = subprocess.run([path, "--version"], capture_output=True, text=True).stdout
        match = re.search(r"version (\d+)\.", version)
        if match and int(match.group(1)) >= 19:
            return path
    return None


def repository_files() -> list[Path]:
    """Every file of the checkout: tracked, and new ones not ignored."""
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True, text=True,
    ).stdout
    return sorted({Path(p) for p in out.split("\0") if p and Path(p).is_file()})


def drop_blocks(text: str, where: Path, begin: str = BEGIN, end: str = END,
                keep_content: bool = False) -> str:
    """\a text without the marker lines \a begin and \a end, and without the
    lines between them unless \a keep_content."""
    out, inside = [], False
    for line in text.splitlines(keepends=True):
        if begin in line:
            if inside:
                sys.exit(f"error: {where}: nested {begin}")
            inside = True
        elif end in line:
            if not inside:
                sys.exit(f"error: {where}: {end} without {begin}")
            inside = False
        elif not inside or keep_content:
            out.append(line)
    if inside:
        sys.exit(f"error: {where}: {begin} without {end}")
    return "".join(out)


def drop_nested_presets(presets: dict) -> None:
    """Removes the example's options and targets from the parsed presets."""
    for preset in presets.get("configurePresets", []):
        variables = preset.get("cacheVariables")
        if variables:
            for name in [n for n in variables if n.startswith(NESTED_PRESET_PREFIXES)]:
                del variables[name]
            if not variables:
                del preset["cacheVariables"]
    for preset in presets.get("buildPresets", []):
        if "targets" in preset:
            preset["targets"] = [t for t in preset["targets"] if not t.startswith(NESTED_PRESET_PREFIXES)]


def main() -> None:
    args = parse_args()
    if not Path("CMakePresets.json").is_file() or not SELF.is_file():
        sys.exit("error: run this in the root of a repository created from the template")
    pairs = replacements(args)
    license_text = None
    if args.license_file is not None:
        try:
            license_text = args.license_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            sys.exit(f"error: --license-file: {error}")
        if not license_text.strip():
            sys.exit(f"error: --license-file {args.license_file} is empty")

    files = [f for f in repository_files()
             if f not in TEMPLATE_ONLY and not any(d in f.parents for d in TEMPLATE_DIRS)]
    if not args.keep_nested_example:
        files = [f for f in files if NESTED_EXAMPLE not in f.parents]

    # Prepare and validate every text before changing any file or directory.
    old_text = Path(f"LICENSES/{OLD_LICENSE}.txt")
    updates = {}
    for path in files:
        # The packages' copies of LICENSE and the text in LICENSES/ too.
        if license_text is not None and (path.name == "LICENSE" or path == old_text):
            updates[path] = license_text
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        text = data.decode("utf-8")
        new = drop_blocks(text, path)
        new = drop_blocks(new, path, NESTED_BEGIN, NESTED_END, keep_content=args.keep_nested_example)
        if path == Path("CMakePresets.json") and not args.keep_nested_example:
            # Remove the old example before renaming: the new package may
            # itself be called greet when that example is removed.
            document = json.loads(new)
            drop_nested_presets(document)
            new = json.dumps(document, indent=2) + "\n"
        if path == Path("mkdocs.yml"):
            new = link_navigation(new)
        # Only documents and the script that writes one: the self-test of
        # check-docs.py has links of the same form as its test data.
        if path.suffix == ".md" or path == TEST_CATALOG:
            new = link_documents(new)
        new = replace_all(new, pairs)
        if path.suffix == ".json":
            document = json.loads(new)
            if path.name == "vcpkg.json" and "license" in document:
                document["license"] = args.license
            if path == Path("vcpkg.json") and args.description is not None:
                document["description"] = args.description
            new = json.dumps(document, indent=2) + "\n"
        elif path == Path("mkdocs.yml") and args.description is not None:
            # A JSON string is also a YAML double-quoted scalar. Preserve
            # the rest of the YAML, including comments and plugin settings.
            new, count = re.subn(r"^site_description:.*$",
                                lambda _: "site_description: " + json.dumps(args.description),
                                new, flags=re.MULTILINE)
            if count != 1:
                sys.exit("error: mkdocs.yml must have one site_description field")
        if new != text:
            updates[path] = new

    # Paths after contents: the files first, then the directories, the
    # deepest first, so every path is renamed while its parents still have
    # their old names.
    def new_name(path: Path) -> str:
        return path.name.replace("libhello", f"lib{args.name}").replace("hello", args.name)

    directories = {parent for f in files for parent in f.parents if parent != Path(".")}
    paths = files + sorted(directories, key=lambda p: len(p.parts), reverse=True)
    for path in paths:
        destination = path.with_name(new_name(path))
        if destination != path and destination.exists():
            sys.exit(f"error: cannot rename {path}: {destination} already exists")

    for path, content in updates.items():
        path.write_text(content, encoding="utf-8")
    renamed = 0
    for path in paths:
        if new_name(path) != path.name:
            path.rename(path.with_name(new_name(path)))
            renamed += 1

    if license_text is not None:
        old_text.rename(old_text.with_name(f"{args.license}.txt"))
    for path in TEMPLATE_ONLY:
        path.unlink(missing_ok=True)
    for path in TEMPLATE_DIRS:
        shutil.rmtree(path, ignore_errors=True)
    if not args.keep_nested_example:
        shutil.rmtree(NESTED_EXAMPLE, ignore_errors=True)
        if NESTED_EXAMPLE.parent.is_dir() and not any(NESTED_EXAMPLE.parent.iterdir()):
            NESTED_EXAMPLE.parent.rmdir()
    print(f"rewrote {len(updates)} files, renamed {renamed} paths, removed {len(TEMPLATE_ONLY)} template files"
          f" and {len(TEMPLATE_DIRS)} directories")

    sources = [str(f) for f in repository_files() if f.suffix in FORMATTED]
    clang_format = find_clang_format()
    if clang_format is None:
        print("warning: no clang-format 19 or newer on the PATH: format the sources before the first"
              " commit, or the format check fails: clang-format -i $(git ls-files"
              " '*.hpp' '*.cpp' '*.cppm' '*.h' '*.c')", file=sys.stderr)
    elif sources:
        subprocess.run([clang_format, "-i", *sources], check=True)
        print(f"formatted {len(sources)} sources with {clang_format}")
    print("next: git status; cmake --workflow --preset ci; commit;"
          " then .github/scripts/configure-repository.sh (docs/guide/template.md was the guide:"
          f" https://{OLD_OWNER}.github.io/{OLD_REPO}/guide/template/)")


if __name__ == "__main__":
    main()
