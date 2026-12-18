# Dependencies

Rules for the dependencies of packages. Keywords and the rule format:
[specification](index.md).

**Transition.** This file holds the rules on manifests that the layout
checker enforces; the other rules on dependencies (`find_package`,
FetchContent, submodules, vcpkg, overlay ports) are still in
[Third-party and external code](../THIRD_PARTY.md), [vcpkg](../VCPKG.md),
the [vcpkg overlay ports guide](../vcpkg-overlay-ports-guide.md) and
[External dependencies](../cmake-project-structure-p1204r0-guide.md), and
move here in the next phase (decision record 0002, "Phases").

## Manifests

### DEP-1: One manifest per workspace, none per package {#dep-1}

Every workspace that uses vcpkg MUST declare the ports of its packages in
its own `vcpkg.json`, test-only ports in a feature. A package MUST NOT
have a `vcpkg.json` or `vcpkg-configuration.json`; built on its own, it
MUST use the manifest of its enclosing workspace (`VCPKG_MANIFEST_DIR`).

- *Enforced by:* [layout checker](enforcement.md#layout);
  [standalone build](enforcement.md#standalone);
  [nested workspace standalone](enforcement.md#workspace-standalone)
- *Rationale:* [Manifests](../guide/nested-workspaces.md#manifests)

### DEP-2: The root manifest covers every nested one {#dep-2}

The root `vcpkg.json` MUST request every port, every feature (the
dependencies of features included) and every override that the manifest
of a nested workspace requests. A nested workspace MUST NOT have a
manifest when the root has none.

- *Enforced by:* [layout checker](enforcement.md#layout)
- *Rationale:* [Manifests](../guide/nested-workspaces.md#manifests)

### DEP-3: One registry pin {#dep-3}

The `default-registry` and `registries` of every workspace's
`vcpkg-configuration.json` MUST be identical to the root's.

- *Enforced by:* [layout checker](enforcement.md#layout)
- *Rationale:* [Manifests](../guide/nested-workspaces.md#manifests)

### DEP-4: A nested manifest names its workspace {#dep-4}

The `name` in the `vcpkg.json` of a nested workspace `workspaces/<name>/`
MUST be `<name>` with `_` replaced by `-`.

- *Enforced by:* [layout checker](enforcement.md#layout)
- *Rationale:* [Manifests](../guide/nested-workspaces.md#manifests)

## Former IDs

| Former ID | Where | Now |
| --- | --- | --- |
| R4 | CMake structure guide, "Nested workspaces" | DEP-1, DEP-2, DEP-3, DEP-4 |
| V1 (where manifests live) | `docs/VCPKG.md` | DEP-1 to DEP-3; what the root manifest names stays V1 until the next phase |
| C4 (manifest in a package) | layout checker | DEP-1 |
| C5 | layout checker | DEP-2, DEP-3 |
| C1 (manifest name) | layout checker | DEP-4 |
