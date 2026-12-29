#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT
"""Regression tests for template adoption; run with Python's standard library."""

import importlib.util
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(".github/scripts/adopt-template.py")


class AdoptionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        files = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, text=True,
        )
        for name in set(files.split("\0")) - {""}:
            source = ROOT / name
            if source.is_file():
                target = self.root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()
                and ".git" not in p.relative_to(self.root).parts}

    def adopt(self, *args, env=None):
        # Later options win: a test may override --owner, --repo or --name.
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--owner", "Example-Org", "--repo", "sample-project",
             "--name", "widget", *args], cwd=self.root, capture_output=True, text=True, env=env,
        )

    @staticmethod
    def anchors(text):
        """The anchors of a page's headings: the explicit one, {#anchor}, or
        the one the site generator derives from the title."""
        found = set()
        for title in re.findall(r"^#+ (.+)$", text, flags=re.MULTILINE):
            explicit = re.search(r"\{#([^}]+)\}$", title)
            words = re.sub(r"[^\w\s-]", "", title).strip().lower()
            found.add(explicit[1] if explicit else re.sub(r"[-\s]+", "-", words))
        return found

    def sources(self):
        return [str(p) for p in self.root.rglob("*")
                if p.suffix in (".hpp", ".cpp", ".cppm", ".h", ".c")
                and ".git" not in p.relative_to(self.root).parts]

    def test_description_round_trip_and_build(self):
        description = 'A "quoted" description: C:\\new # hello\nSecond line'
        result = self.adopt("--description", description)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((self.root / "vcpkg.json").read_text())
        self.assertEqual(manifest["description"], description)
        line = next(line for line in (self.root / "mkdocs.yml").read_text().splitlines()
                    if line.startswith("site_description:"))
        self.assertEqual(json.loads(line.split(":", 1)[1]), description)
        self.assertFalse((self.root / SCRIPT).exists())
        self.assertFalse((self.root / "workspaces").exists())
        # The layout checker stays, its own tests do not.
        self.assertTrue((self.root / ".github/scripts/check-layout.cmake").is_file())
        self.assertFalse((self.root / ".github/scripts/check-layout-fixtures.cmake").exists())
        self.assertFalse((self.root / ".github/layout-fixtures").exists())
        for command in (["cmake", "-S", ".", "-B", "build/check", "-G", "Ninja"],
                        ["cmake", "--build", "build/check", "-j", "2"],
                        ["ctest", "--test-dir", "build/check", "--output-on-failure",
                         "--no-tests=error"]):
            result = subprocess.run(command, cwd=self.root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_documents_stay_in_the_template(self):
        # The project links to the published pages of the template: every
        # link must lead to a page and an anchor that exist there.
        result = self.adopt("--owner", "hello-org")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("spec", "guide", "decisions"):
            self.assertFalse((self.root / "docs" / name).exists())
        convention = (self.root / "CONVENTION.md").read_text()
        site = "https://dirkjink.github.io/cmake-canonical/"
        self.assertIn(f"]({site}spec/code/#code-9)", convention)
        navigation = (self.root / "mkdocs.yml").read_text()
        self.assertIn(f"  - Specification: {site}spec/\n", navigation)
        self.assertIn(f"  - Guide: {site}guide/\n", navigation)
        local = re.compile(r"\]\((?:\.\./|docs/)?(?:spec|guide|decisions)/[^)\s]*\.md")
        link = re.compile(re.escape(site) + r"((?:spec|guide|decisions)/[^)\s#]*)(?:#([^)\s]*))?")
        links = 0
        for path, data in self.snapshot().items():
            if path.name == "check-docs.py":  # links as test data
                continue
            text = data.decode("utf-8", "replace")
            self.assertEqual(local.findall(text), [], path)
            for page, anchor in link.findall(text):
                links += 1
                source = ROOT / "docs" / (page.rstrip("/") + ".md")
                if not source.is_file():
                    source = ROOT / "docs" / page / "index.md"
                self.assertTrue(source.is_file(), f"{path}: {page}")
                if anchor:
                    self.assertIn(anchor, self.anchors(source.read_text()), f"{path}: {page}")
        self.assertGreater(links, 50)
        nav = subprocess.run([sys.executable, ".github/scripts/check-docs.py", "--nav-pages"],
                             cwd=self.root, capture_output=True, text=True)
        self.assertEqual(nav.stdout.split(), [
            "index.html", "project/CONVENTION/index.html", "project/SECURITY/index.html",
            "tests/test-evidence/index.html"])

    def test_names_with_hello_are_kept(self):
        result = self.adopt("--owner", "hello-org", "--repo", "hello-world",
                            "--holder", "Hello and hello labs")
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((self.root / "vcpkg.json").read_text())
        self.assertEqual(manifest["name"], "hello-world")
        self.assertIn("site_url: https://hello-org.github.io/hello-world/",
                      (self.root / "mkdocs.yml").read_text())
        for name in ("LICENSE", "libwidget/LICENSE"):
            self.assertRegex((self.root / name).read_text(),
                             r"Copyright \(c\) \d{4} Hello and hello labs\n")
        self.assertRegex((self.root / "libwidget/libwidget/libwidget.hpp").read_text(),
                         r"\A// SPDX-FileCopyrightText: \d{4} Hello and hello labs\n")
        self.assertRegex((self.root / "REUSE.toml").read_text(),
                         r'SPDX-FileCopyrightText = "\d{4} Hello and hello labs"')
        self.assertTrue((self.root / "libwidget/CMakeLists.txt").is_file())

    def test_another_license_is_named_everywhere(self):
        text = "The text of another license.\n"
        with tempfile.NamedTemporaryFile("w", suffix=".txt") as file:
            file.write(text)
            file.flush()
            result = self.adopt("--license", "Apache-2.0", "--license-file", file.name,
                                "--keep-nested-example")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("LICENSE", "libwidget/LICENSE", "workspaces/greet/greet/LICENSE",
                     "LICENSES/Apache-2.0.txt"):
            self.assertEqual((self.root / name).read_text(), text)
        for name in ("vcpkg.json", "workspaces/greet/vcpkg.json"):
            self.assertEqual(json.loads((self.root / name).read_text())["license"], "Apache-2.0")
        readme = (self.root / "README.md").read_text()
        self.assertIn("badge/License-Apache--2.0-blue", readme)
        self.assertIn("[Apache-2.0](LICENSE)", readme)
        self.assertFalse((self.root / "LICENSES/MIT.txt").exists())
        # Built from parts, so that "reuse lint" does not read it as a license.
        old = re.compile("SPDX-License-" + r"Identifier\W+MIT\b")
        left = [str(p) for p, data in self.snapshot().items()
                if old.search(data.decode("utf-8", "replace"))]
        self.assertEqual(left, [])

    def test_a_license_without_its_text_leaves_tree_unchanged(self):
        before = self.snapshot()
        for args in (("--license", "Apache-2.0"), ("--license-file", "LICENSE"),
                     ("--license", "MIT OR Apache-2.0", "--license-file", "LICENSE"),
                     ("--license", "Apache-2.0", "--license-file", "no-such-file")):
            with self.subTest(args=args):
                result = self.adopt(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.snapshot(), before)

    def test_reserved_names_leave_tree_unchanged(self):
        before = self.snapshot()
        for name in ("class", "namespace", "co_await", "std", "main", "all", "test", "install", "a__b"):
            with self.subTest(name=name):
                result = self.adopt("--name", name)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.snapshot(), before)

    def test_nested_target_collision_leaves_tree_unchanged(self):
        before = self.snapshot()
        for name in ("greet", "phrasec", "trim"):
            with self.subTest(name=name):
                result = self.adopt("--name", name, "--keep-nested-example")
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.snapshot(), before)

    def test_existing_destination_leaves_tree_unchanged(self):
        (self.root / "libwidget").mkdir()
        (self.root / "libwidget/keep.txt").write_text("keep me")
        before = self.snapshot()
        result = self.adopt()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_invalid_json_leaves_tree_unchanged(self):
        (self.root / "invalid.json").write_text("{")
        before = self.snapshot()
        result = self.adopt()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_keep_nested_example(self):
        result = self.adopt("--keep-nested-example")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "workspaces/greet/libgreet/CMakeLists.txt").is_file())
        presets = json.loads((self.root / "CMakePresets.json").read_text())
        docs = next(p for p in presets["configurePresets"] if p["name"] == "docs")
        self.assertEqual(docs["cacheVariables"]["LIBGREET_BUILD_API_DOCS"], "ON")

    def test_removed_example_name_is_available(self):
        result = self.adopt("--name", "greet")
        self.assertEqual(result.returncode, 0, result.stderr)
        presets = json.loads((self.root / "CMakePresets.json").read_text())
        docs = next(p for p in presets["configurePresets"] if p["name"] == "docs")
        fuzz = next(p for p in presets["configurePresets"] if p["name"] == "fuzz")
        self.assertEqual(docs["cacheVariables"]["LIBGREET_BUILD_API_DOCS"], "ON")
        self.assertEqual(fuzz["cacheVariables"], {"LIBGREET_FUZZING": "ON"})
        build = next(p for p in presets["buildPresets"] if p["name"] == "docs")
        self.assertEqual(build["targets"], ["all", "libgreet_api_docs"])

    def test_sources_are_formatted_after_a_longer_name(self):
        # A longer name moves the continuation lines of wrapped declarations
        # (libhello/core/text.hpp): the script formats the sources at the end.
        spec = importlib.util.spec_from_file_location("adopt", ROOT / SCRIPT)
        adopt = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(adopt)
        clang_format = adopt.find_clang_format()
        if clang_format is None:
            self.skipTest("no clang-format 19 or newer on the PATH")
        result = self.adopt("--name", "longer_widget")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("formatted", result.stdout)
        check = subprocess.run([clang_format, "--dry-run", "--Werror", *self.sources()],
                               cwd=self.root, capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stderr)

    def test_scripts_pass_after_a_name_with_an_underscore(self):
        # test-reports.py goes with the project and is rewritten too. "_" is
        # allowed in a package name but not in an SPDX identifier.
        result = self.adopt("--name", "longer_widget")
        self.assertEqual(result.returncode, 0, result.stderr)
        check = subprocess.run([sys.executable, ".github/scripts/test-reports.py"],
                               cwd=self.root, capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_an_old_clang_format_only_warns(self):
        # clang-format 18 does not know MainIncludeChar: the script does not
        # use it, says what to do, and still adopts the template.
        bin_dir = Path(self.temp.name + "-bin")
        bin_dir.mkdir()
        self.addCleanup(shutil.rmtree, bin_dir)
        (bin_dir / "git").symlink_to(shutil.which("git"))
        old = bin_dir / "clang-format"
        old.write_text("#!/bin/sh\necho 'Ubuntu clang-format version 18.1.3'\n")
        old.chmod(0o755)
        result = self.adopt("--name", "longer_widget", env=dict(os.environ, PATH=str(bin_dir)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no clang-format 19 or newer", result.stderr)
        self.assertNotIn("formatted", result.stdout)


if __name__ == "__main__":
    unittest.main()
