# Security Policy

> toros is pre-alpha. The mitigations in this file are the requirements the first alpha is held to, and [`CONTRIBUTING.md`](CONTRIBUTING.md) enforces them in review. The file will be rewritten against the code when the first alpha ships.

## Table of Contents

- [Current Vulnerability Status](#current-vulnerability-status)
- [Reporting a Vulnerability](#reporting-a-vulnerability)
- [Response Process](#response-process)
- [Disclosure Policy](#disclosure-policy)
- [Supported Versions](#supported-versions)
- [Threat Model](#threat-model)
- [Common Vulnerabilities and Mitigations](#common-vulnerabilities-and-mitigations)
  - [Representation-Library-Specific Vulnerabilities](#representation-library-specific-vulnerabilities)
  - [Upstream Data](#upstream-data)
  - [General Python Vulnerabilities](#general-python-vulnerabilities)
- [Security Measures](#security-measures)
- [Third-Party Security Dependencies](#third-party-security-dependencies)
- [Secure Software Delivery](#secure-software-delivery)
  - [PyPI (Python Package Index)](#pypi-python-package-index)
  - [GitHub Releases](#github-releases)
- [Verifying a Release](#verifying-a-release)
- [Security Updates and Announcements](#security-updates-and-announcements)
- [Security Design Principles](#security-design-principles)

## Current Vulnerability Status

toros is a pre-alpha research-grade data representation library. As of November 2026 it has released no code: `0.0.1` on PyPI is a name reservation. There are no known vulnerabilities in any released version.

We monitor for vulnerabilities through:

- Automated dependency scanning with GitHub Dependabot
- Static security analysis with CodeQL
- Community reports through our responsible disclosure process
- Maintainer review of every pull request

## Reporting a Vulnerability

The toros maintainers take security vulnerabilities seriously. We appreciate your efforts to responsibly disclose your findings.

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of:

- **GitHub Security Advisories**: use the "Report a vulnerability" button under the repository's _Security_ tab (preferred; this opens a private advisory)
- **Email**: nsunder724@gmail.com

Please include the following information in your report:

- Type of vulnerability
- Full paths of source file(s) related to the vulnerability
- Location of the affected source code (tag/branch/commit or direct URL)
- Any special configuration required to reproduce the issue
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible), including the payload or filing that triggers it
- Impact of the vulnerability, including how an attacker might exploit it

A wrong number is a bug, not a vulnerability, and belongs in the public issue tracker. A way to make toros return a wrong number on purpose, for a chosen filer or concept, without that being visible in the lineage, is a vulnerability and belongs here.

## Response Process

When you report a vulnerability, you can expect:

1. **Acknowledgment**: We will acknowledge your report within 48 hours.
2. **Verification**: We will work to verify the vulnerability and its impact.
3. **Remediation**: We will develop a fix and test it.
4. **Disclosure**: Once a fix is ready, we will coordinate with you on the disclosure timeline.

## Disclosure Policy

- We will work with you to understand and address the vulnerability.
- We aim to provide a fix within 60 days of verification for all medium or higher severity vulnerabilities.
- We will credit you for the discovery in our release notes and `CHANGELOG` (unless you request otherwise).

## Supported Versions

toros is pre-1.0. Only the latest release receives security updates; there are no long-term support branches before 1.0, and the public API may change between releases.

| Version                                | Supported                 |
| -------------------------------------- | ------------------------- |
| Latest release, including pre-releases | Yes                       |
| Any earlier release                    | No                        |
| `0.0.1`                                | Name reservation; no code |

Once 1.0 ships, this table will be updated to track supported major lines.

## Threat Model

toros is a **data representation library**, not a network service and not an API client. It reads response objects that `edgar-sec` has already fetched, builds a typed fact table from them, and returns views of that table. This shapes the threat model:

- **toros performs no network I/O, opens no sockets, and requires no credentials.** Network access exists only in `edgar-sec`, which toros depends on for its response types (see [Upstream Data](#upstream-data)). A request is made only when your own code calls that client.
- **The primary attack surface is data, not traffic.** What toros reads originates with filers. Entity names, labels, values and dates are untrusted input, and they are rendered in notebooks, placed in data frames and used to size allocations.
- **Integrity matters more than confidentiality.** The data is public. The consequence to defend against is a number that is wrong without saying so: a research result or a decision built on a value whose tag or filing is not the one the lineage claims.
- **Inputs are validated at the fact-table boundary.** A payload becomes typed rows in `toros.facts` or raises; nothing downstream sees an unvalidated string.

## Common Vulnerabilities and Mitigations

The maintainers are familiar with the following vulnerability classes relevant to a data representation library and their mitigations.

### Representation-Library-Specific Vulnerabilities

1. **Markup Injection Through Notebook Output**
   - **Vulnerability**: Entity names, taxonomy labels and descriptions come from the data and are rendered by `_repr_html_()` in Jupyter. An unescaped string containing markup would be interpreted by the notebook front end.
   - **Mitigation**: Every string that originates in a payload is escaped before it enters HTML output. The HTML repr emits no JavaScript and no markup taken from data.

2. **Resource Exhaustion From Cube Materialization**
   - **Vulnerability**: A concept × period × vintage cube is almost entirely empty. Materializing it densely for a large filer, or for a payload inflated to exploit this, can exhaust memory.
   - **Mitigation**: The fact table is the store and the cube is a view materialized over a selection. The size of a requested view is computed before allocation, and a request above a stated bound raises a specific exception instead of allocating.

3. **Untrusted or Malformed Payloads**
   - **Vulnerability**: Non-numeric or non-finite values, unparseable dates, periods that end before they start, or duplicated facts propagating silently into a statement.
   - **Mitigation**: Defensive validation at the fact-table boundary: type and finiteness checks on values, strict date parsing, period ordering checks, and specific exception classes whose messages name the accession and tag involved. No silent coercion and no silent failure.

4. **Integrity of the Concept Map**
   - **Vulnerability**: The concept map decides which as-filed tag supplies each canonical concept. A change to it alters returned numbers without altering any code path, so a mistaken or malicious mapping is harder to see than a code change.
   - **Mitigation**: The map ships inside the wheel and is covered by the release attestation; toros never fetches a map over the network. Every change is reviewed under the evidence rules in `CONTRIBUTING.md`, the map carries its own version, and that version together with the winning tag and accession is recorded in the lineage of every value. A map you supply yourself is your own input and is validated for structure, not for correctness.

5. **Insecure Deserialization**
   - **Vulnerability**: Loading a pickled object from an untrusted source can execute arbitrary code. This is an inherent property of `pickle`, and it applies to any `pandas` or `xarray` object a caller chooses to pickle.
   - **Mitigation**: toros defines no pickle-based format. Where a fact table is persisted it is written as Parquet, a data format. toros requires `pyarrow` 14.0.1 or later, because earlier releases could execute code when reading a crafted Parquet or Arrow IPC file (CVE-2023-47248). If you pickle toros output yourself, treat those files as executable code.

6. **Spreadsheet Formula Injection on Export**
   - **Vulnerability**: A text field beginning with `=`, `+`, `-` or `@` can be interpreted as a formula when a CSV or workbook is opened in a spreadsheet application.
   - **Mitigation**: toros does not rewrite text fields, because doing so would alter the record. Text reaches `to_pandas()` and `to_polars()` exactly as filed. If you export to a spreadsheet, treat entity names, labels and descriptions as untrusted and apply your exporter's own protection.

7. **Path Handling**
   - **Vulnerability**: Reading or writing through a path built from untrusted strings.
   - **Mitigation**: toros reads its packaged data through `importlib.resources`. It otherwise touches the filesystem only at a path you pass explicitly, and it never constructs a path from an entity name, tag or any other value taken from a payload.

8. **Sensitive or Excessive Data in Logs and Errors**
   - **Vulnerability**: Leaking environment details or large payloads through logs or exception messages.
   - **Mitigation**: Messages name public identifiers (concept, tag, period, accession) and describe types and conditions. They do not echo payloads, and toros holds no credentials that could appear in one.

### Upstream Data

toros depends on [`edgar-sec`](https://github.com/nikhilxsunder/edgar-sec), which is the only component in an install of toros with network surface. toros imports its response types and never calls its client.

1. **Credentials.** The SEC's EDGAR API takes no API key, so there is no key for either package to read, store or log.
2. **Transport.** Requests are made by `edgar-sec`, over HTTPS, to SEC hosts.
3. **Returned data.** What the SEC returns was written by filers and is untrusted input. toros validates it at the fact-table boundary as described above.

`edgar-sec` is installed with toros, so its dependency tree is part of what an install brings in. It is covered by its own security policy.

### General Python Vulnerabilities

1. **Dependency-Chain Vulnerabilities**
   - **Vulnerability**: Security issues in dependencies: `edgar-sec` and its tree (`httpx`, `tenacity`, `cachetools`), `pyarrow`, `xarray`, `numpy` and `pandas`, and `polars` where the extra is installed.
   - **Mitigation**: Regular dependency scanning with Dependabot, and lower bounds raised past known vulnerabilities. `toros.periods` and `toros.concepts` import only the standard library.

2. **Regular Expression Denial of Service (ReDoS)**
   - **Vulnerability**: Catastrophic backtracking in regular expressions used to parse fiscal-period and frame labels.
   - **Mitigation**: toros uses regular expressions sparingly; those it does use are anchored, linear and simple by design.

3. **Improper Error Handling**
   - **Vulnerability**: Bare `except` clauses masking failures, or errors that hide which fact was rejected.
   - **Mitigation**: Custom exception types with controlled messaging; bare `except:` is banned and enforced by lint (`ruff E722`).

4. **Build and Release Supply Chain**
   - **Vulnerability**: Compromise of the publishing pipeline or leaked upload credentials.
   - **Mitigation**: Releases are published via PyPI Trusted Publishing (OIDC) with digital attestations; there are no long-lived upload tokens to leak (see [Secure Software Delivery](#secure-software-delivery)).

## Security Measures

toros implements several security and quality measures:

- Comprehensive type hints with `mypy --strict` on the public surface
- Static security analysis using CodeQL, and ruff's `S` (flake8-bandit) ruleset
- Dependency scanning and automated updates through GitHub Dependabot
- Defensive input validation with specific exception classes throughout
- Layered architecture with no network I/O: only `toros.facts` imports `edgar_sec`, and only for its response types
- Lineage on every value: as-filed tag, accession and concept-map version
- A test suite that runs against recorded payloads and never reaches the network
- Releases published via Trusted Publishing with digital attestations and signed git tags

## Third-Party Security Dependencies

toros relies on `edgar-sec` for the response objects it reads, on `pyarrow` for the fact table, and on `xarray`, `numpy` and `pandas` for the views. We track and update these dependencies to incorporate their security fixes.

## Secure Software Delivery

toros is distributed through channels that use TLS end to end, preventing interception and tampering in transit.

### PyPI (Python Package Index)

- All PyPI traffic uses HTTPS (TLS) by default.
- From the first alpha onward, toros is published **exclusively via PyPI Trusted Publishing (OIDC)** from a pinned GitHub Actions workflow. No long-lived API tokens exist that could be leaked or misused. The `0.0.1` name reservation contains no code and is outside this policy.
- Every release carries [PEP 740](https://peps.python.org/pep-0740/) digital attestations establishing build provenance (which commit, which workflow, which repository produced the artifact), signed via Sigstore and displayed on the PyPI project page.
- Install securely using:
  ```sh
  pip install toros
  # or
  uv add toros
  ```

A conda-forge package will follow the first stable release, and this section will cover it then.

### GitHub Releases

- All GitHub traffic uses HTTPS (TLS) by default.
- Release tags are cryptographically signed; GitHub displays a "Verified" badge on signed tags and commits.
- Clone securely using:
  ```sh
  git clone https://github.com/toros-dev/toros.git
  ```

## Verifying a Release

toros releases can be verified two independent ways. Neither depends on downloading a detached `.asc` signature from the repository: PyPI no longer supports GPG/PGP release signatures, and build provenance is established by attestations.

**1. Verify the signed git tag.**

```sh
git verify-tag vX.Y.Z
```

This confirms the tag was signed by the maintainer's key. The maintainer's public signing key is published on their GitHub profile (`https://github.com/nikhilxsunder.gpg` for GPG, or the account's SSH signing keys).

**2. Verify PyPI build provenance (attestations).**

Attestations are shown on the PyPI project page for each file. For artifacts built in GitHub Actions you can also verify provenance locally with the GitHub CLI:

```sh
gh attestation verify <downloaded-artifact> --repo toros-dev/toros
```

This confirms the artifact was built by the expected repository and workflow, from a specific commit, and was not uploaded by hand.

## Security Updates and Announcements

Security updates will be announced via:

- GitHub Security Advisories
- GitHub release notes and the `CHANGELOG`
- The documentation portal

## Security Design Principles

toros follows established security design principles, adapted from Saltzer and Schroeder to the context of a data representation library:

1. **Economy of mechanism**: One stored record (the fact table), views that hold no values of their own, and a strictly layered architecture keep the trusted computing base small.
2. **Fail-safe defaults**: Strict input validation, missing kept distinct from zero, and an exception where a conflict cannot be ranked. No silent failure and no silent choice.
3. **Complete mediation**: Every payload is validated at the fact-table boundary before anything is built from it; nothing downstream accepts an unvalidated string.
4. **Open design**: toros is MIT-licensed and fully open source. The concept map and the conflict policy are readable data, and correctness is validated by comparison against the filings themselves.
5. **Separation of privilege**: Fetching and representing are separate packages. toros cannot make a request, and the client that can holds no credentials.
6. **Least privilege**: toros performs no network I/O, holds no credentials, and touches the filesystem only at a path you pass.
7. **Least common mechanism**: A layered design with no backward imports minimizes shared state; no function reads the system clock or a global setting to decide what "latest" means.
8. **Psychological acceptability**: Lineage is attached by default, not on request, so the auditable path is also the convenient one.
9. **Limited attack surface**: No sockets, no deserialization of code-bearing formats, no markup taken from data, and a notebook repr without JavaScript keep exposure small.
10. **Input validation with allowlists**: Values, dates, periods and tags are validated against explicit constraints, and a tag resolves to a concept only if the map lists it.

---

For questions about this policy, please contact nsunder724@gmail.com.
