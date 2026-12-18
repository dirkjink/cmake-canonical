# SBOM

**Transition.** This page is what remains of the vcpkg document: the rules
on vcpkg are in the specification ([dependencies](spec/dependencies.md),
the scan in [quality](spec/quality.md#dependency-scan)), the explanations
in the [vcpkg guide](guide/vcpkg.md). The SBOM moves to the release area
in the next phase (decision record 0002, "Phases").

`.github/scripts/vcpkg-sbom.py` folds vcpkg's SPDX files into one SPDX 2.3
document: the workspace (version from the top-level `CMakeLists.txt`)
contains its packages (each with the version of its `project()` call) and
depends on every vcpkg port. vcpkg's helper ports (`vcpkg-cmake` ...) and
host-only build tools are left out, and so are test-only features: install
the manifest without them. The SBOM is deterministic: the same commit gives
the same bytes *(tested)*. The Build workflow builds it on every pull
request, on `main` and weekly, for the [vulnerability scan](guide/vcpkg.md#scan),
and the release attaches it to every release (`RELEASE.md`).

```sh
vcpkg install --triplet x64-linux --x-install-root=build/sbom/vcpkg_installed
python3 .github/scripts/vcpkg-sbom.py build/sbom/vcpkg_installed/x64-linux build/sbom/cmake-canonical.spdx.json
python3 .github/scripts/osv-scan.py build/sbom/cmake-canonical.spdx.json
```
