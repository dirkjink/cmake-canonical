#!/usr/bin/env bash
# Copyright (c) 2026 dirkjink
# Distributed under the terms of the MIT License.
# SPDX-License-Identifier: MIT

# Builds every package on its own, as a consumer would, and then runs its
# functional tests against the installation (CMake structure guide,
# "Workspace and dependencies between packages" and "Nested workspaces").
# The packages come from the layout discovery (discover-layout.cmake), in
# build order, so there is no list to keep in sync.
#
# Per package: configure with the vcpkg toolchain and VCPKG_MANIFEST_DIR
# set to its enclosing workspace (the root or workspaces/<name>,
# docs/VCPKG.md, rule V1), build, test, install; then configure, build and
# test its tests/ against the installation: a library through
# CMAKE_PREFIX_PATH, a program through CMAKE_PROGRAM_PATH.
#
# Each workspace installs into a prefix of its own below <prefix root>. A
# package of a nested workspace sees only its workspace's prefix, a root
# package also those of the nested workspaces. So a nested package that
# finds a package outside its workspace fails here, as it would after its
# workspace has moved into a repository of its own (rule R5).
#
# Needs VCPKG_ROOT, CMake, Ninja, git and jq. Build trees go to
# build/standalone/<package path>.
#
# Usage: .github/scripts/standalone-build.sh <prefix root>

set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: $0 <prefix root>" >&2
  exit 2
fi
prefix_root=$1
root=$PWD
toolchain=${VCPKG_ROOT:?VCPKG_ROOT is not set (docs/VCPKG.md)}/scripts/buildsystems/vcpkg.cmake
layout=$(cmake -P "$root/.github/scripts/discover-layout.cmake")

group() { if [ -n "${GITHUB_ACTIONS:-}" ]; then echo "::group::$*"; else echo "== $*"; fi; }
endgroup() { if [ -n "${GITHUB_ACTIONS:-}" ]; then echo "::endgroup::"; fi; }

# The prefix of a workspace: root, or the nested workspace's name.
prefix_of() {
  if [ "$1" = . ]; then echo "$prefix_root/root"; else echo "$prefix_root/${1#workspaces/}"; fi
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

  group "$path: build, test and install ($kind, manifest of workspace $ws)"
  cmake -S "$path" -B "build/standalone/$path" -G Ninja "${vcpkg_args[@]}" \
    "-DCMAKE_PREFIX_PATH=$search"
  cmake --build "build/standalone/$path"
  ctest --test-dir "build/standalone/$path" --output-on-failure
  cmake --install "build/standalone/$path" --prefix "$prefix"
  endgroup

  if [ "$tests" = true ]; then
    group "$path/tests: against the installation"
    if [ "$kind" = library ]; then
      cmake -S "$path/tests" -B "build/standalone/$path-tests" -G Ninja "${vcpkg_args[@]}" \
        "-DCMAKE_PREFIX_PATH=$search"
    else
      cmake -S "$path/tests" -B "build/standalone/$path-tests" -G Ninja \
        "-DCMAKE_PROGRAM_PATH=$prefix/bin"
    fi
    cmake --build "build/standalone/$path-tests"
    ctest --test-dir "build/standalone/$path-tests" --output-on-failure
    endgroup
  fi
done < <(jq -r '.packages[] | [.path, .workspace, .kind, (.tests | tostring)] | @tsv' <<<"$layout")
