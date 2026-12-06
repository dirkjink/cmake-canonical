# Copyright (c) 2026 dirkjink
# Distributed under the terms of the MIT License.
# SPDX-License-Identifier: MIT
"""MkDocs hook: links from the pages in docs/ to files outside of it.

The documents in docs/ link as they read on GitHub, relative to their place
in the repository: ../CONVENTION.md. MkDocs' --strict build fails on links
that leave docs_dir. This hook rewrites them to their GitHub URLs while the
site is built; the files themselves stay as they are. Links within docs/,
absolute URLs and anchors stay untouched.
"""

import posixpath
import re

REPO_URL = "https://github.com/dirkjink/cmake-canonical"
LINK_RE = re.compile(r"(!?\[[^\]]*\]\()([^)\s]+)(\))")


def on_page_markdown(markdown, page, config, files):
    # the page's directory within the repository ("docs" or "docs/...")
    page_dir = posixpath.join("docs", posixpath.dirname(page.file.src_uri))

    def rewrite(match):
        target = match.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            return match.group(0)
        path, _, anchor = target.partition("#")
        in_repo = posixpath.normpath(posixpath.join(page_dir, path))
        if in_repo == "docs" or in_repo.startswith("docs/"):
            return match.group(0)
        suffix = f"#{anchor}" if anchor else ""
        return f"{match.group(1)}{REPO_URL}/blob/main/{in_repo}{suffix}{match.group(3)}"

    return LINK_RE.sub(rewrite, markdown)
