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
| Understand the layout and why it looks this way | [The structure explained](structure.md) |
| Add a source, a subdirectory or a package | [Adding code](adding-a-package.md) |
| Add a nested workspace, or move one out | [Nested workspaces](nested-workspaces.md) |
| Write tests | [Testing](testing.md) |
| Write code | [The code conventions explained](code.md) |
| Pass clang-tidy, the sanitizers and the other checks | [Quality checks explained](quality.md) |
| Choose a source for a dependency | [External dependencies](dependencies.md) |
| Add or update a dependency through vcpkg | [vcpkg](vcpkg.md) |
| Add, update or remove a git submodule | [Git submodules](submodules.md) |
| Patch a library, or add one the registry lacks | [Overlay ports](overlay-ports.md) |
| Set up a machine, change a tool version | [vcpkg](vcpkg.md#setup), section "Setup on a new machine"; [Toolset](../TOOLSET.md) |
| Make a release | [Releases](../RELEASE.md) |
| Work with an IDE | [IDEs](ides.md) |
| Know what is not solved or not tested | [Known limits](known-limits.md) |

<!-- template:begin -->
Only in the template:

| Task | Read |
| --- | --- |
| Start a project from the template | [Using this template](../TEMPLATE.md) |
| Move an existing project onto it | [Migrating an existing project](../MIGRATION.md) |

<!-- template:end -->
