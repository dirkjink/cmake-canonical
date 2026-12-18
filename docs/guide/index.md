# Guide

The guide explains the rules of the [specification](../spec/index.md): why
they exist, what was tested, what the alternatives cost, and how to do
things step by step. It cites rules by their ID and does not restate them;
where the guide and the specification seem to differ, the specification
applies. Why a choice was made at the time is in the
[decision records](../decisions/0002-docs-structure.md).

**Transition.** The explanations move here area by area (decision record
0002, section "Phases"). Until then the reading paths below lead to the
documents being split, which still hold rule and explanation together.

## By task

| Task | Read |
| --- | --- |
| Understand the layout and why it looks this way | [CMake structure guide](../cmake-project-structure-p1204r0-guide.md) |
| Add a source, a subdirectory or a package | [CMake structure guide](../cmake-project-structure-p1204r0-guide.md), sections "Subdirectories" and "Checklist for a new package" |
| Add a nested workspace, or move one out | [CMake structure guide](../cmake-project-structure-p1204r0-guide.md), section "Nested workspaces" |
| Write code and tests | [Conventions](../project/CONVENTION.md) |
| Add or update a dependency | [Third-party and external code](../THIRD_PARTY.md), [vcpkg](../VCPKG.md), [vcpkg overlay ports guide](../vcpkg-overlay-ports-guide.md) |
| Set up a machine, change a tool version | [vcpkg](../VCPKG.md), section "Setup on a new machine"; [Toolset](../TOOLSET.md) |
| Make a release | [Releases](../RELEASE.md) |
| Work with an IDE | [CMake structure guide](../cmake-project-structure-p1204r0-guide.md), section "IDE support" |

<!-- template:begin -->
Only in the template:

| Task | Read |
| --- | --- |
| Start a project from the template | [Using this template](../TEMPLATE.md) |
| Move an existing project onto it | [Migrating an existing project](../MIGRATION.md) |

<!-- template:end -->
