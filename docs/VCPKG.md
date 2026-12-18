# SBOM and vulnerability scan

**Transition.** This page is what remains of the vcpkg document: the rules
on vcpkg are now in the [specification](spec/dependencies.md), the rest is
the [vcpkg guide](guide/vcpkg.md). This section moves to the quality and
release areas in the next phases (decision record 0002, "Phases").

`.github/scripts/vcpkg-sbom.py` folds vcpkg's SPDX files into one SPDX 2.3
document: the workspace (version from the top-level `CMakeLists.txt`)
contains its packages (each with the version of its `project()` call) and
depends on every vcpkg port. vcpkg's helper ports (`vcpkg-cmake` ...) and
host-only build tools are left out, and so are test-only features: install
the manifest without them. The SBOM is deterministic: the same commit gives
the same bytes *(tested)*.

`.github/scripts/osv-scan.py` queries the [OSV](https://osv.dev/) database for
the upstream source of every port (its git repository and tag or commit, as
vcpkg records it) and fails on a known advisory *(tested with zlib)*. The
Build workflow runs both on every pull request, on `main` and weekly (job
"Dependency vulnerability scan", outside the required check: a new advisory
must not block unrelated pull requests); the release attaches the SBOM to
every release (`RELEASE.md`).

An exception goes into `osv-scanner.toml` only for an advisory that cannot be
fixed yet and is provably not exploitable here, with its reason and an
expiry date; the gate itself is never removed.

```sh
vcpkg install --triplet x64-linux --x-install-root=build/sbom/vcpkg_installed
python3 .github/scripts/vcpkg-sbom.py build/sbom/vcpkg_installed/x64-linux build/sbom/cmake-canonical.spdx.json
python3 .github/scripts/osv-scan.py build/sbom/cmake-canonical.spdx.json
```
