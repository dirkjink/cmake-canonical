#!/usr/bin/env python3
# Copyright (c) 2026 dirkjink
# Distributed under the terms of the MIT License.
# SPDX-License-Identifier: MIT
"""Regression tests for the scripts that report on the repository: the
test-evidence check (generate-test-catalog.py), the SBOM
(vcpkg-sbom.py) and the dependency scan (osv-scan.py). Standard library
only, no network: the OSV API is replaced by a stub."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def load(name: str, file: str):
    """The script \\a file as a module, without running its main()."""
    argv = sys.argv
    sys.argv = [file]
    try:
        spec = importlib.util.spec_from_file_location(name, HERE / file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.argv = argv
    return module


catalog = load("generate_test_catalog", "generate-test-catalog.py")
sbom = load("vcpkg_sbom", "vcpkg-sbom.py")
osv = load("osv_scan", "osv-scan.py")


class CatalogTests(unittest.TestCase):
    def test_paths_with_space_and_non_ascii_are_listed(self):
        with tempfile.TemporaryDirectory() as temp:
            previous = Path.cwd()
            self.addCleanup(os.chdir, previous)
            os.chdir(temp)
            subprocess.run(["git", "init", "-q"], check=True)
            names = ["plain.test.cpp", "no rationale.test.cpp", "größe.test.cpp"]
            for name in names:
                Path(name).write_text("int main() { return 0; }\n")
            listed = {path.as_posix() for path in catalog.tracked_files("*.test.cpp")}
            self.assertEqual(listed, set(names))


class SbomTests(unittest.TestCase):
    def test_spdx_id_holds_only_allowed_characters(self):
        self.assertEqual(sbom.spdx_id("libmy_tool"), "SPDXRef-package-libmy-tool")
        self.assertEqual(sbom.spdx_id("libhello"), "SPDXRef-package-libhello")


class OsvTests(unittest.TestCase):
    def test_every_page_is_read(self):
        calls = []

        def stub(queries):
            calls.append([dict(query) for query in queries])
            results = []
            for query in queries:
                if query.get("commit") == "a" and "page_token" not in query:
                    results.append({"vulns": [{"id": "X-1"}], "next_page_token": "t1"})
                elif query.get("commit") == "a":
                    results.append({"vulns": [{"id": "X-2"}]})
                else:
                    results.append({})
            return results

        original = osv.query_batch
        osv.query_batch = stub
        self.addCleanup(setattr, osv, "query_batch", original)
        found = osv.advisories([{"commit": "a"}, {"commit": "b"}])
        self.assertEqual(found, [{"X-1", "X-2"}, set()])
        self.assertEqual(calls[1], [{"commit": "a", "page_token": "t1"}])


if __name__ == "__main__":
    unittest.main()
