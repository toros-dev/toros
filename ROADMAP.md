# Roadmap

This document states what toros intends to do, and what it does not intend to do, over the next year. Releases are gated on exit criteria, not dates. Issue-level tracking lives in the [GitHub milestones](https://github.com/toros-dev/toros/milestones); this file is the summary those milestones roll up to.

Last updated: 2026-11-30

## Status

| Release | Theme                                                                          | State               |
| ------- | ------------------------------------------------------------------------------ | ------------------- |
| 0.0.1   | Name reservation on PyPI; no code                                              | Released 2026-05-13 |
| 1.0.0a1 | The hard part first: fact table, concept resolution and the cube for one filer | In progress         |
| 1.0.0a2 | Statements: the three primary statements, their renderers, the pandas accessor | Planned             |
| 1.0.0b1 | Validated core: golden filings, doctests, narrative docs                       | Planned             |
| 1.0.0   | Stable: API guarantee on the validated core                                    | Planned             |
| 1.1.0   | Instance documents: dimensional facts, `decimals`, extension tags              | Planned             |

## Principles

1. **One filer right before many.** No concept enters the map and no data source is added until the path from payload to statement is validated for the filers already covered.
2. **Correctness by comparison with the filing.** A concept is stable only when the series toros builds for it reproduces the figures in the filings, at more than one vintage, for a named filer.
3. **Representation only.** toros performs no network I/O. Fetching, rate limiting and caching belong to `edgar-sec`, and toros reads the objects it returns.
4. **A small curated surface.** The concept map covers the primary-statement line items and is versioned. An unmapped tag stays reachable under its as-filed name and is never guessed into a concept.
5. **Scoped stability.** Semantic Versioning guarantees apply to the stable core. Everything else is marked experimental and may change in any minor release.
6. **Criteria, not dates.** A release ships when its exit criteria are met.

## The stack

toros is one layer of three. This roadmap covers toros; the other two have their own.

| Package          | Role                                                                                           | Roadmap                                                                                |
| ---------------- | ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `edgar-sec`      | Transport: the SEC EDGAR API client and its response objects                                   | [edgar-sec](https://github.com/nikhilxsunder/edgar-sec/blob/main/ROADMAP.md)           |
| `toros`          | Representation: the fact table, the cube and statements                                        | This file                                                                              |
| `cultivars-data` | The data layer: provider clients today, a provider-neutral way to fetch an aligned panel later | [cultivars-data](https://github.com/nikhilxsunder/cultivars-data/blob/main/ROADMAP.md) |

`edgar-sec` has a rebuild of its own planned. toros reads its response objects in one module, `toros.facts`, so a change to those objects is a change to one file here.

## 1.0.0a1: the hard part first

The design stands or falls on whether one line item can be carried cleanly across a taxonomy change with its vintages intact. The first alpha proves that for one filer before anything is built on top of it.

**Work**

- `toros.periods`: the typed `Period` (instant or duration), fiscal years and quarters from the filer's own calendar, year-to-date versus discrete quarters, and the derived fourth quarter.
- `toros.facts`: the fact table built from an `edgar-sec` `CompanyFacts` object, with validation at the boundary.
- `toros.concepts`: the `ConceptMap` format and its version, the ordered conflict policy, and a seed set of concepts that includes revenue across the adoption of ASC 606.
- `toros.cube`: the concept × period × vintage view, `as_of`, `series`, and `lineage`.
- `toros.exceptions`: `TorosError` and its subclasses.
- Recorded `companyfacts` payloads for the filers under test, trimmed and kept under `tests/fixtures`.
- [`architecture.md`](.docs/architecture.md): the layering and the locked decisions, written down before the alpha is tagged.

**Exit criteria.** For one filer whose history crosses the adoption of ASC 606:

- Quarterly and annual revenue are continuous across the transition, including the periods where old and new tags overlap, and equal the figures in the filings.
- The same series selected as first reported and as latest differ exactly where the filings differ, and nowhere else.
- Every value's lineage names the as-filed tag and accession that supplied it, and every derived fourth quarter is flagged.
- The property tests in `CONTRIBUTING.md` pass, with 100% branch coverage on `toros.periods` and the resolution path in `toros.concepts`.

## 1.0.0a2: statements

- `toros.statements`: balance sheet, income statement and cash flow statement as two-dimensional slices, each with a fixed line-item hierarchy.
- The concept map extended from the seed set to the full primary-statement line items.
- The four renderers (`to_text()`, the HTML repr, `to_pandas()`, `to_polars()`) and the `.fin` pandas accessor, meeting the field requirements in [`ACCESSIBILITY.md`](ACCESSIBILITY.md): hierarchy, sign, units, vintage, derivation and missingness each carried by a field.

**Exit criteria.** For the filers under test, total assets equal total liabilities and equity in every period where the filing satisfies it; every statement line traces to a row of the fact table or is flagged as derived; and each renderer carries all six fields.

## 1.0.0b1: validated core

The alphas ship the surface. The beta is the evidence that it is correct.

**Stable core.** `Period`, the fact table, `ConceptMap`, `FactCube` with `as_of`, `series` and `lineage`, and the three statements. Every other public name carries an `Experimental` admonition and is excluded from the stability guarantee.

**Work**

- Test tree: `tests/` mirrors `src/`.
- Golden filings: recorded payloads and expected values, each with its accession, so comparisons run in CI without the SEC.

  | What is validated                                     | Oracle                                                           |
  | ----------------------------------------------------- | ---------------------------------------------------------------- |
  | Revenue across the adoption of ASC 606                | Filings of the 1.0.0a1 filer and one more                        |
  | A fiscal year that is not the calendar year           | To be selected                                                   |
  | A 52/53-week fiscal calendar                          | To be selected                                                   |
  | A restated period, at both vintages                   | To be selected                                                   |
  | Leases across the adoption of ASC 842                 | To be selected                                                   |
  | Credit-loss allowances across the adoption of ASC 326 | To be selected                                                   |
  | Latest-vintage selection, across many filers          | The SEC's `frames` endpoint, where a frame exists for the period |
  | Balance sheet and fourth-quarter identities           | The filings themselves                                           |

- Docstrings: every core class has Args, Example, and Raises.
- Doctests run in CI with `--doctest-modules`; the Sphinx build runs with `-W`.
- Docs: install, quickstart, a page on vintages and as-of selection, a page on the concept map and how to read lineage, and one notebook executed in CI against recorded payloads.
- Housekeeping: README output blocks replaced with real runs; `ACCESSIBILITY.md` and `SECURITY.md` rewritten against the code; README, CHANGELOG and CONTRIBUTING consistent with the package as shipped.

**Exit criteria.** All of the above, with coverage at the CONTRIBUTING floor: 90% overall, and 100% branch coverage on `toros.periods` and the resolution path.

## 1.0.0: stable

- A beta period with no API changes to the stable core and no change to which tag supplies a curated concept.
- Classifier set to `Production/Stable`; documentation version banner enabled.
- Release tagged, signed, and published by `release.yml`; Zenodo DOI minted; conda-forge feedstock submitted.

From 1.0.0 onward, a breaking change to the stable core requires a major version. A concept-map change that alters a returned number is not an API break, and it is always a `CHANGELOG` entry under its own heading.

## 1.1.0: instance documents

The `companyfacts` endpoint carries only standard-taxonomy facts reported for the entity as a whole. This release reads the filings themselves, so the cube can hold what that endpoint leaves out:

- Dimensional facts: segments, products, geographies and other axes, as additional coordinates on the fact table.
- The `decimals` attribute, so a value states its own precision.
- Company extension tags, reachable under their as-filed names.
- The filer's own presentation hierarchy, as an alternative to the fixed one.

This release is gated on an XBRL instance and linkbase parser, which is a separate package and does not exist yet. The stable core does not change: the new facts are more rows in the same table.

## Under consideration

Not scheduled. Each needs a concrete case before it gets a milestone.

- Multi-filer panels: an entity axis on the cube, for cross-sectional work and for the aligned panels `cultivars-data` intends to serve.
- Dense array export of a cube selection, with an explicit mask for missing cells, for models that need a tensor.
- Filers that report under `ifrs-full`, which needs its own curated map.
- The concept map seeded mechanically from the taxonomy's deprecation records, as a reviewed proposal generator and never as an automatic mapping.
- A polars-backed fact table, if profiling shows the gain.

## Not planned

- Fetching, caching and rate limiting. These are `edgar-sec`'s.
- Mapping tags to concepts by name similarity or by a learned model. An unmapped tag stays unmapped.
- Narrative content of filings: notes, management discussion, and anything not tagged as a numeric fact.
- Market data, valuation ratios, screens and other analytics. toros represents what was filed; analysis is built on it elsewhere.
- Filings made to regulators other than the SEC.

## How this roadmap changes

The file is revised at each release and whenever a milestone's scope changes. Proposals for new concepts, new data sources or scope changes go through a GitHub issue; see [CONTRIBUTING.md](CONTRIBUTING.md) for the evidence and golden-filing requirements a concept-map change must meet.
