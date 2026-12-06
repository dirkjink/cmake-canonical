#!/usr/bin/env python3
# Copyright (c) 2026 dirkjink
# Distributed under the terms of the MIT License.
# SPDX-License-Identifier: MIT
"""Turn a copy of the cmake-canonical template into a project of its own.

Run once, in the root of a repository created from the template
(docs/TEMPLATE.md). It rewrites every text file and renames every path:

- the repository: dirkjink/cmake-canonical -> <owner>/<repo>, the Pages
  site dirkjink.github.io/cmake-canonical -> <owner>.github.io/<repo>, and
  the copyright line -> "Copyright (c) <year> <holder>";
- the example packages, by the template's one naming pattern: library
  libhello -> lib<name>, namespace, exported target and program hello ->
  <name>, macros LIBHELLO_* / HELLO_* -> LIB<NAME>_* / <NAME>_*. The greeting
  "Hello, <World>!" starts with a capital letter and stays;
- the description in vcpkg.json and mkdocs.yml, if given.

Then it removes what only the template needs: every block between a line
containing "template:begin" and one containing "template:end" (the template
check in build.yml, the template page in the site's navigation and start
page, the README section), docs/TEMPLATE.md, docs/MIGRATION.md and this
script.

Binary files (fuzz corpus inputs with zero bytes) are left as they are.
Nothing is committed: review with `git status` and `git diff`, build with
`cmake --workflow --preset ci`, then commit.

Usage: python3 .github/scripts/adopt-template.py --owner <owner> --repo <repo>
           --name <name> [--holder <copyright holder>] [--year <year>]
           [--description <text>]
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

OLD_OWNER = "dirkjink"
OLD_REPO = "cmake-canonical"
OLD_COPYRIGHT = "Copyright (c) 2026 dirkjink"
OLD_DESCRIPTION = (
    "CMake workspace layout based on P1204R0 (Canonical Project Structure), "
    "a template for C++ projects"
)
SELF = Path(".github/scripts/adopt-template.py")
TEMPLATE_ONLY = [Path("docs/TEMPLATE.md"), Path("docs/MIGRATION.md"), SELF]
BEGIN, END = "template:begin", "template:end"
# A package name is a C++ namespace, a CMake target and a file name at once.
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
# vcpkg's rule for the manifest's "name", which is the repository's name.
REPO_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--owner", required=True, help="GitHub user or organization")
    parser.add_argument("--repo", required=True, help="repository name: lowercase, digits, '-'")
    parser.add_argument("--name", required=True, help="package name: library lib<name>, program <name>")
    parser.add_argument("--holder", help="copyright holder (default: the owner)")
    parser.add_argument("--year", type=int, default=datetime.date.today().year)
    parser.add_argument("--description", help="one sentence for vcpkg.json and the docs site")
    args = parser.parse_args()
    if not OWNER_RE.match(args.owner):
        parser.error(f"--owner {args.owner!r} is not a GitHub user or organization name")
    if not REPO_RE.match(args.repo):
        parser.error(f"--repo {args.repo!r}: lowercase letters, digits and single '-' only (vcpkg's rule)")
    if not NAME_RE.match(args.name) or args.name.startswith("lib") or "hello" in args.name:
        parser.error(f"--name {args.name!r}: lowercase letters, digits and '_', not starting with 'lib'")
    return args


def replacements(args: argparse.Namespace) -> list[tuple[str, str]]:
    """Ordered (old, new) pairs: the longer, more specific ones first."""
    holder = args.holder or args.owner
    name = args.name
    pairs = [
        (OLD_COPYRIGHT, f"Copyright (c) {args.year} {holder}"),
        (f"{OLD_OWNER}.github.io/{OLD_REPO}", f"{args.owner.lower()}.github.io/{args.repo}"),
        (f"{OLD_OWNER}/{OLD_REPO}", f"{args.owner}/{args.repo}"),
        (OLD_REPO, args.repo),
        (OLD_OWNER, args.owner),
        ("LIBHELLO", f"LIB{name.upper()}"),
        ("libhello", f"lib{name}"),
        ("HELLO", name.upper()),
        ("hello", name),
    ]
    if args.description:
        pairs.insert(0, (OLD_DESCRIPTION, args.description))
    return pairs


def repository_files() -> list[Path]:
    """Every file of the checkout: tracked, and new ones not ignored."""
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True, text=True,
    ).stdout
    return sorted({Path(p) for p in out.split("\0") if p and Path(p).is_file()})


def drop_template_blocks(text: str, where: Path) -> str:
    out, inside = [], False
    for line in text.splitlines(keepends=True):
        if BEGIN in line:
            if inside:
                sys.exit(f"error: {where}: nested {BEGIN}")
            inside = True
        elif END in line:
            if not inside:
                sys.exit(f"error: {where}: {END} without {BEGIN}")
            inside = False
        elif not inside:
            out.append(line)
    if inside:
        sys.exit(f"error: {where}: {BEGIN} without {END}")
    return "".join(out)


def main() -> None:
    args = parse_args()
    if not Path("CMakePresets.json").is_file() or not SELF.is_file():
        sys.exit("error: run this in the root of a repository created from the template")
    pairs = replacements(args)

    changed = 0
    files = [f for f in repository_files() if f not in TEMPLATE_ONLY]
    for path in files:
        data = path.read_bytes()
        if b"\0" in data:
            continue
        text = data.decode("utf-8")
        new = drop_template_blocks(text, path)
        for old, replacement in pairs:
            new = new.replace(old, replacement)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed += 1

    # Paths after contents: the files first, then the directories, the
    # deepest first, so every path is renamed while its parents still have
    # their old names.
    def new_name(path: Path) -> str:
        return path.name.replace("libhello", f"lib{args.name}").replace("hello", args.name)

    directories = {parent for f in files for parent in f.parents if parent != Path(".")}
    renamed = 0
    for path in files + sorted(directories, key=lambda p: len(p.parts), reverse=True):
        if new_name(path) != path.name:
            path.rename(path.with_name(new_name(path)))
            renamed += 1

    for path in TEMPLATE_ONLY:
        path.unlink()

    # The manifest must stay valid JSON after the replacements.
    json.loads(Path("vcpkg.json").read_text(encoding="utf-8"))
    print(f"rewrote {changed} files, renamed {renamed} paths, removed {len(TEMPLATE_ONLY)} template files")
    print("next: git status; cmake --workflow --preset ci; commit;"
          " then .github/scripts/configure-repository.sh (docs/TEMPLATE.md was the guide:"
          f" https://{OLD_OWNER}.github.io/{OLD_REPO}/TEMPLATE/)")


if __name__ == "__main__":
    main()
