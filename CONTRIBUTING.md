# Contributing to toros

Thank you for your interest in contributing to toros! toros is a research-grade Python library that represents XBRL financial data as a concept × period × vintage cube, and we welcome contributions of all kinds: bug reports, feature requests, documentation improvements, concept-map corrections, and code. This document provides the guidelines and instructions to get you started.

Before writing code, please read [`architecture.md`](.docs/architecture.md). It is binding for all contributions: it specifies the layering, the record-and-view discipline, the naming conventions, and the locked decisions that a PR may not silently violate. A change that conflicts with a locked decision requires a PR that updates `architecture.md` and a version bump.

## Table of Contents

- [How to Contribute](#how-to-contribute)
  - [Reporting Issues](#reporting-issues)
- [Where a Change Belongs](#where-a-change-belongs)
- [Concept Map Changes](#concept-map-changes)
- [Development Setup](#development-setup)
- [Architecture Compliance](#architecture-compliance)
- [Coding Standards](#coding-standards)
- [Static Analysis](#static-analysis)
- [Testing](#testing)
  - [Coverage Requirements](#coverage-requirements)
  - [Golden-Filing Testing](#golden-filing-testing)
  - [Property-Based Testing with Hypothesis](#property-based-testing-with-hypothesis)
  - [A Note on Assertions](#a-note-on-assertions)
- [Submitting Code Changes](#submitting-code-changes)
- [Pull Request Process](#pull-request-process)
- [Continuous Integration](#continuous-integration)
- [Documentation](#documentation)
- [Release Process](#release-process)
- [License](#license)
- [Security Vulnerability Reporting](#security-vulnerability-reporting)
- [Code of Conduct](#code-of-conduct)
- [Governance Model](#governance-model)
- [Contact](#contact)

## How to Contribute

### Reporting Issues

Before opening a new issue:

- Search the issue tracker to verify the issue hasn't already been reported.
- Use our issue templates where available for bugs, features, or documentation.
- Provide a clear and descriptive title.
- Include detailed information:
  - Steps to reproduce, ideally a minimal runnable snippet.
  - Expected behavior vs. actual behavior.
  - Environment details (OS, Python version, `edgar-sec`/`xarray`/`pandas`/`pyarrow` versions, toros version).
  - Relevant tracebacks or error messages.
- For a wrong or missing number, include everything needed to find the fact in the filing:
  - The filer (ticker or CIK), the concept, the period, and the vintage or as-of date you selected.
  - The value toros returned and its lineage (`lineage()` output: as-filed tag, accession, form).
  - The value you expected and where it appears: the accession number of the filing and the statement and line it is on.
- Tag the issue appropriately (bug, enhancement, documentation, concept-map, etc.).

## Where a Change Belongs

toros is one layer of a stack, and each layer has its own repository. Most changes belong to exactly one of them.

| The change                                                                                      | Repository                                                                                     |
| ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| The fact table, the cube, a statement, a series, lineage, period arithmetic, as-of selection    | toros                                                                                          |
| Which as-filed tags resolve to which canonical concept, and when                                | toros, under the rules in [Concept Map Changes](#concept-map-changes)                          |
| Fetching from the SEC, rate limiting, caching, the dataclasses that model an EDGAR API response | [edgar-sec](https://github.com/nikhilxsunder/edgar-sec)                                        |
| Which data providers are available under one import, aligning series across providers           | [cultivars-data](https://github.com/nikhilxsunder/cultivars-data), or the client it re-exports |
| A wrong number whose cause you have not located                                                 | An issue here. It is transferred if the cause turns out to be elsewhere                        |

toros depends on `edgar-sec` through its public response objects only, so it declares a lower bound and does not pin an exact release. A change that needs a new field on an `edgar-sec` object is two pull requests: the `edgar-sec` change first, then a toros pull request that uses it and raises the lower bound. The toros pull request is not merged until the `edgar-sec` release it needs is published.

To run toros against an `edgar-sec` working tree that sits beside this checkout:

```bash
uv sync --group dev
uv pip install -e ../edgar-sec

# --no-sync keeps uv from reinstalling the released edgar-sec
uv run --no-sync pytest --doctest-modules src/toros
```

A plain `uv run` re-syncs the environment and puts the released `edgar-sec` back, so keep `--no-sync` on every command until you are done.

## Concept Map Changes

The concept map is data, and a change to it changes the numbers every user gets. It is reviewed as strictly as code and versioned separately from it.

A pull request that adds or changes a mapping must include:

1. **The entry.** The as-filed tag, its taxonomy, the canonical concept it resolves to, and the range of taxonomy releases over which the mapping holds.
2. **Evidence.** At least one accession number in which a filer used the tag for that line item. For a deprecated element, name the taxonomy release that deprecated it and the replacement the taxonomy states, if it states one.
3. **A golden-filing test.** One filer whose history crosses the transition, showing the canonical series continuous across it, with values checked against the filings. See [Golden-Filing Testing](#golden-filing-testing).
4. **The rule, where it is not one-to-one.** If a concept is supplied by the sum or difference of several tags, say so explicitly. That is a derivation: the result is flagged as derived and carries its inputs.
5. **A map version bump and a `CHANGELOG` entry** that names the concepts affected.

Two things a mapping pull request may not do:

- **Guess.** A tag is never assigned to a concept because its name looks similar. An unmapped tag stays reachable under its as-filed name.
- **Change meaning silently.** If two tags measure different things under one label (a re-scoped element after a standards change, for example), they are different concepts or the mapping carries a note that appears in the lineage. They are not merged to make a series look continuous.

## Development Setup

toros uses [uv](https://docs.astral.sh/uv/) for environment and dependency management.

1. **Prerequisites**
   - Python 3.12+ (the project floor; see `.python-version`)
   - `uv`
   - Git

2. **Clone and sync**

   ```bash
   git clone https://github.com/toros-dev/toros.git
   cd toros

   # Create the virtual environment and install runtime + dev dependencies
   uv sync

   # Install the pre-commit hooks
   uv run pre-commit install
   ```

   `uv sync` reads the pinned interpreter from `.python-version` and resolves the environment from `pyproject.toml` / `uv.lock`. Develop on the project floor (3.12) so you catch accidental use of newer-version features; CI runs the full matrix upward.

3. **Optional extras**

   ```bash
   uv sync --extra polars   # to_polars() on statements and series
   uv sync --extra all      # everything
   ```

   Nothing needs credentials or a network connection. toros performs no network I/O, and the test suite and the docstring examples run against recorded `companyfacts` payloads kept under `tests/fixtures`.

## Architecture Compliance

toros is defensible because it is disciplined. A PR is expected to respect the following, all of which are enforced in review and most in CI:

- **Layer boundaries.** The layers (periods and concepts → fact table → cube → statements) depend only downward. No upward or backward imports. `import toros.periods` must not pull in higher layers. This is enforced by `import-linter`.
- **Record and view.** The fact table is the only place a value is stored. The cube and every statement are views over it and hold no values of their own. Nothing may be written into a view that cannot be traced to a row of the table, or to the rows it was derived from.
- **Provenance is never dropped.** Any function that returns a value returns, or keeps reachable, the as-filed tag and accession behind it. A derived value carries its inputs and a derived flag. A transformation that loses lineage is a bug, whatever it computes.
- **Vintage is an axis.** A later filing adds a coordinate and never overwrites an earlier one. No function reads the system clock: "latest" is relative to the data, and an as-of date is always an explicit argument.
- **Strategy-pattern composition.** Conflict policies, vintage selections and fiscal calendars are objects passed to a cube or statement, never new subclasses. No `LatestTenKIncomeStatement` class explosion.
- **I/O purity.** toros opens no sockets and imports no HTTP client. Only `toros.facts` imports `edgar_sec`, and only for the response types it reads. `toros.periods` and `toros.concepts` import only the standard library; `xarray` is imported only in `toros.cube`.
- **File discipline.** Files stay under roughly 400 lines except where the logic genuinely requires more. `tests/` mirrors the package tree exactly.
- **Module header.** Every `.py` file begins with the MIT header (copyright 2026 Nikhil Sunder, SPDX identifier) followed by the module docstring and `from __future__ import annotations`. See the template in `architecture.md`.

## Coding Standards

- Follow [PEP 8](https://peps.python.org/pep-0008/); style is enforced by `ruff format` and `ruff check`.
- Provide complete [type hints](https://peps.python.org/pep-0484/) on every public parameter and return value. The public surface must pass `mypy --strict`. Respect superclass contracts, use proper overloads, and do not weaken `Optional` defaults.
- Write **Google-style docstrings** with doctest examples where they clarify behavior. Document parameters, return values, and every exception raised.
- Use meaningful names; keep functions focused. Avoid unnecessary complexity and deep nesting.
- Practice defensive programming: explicit key, type and range checks, specific exception classes from `toros.exceptions`, and comprehensive error messages that name the concept, tag, period or accession involved. No silent failure, no bare `except:`.
- Type dates and periods at the boundary. Strings from the API become `datetime.date` and `Period` values in `toros.facts` and are never passed onward as strings. A period is identified by its start and end dates, not by the SEC's `frame` label, which is absent on many facts.
- Keep missing and zero distinct. A period with no fact is missing; it is never filled with zero, forward-filled or interpolated unless the caller asks for that by name.

## Static Analysis

All code is checked with the following before merge. Run them locally before opening a PR:

```bash
# Lint (includes flake8-bandit "S" security rules) and format check
uv run ruff check src/toros/ tests/
uv run ruff format --check src/toros/ tests/

# Strict static type checking on the public surface
uv run mypy src/toros/

# Layer-dependency enforcement
uv run import-linter --config pyproject.toml
```

Security-focused static analysis is covered by ruff's `S` (flake8-bandit) ruleset plus CodeQL in CI. These checks are automated through pre-commit hooks (for developers), GitHub Actions (for all PRs and releases), and required status checks: a PR cannot merge if static analysis fails. Any suppressed warning must carry an inline comment justifying the suppression.

## Testing

All new functionality and every bug fix must be accompanied by tests. Tests live under `tests/`, mirroring the package tree exactly: `toros/periods.py` is tested by `tests/test_periods.py`. Test both success and failure paths, and include edge and boundary conditions. No test may reach the network. Run the suite with:

```bash
uv run pytest
```

### Coverage Requirements

- The project floor is **90% coverage** (`--cov-fail-under=90`); PRs that drop below it will not merge.
- `toros.periods` and the resolution path in `toros.concepts` (map lookup and conflict policy) require **100% branch coverage**. A defect in either is a silent defect in every statement built on top of it.

```bash
uv run pytest --cov=toros --cov-report=term-missing
```

### Golden-Filing Testing

Correctness-by-comparison is toros's central quality strategy, not an optional extra. The reference is the filing itself:

- **As-reported values.** For a named filer, period and vintage, the statement toros builds must equal the figures in the filing, to the unit. Each expected value in a test records the accession number it was read from.
- **Transitions.** For every curated concept that crosses a taxonomy change, at least one filer's series is tested across the change (revenue across the adoption of ASC 606, for example), including the periods where old and new tags overlap.
- **Restatements.** At least one filer with a restated period is tested at both vintages: the as-first-reported value and the restated one, each selected by as-of date.
- **Accounting identities.** Where the filing satisfies them, so must the output: total assets equal total liabilities and equity, and a derived fourth quarter plus the nine-month figure equals the annual figure.

Payloads are recorded once and kept under `tests/fixtures`, trimmed to the concepts a test uses, with the CIK and retrieval date noted beside them. The comparison runs in CI without the SEC at test time. When you add a concept or a mapping, add its golden-filing test in the same PR.

### Property-Based Testing with Hypothesis

toros uses [Hypothesis](https://hypothesis.readthedocs.io/) for property-based tests that assert invariants across generated inputs rather than fixed cases. Examples of properties worth asserting:

- Building the fact table from a payload and from the same payload with its facts reordered gives the same table.
- `as_of(d)` contains no fact filed after `d`, and for `d1 <= d2` every cell of `as_of(d1)` is unchanged in `as_of(d2)` at the same vintage.
- Adding a later filing to a table changes no cell at any earlier vintage.
- Every non-missing cell of the cube traces to exactly one row of the table, or is flagged as derived and traces to its inputs.
- A `Period` that constructs successfully round-trips through its text form unchanged.

```bash
# Run property-based tests with detailed statistics
uv run pytest tests/ -k property --hypothesis-show-statistics
```

### A Note on Assertions

toros does **not** use `assert` for runtime input validation. Because `python -O` strips assertions, validation that guards user input must raise a specific exception from `toros.exceptions` instead. `assert` is reserved for the test suite, where it expresses expected outcomes. This is deliberate: a validation check that can be optimized away is not a validation check.

## Submitting Code Changes

1. **Fork and clone** the repository.
2. **Create a branch** from `main` with a descriptive, prefixed name (`feature/`, `fix/`, `docs/`, `map/`), e.g. `feature/fiscal-calendar-53-week`.
3. **Make focused changes** following the standards above, with clear, logical commits.
4. **Sign off your commits (DCO).** Every commit must carry a `Signed-off-by` line certifying you have the right to contribute the code under the project license:

   ```bash
   git commit -s -m "Add 52/53-week fiscal calendar"
   ```

   This appends `Signed-off-by: Your Name <your.email@example.com>`, indicating agreement to the [Developer Certificate of Origin](https://github.com/toros-dev/toros/blob/main/DCO.md). PRs with unsigned-off commits will not be merged.

   Separately, **cryptographically signed commits are encouraged.** DCO sign-off (`-s`) is a legal certification; a verified signature (`-S`, or a configured `commit.gpgsign`) is what earns GitHub's "Verified" badge. If you have SSH or GPG commit signing configured, leave it on.

5. **Submit a pull request** against `main`, ensuring the full suite passes locally first.

## Pull Request Process

1. **Submission.** Open the PR against `main`, fill out the template completely, link related issues (e.g. "Fixes #42"), and keep it focused on a single objective.
2. **Review.** At least one maintainer reviews. Expect initial feedback within one to two weeks. Address requested changes and push updates. Once approved, a maintainer merges.
3. **After merging.** Your contribution ships in the next release and you are added to the contributors list.

## Continuous Integration

GitHub Actions runs on every push and PR. The pipeline blocks merge on any of:

- `mypy --strict` failure on the public surface.
- `ruff check` / `ruff format --check` failure.
- `pytest --cov=toros --cov-fail-under=90` failure.
- `pytest --doctest-modules src/toros` failure.
- `import-linter` failure on the layer dependencies.

You can run the gating checks locally with the commands in [Static Analysis](#static-analysis) and [Testing](#testing).

## Documentation

- Update the relevant documentation whenever you change behavior.
- Document all public APIs with Google-style docstrings and runnable examples for non-trivial functionality. Examples run against the recorded payloads, never the live API.
- The docs site is built with Sphinx (`pydata-sphinx-theme`, `sphinx-design`, `myst-parser`) and hosted on GitHub Pages.
- Output and documentation changes follow [`ACCESSIBILITY.md`](ACCESSIBILITY.md).
- For markdown files: consistent heading hierarchy, appropriate links, and fenced code blocks with a language specified.

## Release Process

toros follows [Semantic Versioning](https://semver.org/): MAJOR for incompatible API changes, MINOR for backward-compatible additions, PATCH for backward-compatible fixes. toros is pre-1.0: the locked decisions in `architecture.md` hold, but the wider public API may change between releases until `1.0.0`.

The concept map carries its own version. A release that changes which tag supplies a concept, for any period, says so in the `CHANGELOG` under its own heading, because it changes numbers without changing any signature.

Release procedure:

1. Open a PR with the version bump and `CHANGELOG` updates. If the release needs a newer `edgar-sec`, that release is published first, and the same PR raises the lower bound.
2. Label it `release-candidate` to trigger the full suite across the Python matrix.
3. Review the results, including property-based and golden-filing tests.
4. After merge, tag the release with a **signed** tag (`git tag -s vX.Y.Z`). A GitHub Actions workflow then publishes to PyPI via **Trusted Publishing (OIDC)** with PEP 740 digital attestations; no long-lived upload tokens exist.

## License

By contributing to toros, you agree that your contributions will be licensed under the project's [MIT License](https://github.com/toros-dev/toros/blob/main/LICENSE). Every source file carries the MIT header (copyright 2026 Nikhil Sunder).

## Security Vulnerability Reporting

Please do **not** report security vulnerabilities through public GitHub issues. Instead, use GitHub Security Advisories ("Report a vulnerability" under the Security tab) or email nsunder724@gmail.com directly. Include a detailed description and reproduction steps, and allow time for a fix before public disclosure. We acknowledge receipt within 48 hours. See [`SECURITY.md`](SECURITY.md) for the full policy.

## Code of Conduct

This project adheres to our [Code of Conduct](https://github.com/toros-dev/toros/blob/main/CODE_OF_CONDUCT.md). By participating, you are expected to uphold it. Please report unacceptable behavior to nsunder724@gmail.com.

## Governance Model

toros follows a centralized governance model. The project owner and lead, Nikhil Sunder, has final authority on the project's direction, contributions, and dispute resolution. Contributors are encouraged to participate in discussions and submit pull requests; the project owner retains the right to approve or reject changes.

## Contact

For questions, open a GitHub Discussion or Issue, or reach out at nsunder724@gmail.com.
