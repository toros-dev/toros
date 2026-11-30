## Summary

<!-- Describe what this PR does and why. Focus on the user-visible behavior in toros. -->

## Related Issues / Discussions

<!-- e.g. Closes #123, Related to #456 -->

## Type of Change

- [ ] Bug fix
- [ ] New feature (new statement, view, selection, renderer, or fiscal calendar)
- [ ] Concept map change (new or changed mapping)
- [ ] Wrong-number fix / golden-filing update
- [ ] Performance improvement
- [ ] Documentation update
- [ ] Refactor / internal change
- [ ] CI / tooling / packaging

## Public API Impact

- [ ] No public API changes
- [ ] Adds new public API (functions, classes, arguments, or return types)
- [ ] Changes existing public API
- [ ] Removes or deprecates public API
- [ ] **Changes a locked decision in `architecture.md`** (requires a version bump and a doc update in the same PR)

If there **are** API changes, describe them clearly (including any breaking changes):

<!-- e.g. "FactCube.series() now returns a Series whose lineage() includes the concept-map version" -->

## Returned-Number Impact

<!-- A PR can change what toros returns for existing data without changing any signature. Say whether this one does. -->

- [ ] No value, tag or accession returned for existing data changes
- [ ] Changes which tag or filing supplies a value for some concept, period or vintage
- [ ] Changes a derived value, or what is flagged as derived
- [ ] Changes what is reported as missing

If any of the last three: name the concepts, filers and periods affected, and give one before and after value with its accession.

<!-- e.g. "Revenue, CIK 320193, FY2018 quarters: RevenueFromContractWithCustomerExcludingAssessedTax now wins over Revenues where both are filed; values unchanged, lineage changes." -->

## Architecture Compliance

<!-- Confirm the change respects the binding architecture. Tick what applies. -->

- [ ] Respects layer boundaries and import contracts (`lint-imports` passes)
- [ ] Record and view: no value is stored outside the fact table
- [ ] Provenance kept: every returned value keeps its as-filed tag and accession reachable; derived values carry their inputs and the derived flag
- [ ] Vintage is not overwritten, and nothing reads the system clock (as-of is an explicit argument)
- [ ] Composition via strategy objects (conflict policy, vintage selection, fiscal calendar), not new subclasses
- [ ] No network I/O: nothing outside `toros.facts` imports `edgar_sec`, and nothing imports an HTTP client
- [ ] If it needs an `edgar-sec` change, that PR is linked, its release is published, and the lower bound moves in this PR
- [ ] MIT header with SPDX identifier present on any new `.py` file
- [ ] N/A: this PR does not touch library code

## Concept Map Changes

<!-- Complete this section only if the PR adds or changes a mapping. Delete it otherwise. See CONTRIBUTING.md. -->

- [ ] The entry: as-filed tag, taxonomy, canonical concept, and the range of taxonomy releases it holds for
- [ ] Evidence: at least one accession that uses the tag for this line item; for a deprecated element, the release that deprecated it and its stated replacement
- [ ] A golden-filing test showing the series continuous across the transition for at least one filer
- [ ] If the mapping is not one-to-one, the rule is stated and the result is flagged as derived
- [ ] Concept map version bumped, with a `CHANGELOG` entry under its own heading naming the concepts affected
- [ ] No tag is mapped on name similarity alone, and no re-scoped tag is merged without a note in the lineage

## How to Test

<!-- Provide concrete steps / commands for reviewers. -->

```bash
# Full suite (runs with sockets disabled)
uv run pytest

# Targeted, e.g. a specific module or property tests
uv run pytest tests/test_periods.py
uv run pytest -k property --hypothesis-show-statistics

# Docstring examples
uv run pytest --doctest-modules src/toros

# Coverage
uv run pytest --cov=toros --cov-report=term-missing

# Layer and import contracts
uv run lint-imports --config pyproject.toml

# Docs (if relevant)
uv run make -C docs html
```

## Checklist

- [ ] Tests added/updated and pass locally
- [ ] Coverage ≥ 90% overall, and 100% branch coverage on `toros.periods` and the concept resolution path if this PR touches them
- [ ] Golden-filing test added/updated if this adds or changes a concept, a mapping, or period logic, with the accession recorded beside each expected value
- [ ] No test reaches the network; any new payload fixture is trimmed to the concepts under test and notes its CIK and retrieval date
- [ ] `uv run mypy src/toros/`, `uv run ruff check`, `uv run ruff format --check`, and `uv run lint-imports` all pass
- [ ] Output changes follow `ACCESSIBILITY.md`: hierarchy, sign, units, vintage, derivation and missingness are each carried by a field in every renderer
- [ ] Docs updated (Google-style docstrings and/or Sphinx) if behavior or API changed
- [ ] Examples and `CHANGELOG` updated if relevant
- [ ] Commits are signed off (DCO: `git commit -s`)
- [ ] No unexpected changes to generated files (docs build artifacts, cache, lockfile churn, etc.)

## Additional Context

<!-- Anything reviewers should know: filings consulted (with accession numbers), known limitations, follow-up work. -->