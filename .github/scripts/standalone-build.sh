#!/usr/bin/env bash
# Copyright (c) 2026 dirkjink
# Distributed under the terms of the MIT License.
# SPDX-License-Identifier: MIT

# Builds every package on its own, as a consumer would, and then runs its
# functional tests against the installation (docs/spec/layout.md, LAY-2;
# docs/spec/testing.md, TEST-3).
# The packages come from the layout discovery (discover-layout.cmake), in
# build order, so there is no list to keep in sync.
#
# Per package: configure with the vcpkg toolchain and VCPKG_MANIFEST_DIR
# set to its enclosing workspace (the root or workspaces/<name>,
# rule DEP-1), build, test, install; then configure, build and
# test its tests/ against the installation: a library through
# CMAKE_PREFIX_PATH, a program through CMAKE_PROGRAM_PATH.
#
# Each workspace installs into a prefix of its own below
# <prefix root>/<static|shared>, so the two kinds never mix. A
# package of a nested workspace sees only its workspace's prefix, a root
# package also those of the nested workspaces. So a nested package that
# finds a package outside its workspace fails here, as it would after its
# workspace has moved into a repository of its own (rule LAY-13).
#
# The libraries are static by default; "shared" builds them as shared
# libraries (BUILD_SHARED_LIBS), so that the functional tests run against a
# shared installation too: exports, RPATH and the installed package
# configuration (rule TEST-3). Every ctest run fails when it finds no test,
# so a test that drops out of the build cannot pass unnoticed.
#
# Needs VCPKG_ROOT, CMake, Ninja, git and jq. Build trees go to
# build/standalone/<static|shared>/<package path>.
#
# Usage: .github/scripts/standalone-build.sh <prefix root> [static|shared]

set -euo pipefail

if [ $# -lt 1 ] || [ $# -gt 2 ]; then
  echo "usage: $0 <prefix root> [static|shared]" >&2
  exit 2
fi
prefix_root=$1
libraries=${2:-static}
case "$libraries" in
  static) shared=OFF ;;
  shared) shared=ON ;;
  *) echo "usage: $0 <prefix root> [static|shared]" >&2; exit 2 ;;
esac
trees=build/standalone/$libraries
root=$PWD
toolchain=${VCPKG_ROOT:?VCPKG_ROOT is not set (docs/guide/vcpkg.md)}/scripts/buildsystems/vcpkg.cmake
layout=$(cmake -P "$root/.github/scripts/discover-layout.cmake")

group() { if [ -n "${GITHUB_ACTIONS:-}" ]; then echo "::group::$*"; else echo "== $*"; fi; }
endgroup() { if [ -n "${GITHUB_ACTIONS:-}" ]; then echo "::endgroup::"; fi; }

# The prefix of a workspace: root, or the nested workspace's name.
prefix_of() {
  if [ "$1" = . ]; then echo "$prefix_root/$libraries/root"; else echo "$prefix_root/$libraries/${1#workspaces/}"; fi
}

nested_prefixes=""
while IFS= read -r ws; do
  nested_prefixes="$nested_prefixes;$(prefix_of "$ws")"
done < <(jq -r '.nested[].path' <<<"$layout")

while IFS=$'\t' read -r path ws kind tests; do
  prefix=$(prefix_of "$ws")
  search=$prefix
  if [ "$ws" = . ]; then search="$prefix$nested_prefixes"; fi
  manifest=$root
  if [ "$ws" != . ]; then manifest=$root/$ws; fi
  vcpkg_args=(--toolchain "$toolchain" "-DVCPKG_MANIFEST_DIR=$manifest")

  group "$path: build, test and install ($kind, $libraries, manifest of workspace $ws)"
  cmake -S "$path" -B "$trees/$path" -G Ninja "${vcpkg_args[@]}" \
    "-DCMAKE_PREFIX_PATH=$search" "-DBUILD_SHARED_LIBS=$shared"
  cmake --build "$trees/$path"
  ctest --test-dir "$trees/$path" --output-on-failure --no-tests=error
  cmake --install "$trees/$path" --prefix "$prefix"
  endgroup

  if [ "$tests" = true ]; then
    group "$path/tests: against the installation"
    if [ "$kind" = library ]; then
      cmake -S "$path/tests" -B "$trees/$path-tests" -G Ninja "${vcpkg_args[@]}" \
        "-DCMAKE_PREFIX_PATH=$search"
    else
      cmake -S "$path/tests" -B "$trees/$path-tests" -G Ninja \
        "-DCMAKE_PROGRAM_PATH=$prefix/bin"
    fi
    cmake --build "$trees/$path-tests"
    ctest --test-dir "$trees/$path-tests" --output-on-failure --no-tests=error
    endgroup
  fi
done < <(jq -r '.packages[] | [.path, .workspace, .kind, (.tests | tostring)] | @tsv' <<<"$layout")
