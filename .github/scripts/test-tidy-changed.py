#!/usr/bin/env python3
"""Regression tests for the incremental clang-tidy file selection."""

import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "tidy_changed", Path(__file__).with_name("tidy-changed.py"))
tidy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tidy)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        previous = Path.cwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(self.root)
        subprocess.run(["git", "init", "-q"], check=True)

    def commit(self):
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "commit", "-qm", "fixture"], check=True)
        return tidy.git("rev-parse", "HEAD").strip()

    def test_deleted_configuration_requires_full_analysis(self):
        Path(".clang-tidy").write_text('Checks: "-*"\n')
        base = self.commit()
        Path(".clang-tidy").unlink()
        changed = tidy.changed_files(base, self.commit())
        self.assertEqual(tidy.global_change(changed), ".clang-tidy")

    def test_deleted_optional_header_selects_surviving_source(self):
        Path("optional.hpp").write_text("// optional declarations\n")
        Path("main.cpp").write_text('#if __has_include("optional.hpp")\n'
                                    '#include "optional.hpp"\n#endif\n')
        base = self.commit()
        Path("optional.hpp").unlink()
        changed = tidy.changed_files(base, self.commit())
        sources, _ = tidy.affected_sources(set(changed), tidy.includes_by_file(self.root))
        self.assertEqual(sources, {"main.cpp"})

    def test_rename_keeps_old_header_dependents(self):
        Path("old.hpp").write_text("// declarations\n")
        Path("main.cpp").write_text('#include "old.hpp"\n')
        base = self.commit()
        Path("old.hpp").rename("new.hpp")
        changed = tidy.changed_files(base, self.commit())
        self.assertEqual(set(changed), {"old.hpp", "new.hpp"})
        sources, _ = tidy.affected_sources(set(changed), tidy.includes_by_file(self.root))
        self.assertEqual(sources, {"main.cpp"})


if __name__ == "__main__":
    unittest.main()
