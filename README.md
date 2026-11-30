<div align="center">
    <img src="https://raw.githubusercontent.com/toros-dev/toros/main/assets/exported/toros_banner.png" alt="toros Logo">
</div>

## Point-in-time financial statements for Python: every XBRL fact on one concept × period × vintage cube, with the tag lineage that produced it.

|                  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **CI / Quality** | [![Build](https://github.com/edgar-sec-dev-team/toros/actions/workflows/main.yml/badge.svg)](https://github.com/edgar-sec-dev-team/toros/actions/workflows/main.yml) [![Analyze](https://github.com/edgar-sec-dev-team/toros/actions/workflows/analyze.yml/badge.svg)](https://github.com/edgar-sec-dev-team/toros/actions/workflows/analyze.yml) [![Tests](https://github.com/edgar-sec-dev-team/toros/actions/workflows/test.yml/badge.svg)](https://github.com/edgar-sec-dev-team/toros/actions/workflows/test.yml) [![Docs](https://github.com/edgar-sec-dev-team/toros/actions/workflows/docs.yml/badge.svg)](https://edgar-sec-dev-team.github.io/toros/stable/) [![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff) |
| **Security**     | [![CodeQL](https://github.com/edgar-sec-dev-team/toros/actions/workflows/codeql.yml/badge.svg)](https://github.com/edgar-sec-dev-team/toros/actions/workflows/codeql.yml)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Coverage**     | [![Coverage](https://codecov.io/gh/edgar-sec-dev-team/toros/graph/badge.svg)](https://codecov.io/gh/edgar-sec-dev-team/toros)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **Packaging**    | [![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv) [![Hatch project](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/pypa/hatch/master/docs/assets/badge/v0.json)](https://github.com/pypa/hatch)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Distribution** | [![PyPI](https://img.shields.io/pypi/v/toros.svg?include_prereleases)](https://pypi.org/project/toros/) [![Python Versions](https://img.shields.io/pypi/pyversions/toros.svg)](https://pypi.org/project/toros/)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **License**      | [![License](https://img.shields.io/pypi/l/toros.svg)](https://github.com/edgar-sec-dev-team/toros/blob/main/LICENSE)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Usage**        | [![PyPI Downloads](https://static.pepy.tech/badge/toros)](https://pepy.tech/projects/toros)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

<!--
TODO before the first alpha, each needs an id that does not exist yet:
  Security:          OpenSSF Best Practices badge (register the project, then add /projects/<id>/badge)
  Security:          Socket badge (needs a released version with code in it)
  Research / Index:  Zenodo concept DOI (minted on the first GitHub release)
-->

> **Pre-alpha.** `toros` `0.0.1` on PyPI reserves the name and contains no code. This README describes the design the first alpha is being built to. Nothing below is importable yet, and module paths will move until `1.0.0`.

## What it is

toros is a typed representation layer for XBRL financial data. It takes what a company reported to the SEC and returns one object: a cube indexed by concept, period and vintage, in which every cell is a fact record (value, units, as-filed tag, accession, form, filing date) rather than a bare number. A financial statement is a slice of the cube, a line item is a time series through it, and a restatement is a second vintage of a cell that already existed.

Two problems make that harder than a pivot, and they are the reason the package exists. Tags do not live forever: the us-gaap taxonomy deprecates, splits and merges elements from one annual release to the next, so a single economic line item is spread across several tags over a filer's history. And the same period is reported more than once: in the 10-Q, again in the 10-K, and again as a comparative a year later, sometimes with a different value. toros resolves the first with a versioned concept map and keeps the second as an axis.

| Area           | Module             | Contents                                                                                                                                                                            |
| -------------- | ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Facts**      | `toros.facts`      | The long fact table: one typed row per reported fact, built from an `edgar-sec` `CompanyFacts` object. This table is the record; everything else is derived from it                 |
| **Concepts**   | `toros.concepts`   | Canonical concept ids, the versioned `ConceptMap` from canonical id to as-filed tags with their taxonomy validity ranges, and the conflict policy that picks between competing tags |
| **Periods**    | `toros.periods`    | Typed `Period` values (instant or duration), fiscal calendars, year-to-date versus discrete quarters, and the derived fourth quarter                                                |
| **Cube**       | `toros.cube`       | The concept × period × vintage view over the fact table, as-of selection, per-concept series and their lineage                                                                      |
| **Statements** | `toros.statements` | Balance sheet, income statement and cash flow statement as two-dimensional slices with a fixed line-item hierarchy, and the pandas accessor that keeps their metadata reachable     |
| **Exceptions** | `toros.exceptions` | `TorosError` and its subclasses                                                                                                                                                     |

toros sits between the transport and the models:

| Package                                                             | Role                                 | Relation to toros                                                                              |
| ------------------------------------------------------------------- | ------------------------------------ | ---------------------------------------------------------------------------------------------- |
| [`edgar-sec`](https://github.com/nikhilxsunder/edgar-sec)           | SEC EDGAR API client, sync and async | toros reads the objects it returns and performs no network I/O of its own                      |
| `toros`                                                             | Representation                       | This package                                                                                   |
| [`cultivars-data`](https://github.com/nikhilxsunder/cultivars-data) | Data layer of cultivars              | Installs toros alongside [`fedfred`](https://github.com/nikhilxsunder/fedfred) and `edgar-sec` |

toros requires `edgar-sec`, `pyarrow` and `xarray`; `numpy` and `pandas` arrive with `xarray`. `polars` is optional and only used for `to_polars()`.

### Scope of the first alpha

The first alpha builds on the SEC's `companyfacts` endpoint, and that fixes what it can represent: facts tagged in a standard taxonomy (`us-gaap`, `ifrs-full`, `dei`, `srt`) and reported for the entity as a whole. Segment and other dimensional facts, company extension tags, and the `decimals` attribute are not in that endpoint and are out of scope until toros can read instance documents directly. The concept map ships curated for the primary-statement line items and nothing else; an unmapped tag stays reachable under its as-filed name and is never guessed into a concept.

## Installation

Requires Python 3.12 or later.

```bash
pip install toros
```

Until the first alpha is published this installs the empty `0.0.1` placeholder. Alphas will need `--pre`:

```bash
pip install --pre toros
```

With `uv`:

```bash
uv add --prerelease allow toros
```

For a reproducible research environment, pin the exact version. A conda-forge package will follow the first stable release.

## Quick start

> The calls below are the target API. Printed output will be added from real runs once the first alpha exists; none is shown before then.

### From filings to a cube

```python
import edgar_sec as ed
from toros.cube import FactCube

edgar = ed.EdgarAPI()
facts = edgar.get_company_facts(ticker="AAPL")

cube = FactCube.from_company_facts(facts)
cube.dims                                   # ("concept", "period", "vintage")
```

Fetching is `edgar-sec`'s job, so the async path changes one line and nothing in toros:

```python
edgar = ed.EdgarAPI().Async
facts = await edgar.get_company_facts(ticker="AAPL")
```

### A line item through time, and where each number came from

```python
revenue = cube.series("Revenue", frequency="quarterly")   # latest vintage of every period
revenue.lineage()                                          # as-filed tag, accession and form behind each value
```

`"Revenue"` is a canonical concept. Across a filer's history it may be supplied by `SalesRevenueNet`, then `Revenues`, then `RevenueFromContractWithCustomerExcludingAssessedTax`; the series is continuous and the lineage says which tag supplied which period. A fourth quarter that was never filed is computed from the annual figure and the nine-month year-to-date figure, and is marked as derived.

### What was known on a given day

```python
then = cube.as_of("2018-11-05")             # only filings on file that day
then.series("Revenue", frequency="quarterly")
```

Later restatements and later comparatives do not exist in `then`. A backtest built on it sees the numbers a reader of EDGAR would have seen, and no others.

### A statement

```python
from toros.statements import IncomeStatement

stmt = IncomeStatement(cube, frequency="annual")
stmt.to_pandas()                            # concept × period DataFrame; units, tags and accessions under the .fin accessor
```

## Design

Three commitments run through the package and are worth knowing before you read any docstring.

**The fact table is the record; the cube is a view.** A concept × period × vintage cube is almost entirely empty, so toros stores one row per reported fact and materializes the three-dimensional view on demand. Nothing is stored only in the cube, and any cell can be traced back to exactly one row, or to the rows it was derived from.

**Vintage is an axis, never an overwrite.** A value reported again in a later filing adds a coordinate; it does not replace the earlier one. "Latest", "as first reported" and "as of a date" are selections along that axis, declared by the caller and restated in the result, so two people who disagree about a number can see that they chose different vintages.

**Every number names the tag and the filing that produced it.** Resolution from as-filed tags to a canonical concept is done by a versioned map and an ordered conflict policy, both of which are data you can read. The winning tag and accession are written into the cell. Derived values are flagged as derived and carry their inputs. Where the policy cannot rank two competing facts, toros raises instead of choosing.

Every exception the package raises derives from `toros.exceptions.TorosError` and from a builtin (`ValueError`, `KeyError` or `LookupError` as appropriate), so code written against the builtins keeps working.

Packages re-export modules rather than classes; import a class from the module that defines it, as in the examples above.

## Documentation

- Stable: <https://edgar-sec-dev-team.github.io/toros/stable/>
- Development: <https://edgar-sec-dev-team.github.io/toros/dev/>

The API reference is generated from the docstrings, every one of which carries a runnable, deterministic example; the examples double as the doctest suite. Examples run against recorded `companyfacts` payloads shipped with the test suite, never against the live API.

## Development

```bash
git clone https://github.com/edgar-sec-dev-team/toros.git
cd toros
uv sync --all-groups
uv run pytest                               # unit tests
uv run pytest --doctest-modules src/toros   # docstring examples
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run make -C docs html                    # documentation
```

Contributions are welcome; see [CONTRIBUTING.md](https://github.com/edgar-sec-dev-team/toros/blob/main/CONTRIBUTING.md) for the conventions (Google-style docstrings with doctests, strict typing, no silent failure) and [SECURITY.md](https://github.com/edgar-sec-dev-team/toros/blob/main/SECURITY.md) for reporting vulnerabilities.

## Citation

A concept DOI will be minted with the first release. Until then, cite the repository:

```bibtex
@software{sunder_toros,
  author  = {Sunder, Nikhil},
  title   = {toros: Point-in-time financial statements for Python},
  year    = {2026},
  url     = {https://github.com/edgar-sec-dev-team/toros}
}
```

## License

MIT. See [LICENSE](https://github.com/edgar-sec-dev-team/toros/blob/main/LICENSE).
