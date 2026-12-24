# Licensing

Rules for copyright, licenses and authors: what every file states, where
the license texts are, what an installation carries, and under which
license contributions come. The statements follow the
[REUSE specification 3.3](https://reuse.software/spec-3.3/). Keywords and
the rule format: [specification](index.md). The reasons are in the
[licensing guide](../guide/licensing.md).

"The project's license" is the license of the file `LICENSE` in the
repository root, "the project's copyright holder" the holder that the
project names in its files.

## Files

### LIC-1: Every file states its copyright and license {#lic-1}

Every file of the repository MUST state its copyright holder and its
license in the form REUSE defines. A file whose format has comments MUST
state them in a header of its own ([LIC-2](#lic-2)), apart from
documentation in Markdown. For every other file, such as JSON, Markdown,
fuzz corpora and test data, `REUSE.toml` in the repository root MUST state
them.

- *Enforced by:* [license check](enforcement.md#license-check);
  [review](enforcement.md#review) (a header where the format allows one)
- *Rationale:* [Headers and REUSE.toml](../guide/licensing.md#headers)

### LIC-2: The header names each holder on a line of its own {#lic-2}

The header MUST be the first comment of the file, after a `#!` line if
there is one, and MUST consist of, in this order:

1. one line `SPDX-FileCopyrightText: [<years>] <holder>` per copyright
   holder;
2. optionally, one line `SPDX-FileContributor: <name>` per contributor who
   holds no copyright in the file;
3. an empty comment line;
4. one line `SPDX-License-Identifier: <expression>`. Several licenses MUST
   be one SPDX expression with `AND` or `OR`, not several lines.

The years and an e-mail address after the name are OPTIONAL. The header
MUST NOT repeat the text of the license.

- *Enforced by:* [license check](enforcement.md#license-check) (the
  lines are there and the expression is valid);
  [review](enforcement.md#review)
- *Rationale:* [The header](../guide/licensing.md#header)

## License texts

### LIC-3: The license texts are in the repository {#lic-3}

The text of the project's license MUST be in `LICENSE` in the repository
root, and each package root MUST hold an identical copy. `LICENSES/` in the
repository root MUST hold the text of every license that a file of the
repository names, as `<SPDX identifier>.txt`, and no other. The `license`
field of every `vcpkg.json` of a workspace MUST name the project's
license.

- *Enforced by:* [license check](enforcement.md#license-check)
  (`LICENSES/`); [standalone build](enforcement.md#standalone) (the copies
  in the packages); [review](enforcement.md#review)
- *Rationale:* [The texts](../guide/licensing.md#texts)

### LIC-4: Every package installs its license {#lic-4}

Every package MUST install its `LICENSE` to
`${CMAKE_INSTALL_DATADIR}/licenses/<pkg>`.

- *Enforced by:* [standalone build](enforcement.md#standalone)
- *Rationale:* [Installation](../guide/licensing.md#installation)

## Other people's work

### LIC-5: Foreign statements are converted without loss {#lic-5}

When code from elsewhere is taken over into a file of the repository, its
original copyright, author and license statements MUST be converted into
the header of [LIC-2](#lic-2), provided that no information is lost.
Holders, years, addresses, contributors and the license MUST be the same
afterwards. A statement that the SPDX lines cannot express in full MUST
stay in its original wording, below the header. A statement of another
holder MUST NOT be removed otherwise without that holder's permission.
Whole libraries come in as [dependencies](dependencies.md), whose files
stay unchanged.

- *Enforced by:* [review](enforcement.md#review)
- *Rationale:* [Foreign code](../guide/licensing.md#foreign-code)

### LIC-6: Contributions come under the project's license {#lic-6}

A contribution MUST be licensed under the project's license;
`CONTRIBUTING.md` MUST say so. Contributors keep their copyright and MAY
add a line of their own to the files they change ([LIC-2](#lic-2)). The
repository MUST NOT keep a separate list of authors.

- *Enforced by:* [review](enforcement.md#review)
- *Rationale:* [Holders, contributors and
  authors](../guide/licensing.md#authors)

## Former IDs

This area has no former IDs: its rules were written for this
specification.
