# Releases

A release is the whole workspace at a tag `vX.Y.Z`. The workflow
`.github/workflows/release.yml` attaches three assets to the GitHub release:
the source archive, the SBOM and a signed SLSA provenance. For a C++
workspace the source archive is the published artifact: a vcpkg port or a
package build downloads it.

## Making a release

1. **Version commit** (by pull request): set the workspace version in the
   top-level `CMakeLists.txt`, `project(hello-workspace VERSION X.Y.Z ...)`,
   and in `vcpkg.json` (`version-semver`). The release workflow stops if
   either does not match the tag; a pre-release
   tag `vX.Y.Z-rc.N` releases the version `X.Y.Z`. The packages keep their
   own versions in their `project()` calls; raise them when their API
   changes (`SameMajorVersion` compatibility of the installed package
   configuration).
2. **Release** on GitHub with the tag `vX.Y.Z` on the merged commit in `main`.
   The workflow builds from the tag:
   - `cmake-canonical-X.Y.Z.tar.gz`, the source archive: `git archive` of
     the workspace plus the contents of every submodule
     (`.github/scripts/source-archive.sh`; GitHub's own *Source code*
     archives leave submodules empty, [submodules guide](guide/submodules.md#source-archive)),
   - `cmake-canonical-X.Y.Z.spdx.json`, the SBOM ([SBOM and vulnerability scan](VCPKG.md)),
   - `cmake-canonical-X.Y.Z.intoto.jsonl`, the SLSA provenance of both,
     signed via Sigstore by the SLSA generator.

   The names carry the full version of the tag without `v`, for a
   pre-release e.g. `cmake-canonical-0.1.0-rc.1.tar.gz`; so does the prefix
   inside the archive. A failed or missing upload is repeated with the
   workflow's manual run (input: the existing tag); it replaces the assets
   with identical bytes.

## Reproducibility

All timestamps come from the tagged commit (`SOURCE_DATE_EPOCH`), and the
workflow builds the archive twice and compares the bytes. Every copy of the
source archive can be rebuilt and checked against the release asset:

```sh
git switch --detach vX.Y.Z && git submodule update --init --recursive
.github/scripts/source-archive.sh cmake-canonical-X.Y.Z check.tar.gz && sha256sum check.tar.gz
gh release download vX.Y.Z --pattern '*.tar.gz' --output - | sha256sum
```

Without submodules, the first two lines give the same bytes as
`git archive --format=tar --prefix=cmake-canonical-X.Y.Z/ vX.Y.Z | gzip -9n`.

## Verifying the provenance

With [slsa-verifier](https://github.com/slsa-framework/slsa-verifier):

```sh
slsa-verifier verify-artifact cmake-canonical-X.Y.Z.tar.gz \
  --provenance-path cmake-canonical-X.Y.Z.intoto.jsonl \
  --source-uri github.com/dirkjink/cmake-canonical --source-tag vX.Y.Z
```

The SLSA generator is referenced by its tag, not by a commit SHA like every
other action: its trusted builder supports only tag references. Scorecard's
Pinned-Dependencies check flags this one reference on purpose.
