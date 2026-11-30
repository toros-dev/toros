# Accessibility

toros is a Python library that represents XBRL financial data as a concept × period × vintage cube. Its accessibility surface is smaller than a web application's: a text and notebook output layer for statements, series and their lineage, and a documentation site. This file states what each of those is being built to do, what has not been checked, and how to report a barrier.

This is a statement of design requirements, not of current behavior and not a conformance claim. toros is pre-alpha: no code has been released, so nothing below has been tested. Each section describes the requirement the first alpha is held to, and [Known Gaps](#known-gaps) lists what is unverified, which today is all of it. The file will be rewritten against the code when the first alpha ships.

## Table of Contents

- [Scope](#scope)
- [Library Output](#library-output)
- [Documentation Site](#documentation-site)
- [Figures](#figures)
- [Known Gaps](#known-gaps)
- [Reporting a Barrier](#reporting-a-barrier)
- [Contributing Accessibly](#contributing-accessibly)

## Scope

| Surface                 | Where it lives                                             | Status                           |
| ----------------------- | ---------------------------------------------------------- | -------------------------------- |
| Statements and series   | `toros.statements`, `toros.cube`                           | Not yet built; requirements below |
| Lineage records         | `lineage()` on a series or statement                       | Not yet built; requirements below |
| Exceptions and warnings | `toros.exceptions`                                         | Not yet built; requirements below |
| Documentation site      | `docs/source`, built with Sphinx and `pydata-sphinx-theme` | Not yet built                    |

toros performs no network I/O. Fetching is done by [`edgar-sec`](https://github.com/nikhilxsunder/edgar-sec), and errors raised while fetching are that package's own. toros is responsible for the errors it raises while building and querying the cube.

The library draws no figures. Series and statements are returned as data and plotting is left to the caller, so the accessibility of any chart you build from toros output is in your hands. See [Plotting Your Own Results](#plotting-your-own-results) for suggestions.

## Library Output

### Statements are data first

A statement or series holds its structure (line items, periods, values, units, lineage) separately from its rendering. One object renders four ways, so you can pick the form that works with your tools:

| Renderer        | Output                   | Requirement                                                                                                                            |
| --------------- | ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| `to_text()`     | Fixed-width plain text   | Only ASCII rule characters (`=` and `-`). No color, no ANSI escape codes, no box-drawing characters.                                   |
| `_repr_html_()` | HTML `<div>` for Jupyter | Real `<table>`, `<caption>`, `<thead>`, `<th scope>` and `<tbody>` elements. No JavaScript, and no colors that assume a light background. |
| `to_pandas()`   | `DataFrame`              | Line items as the index, periods as columns; units, tags, accessions and derivation flags stay reachable, so nothing is lost.          |
| `to_polars()`   | `DataFrame`              | Needs the `polars` extra.                                                                                                              |

### Conventions of printed financial statements that toros does not rely on

Printed statements carry a good deal of meaning through layout and color. Each of these has a plain-text or structured equivalent in toros output, and the visual form is never the only carrier:

| Printed convention                        | What toros does instead                                                                                                                      |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Hierarchy shown by indentation            | Every line item carries an explicit level and parent. Indentation in `to_text()` is a rendering of those fields, and the fields are in the structured routes. |
| Negative values in parentheses or in red  | A leading minus sign. No color, and parentheses are never the sole marker.                                                                   |
| Scale stated once in a header ("in millions") | Units and scale are stated in the title line of the text rendering and travel with the data in the structured routes.                    |
| Footnote marks or italics for adjusted figures | A derived value (for example a fourth quarter computed from the annual and nine-month figures) is flagged in its own field and named in the notes. |
| A blank cell                              | "Not reported" and zero are different values. A period with no fact is marked as missing in words, never left empty.                        |
| Restated figures marked by a column label | Vintage is stated in the title line ("as of 2018-11-05", "latest", "as first reported") and is a coordinate in the structured routes.        |

### Tag names and labels

XBRL element names are long run-together words, such as `RevenueFromContractWithCustomerExcludingAssessedTax`. Speech synthesizers read these poorly and braille displays truncate them. toros carries the taxonomy's human-readable label alongside every as-filed tag, shows the label by default, and keeps the element name available as a separate field.

### If you use a screen reader or braille display

Fixed-width text tables rely on column alignment, which linear readers do not convey well, and statements are wide: one column per period. The structured routes are usually easier to navigate:

1. Call `to_pandas()` and read the frame row by row, or export it to CSV.
2. Read one line item at a time with `series()`, which is a single column of period and value.
3. In a notebook, use the HTML repr, which exposes the caption and table headers to assistive technology.
4. Read the notes, which hold the vintage, units and any derivations in plain sentences.

### Errors and warnings

Failures raise subclasses of `toros.exceptions.TorosError`, with messages that name the offending concept, tag, period or accession and state the expected form in a complete sentence. Messages are plain text with no color or markup.

## Documentation Site

The site will be built with Sphinx and `pydata-sphinx-theme`, so it will inherit that theme's baseline: semantic landmarks, a skip link, keyboard-operable navigation and responsive layout. Those theme properties have not been verified against a toros build, because there is not one yet.

What the project is responsible for itself:

- **Color contrast.** The accent palette has not been chosen. When it is, every text pair will be computed against its background in both themes and the ratios recorded in this file, against 4.5:1 for body text and 3:1 for large text and interface components.
- **Light and dark themes.** Both will be supported, including the logo, which needs a variant that holds contrast on a dark header.
- **Docstrings as documentation.** The API reference is generated from Google-style docstrings, so the content is available as plain text inside Python (`help(obj)`, an IDE hover, or a language server) without the website.
- **Copyable examples.** Docstring examples are doctests that run in CI against recorded payloads, so what you copy is what was verified.

## Figures

toros has no example gallery. If one is added, its figures fall under [Contributing Accessibly](#contributing-accessibly), and this section will state what was and was not checked.

### Plotting Your Own Results

Because toros returns data, you control how it is drawn. For a line item across periods and vintages:

- Distinguish vintages by line style or marker as well as color, and label each line directly with its filing date.
- Mark derived values with a distinct marker shape, not a lighter shade of the same color.
- Show a missing period as a gap in the line, and say in the caption that it is a gap, so that it is not read as zero or as an interpolated value.
- State units and scale on the axis label.
- Write the figure's conclusion in the surrounding text.

## Known Gaps

These are accurate as of this writing.

| #   | Gap                                                                                                                                         | Effect                                                                                                             |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 1   | No code has been released. Everything under [Library Output](#library-output) is a requirement, not verified behavior.                      | Nothing in this file can be relied on until it is rewritten against the first alpha.                               |
| 2   | No assistive-technology testing has been done on any surface.                                                                               | No claim here comes from using a screen reader, magnifier or voice control.                                        |
| 3   | No automated checks in CI (axe, pa11y, Lighthouse or similar).                                                                              | Regressions in the docs site would not be caught.                                                                  |
| 4   | The documentation site does not exist and its palette is not chosen.                                                                        | No contrast ratio has been computed.                                                                               |
| 5   | The cube view is an `xarray` object, and its notebook repr is `xarray`'s own HTML, with its own stylesheet and collapsible sections.         | toros does not control that markup and has not audited it. The statement and series reprs are the supported route. |
| 6   | Wide statements exceed terminal width, and the behavior of `to_text()` when period columns do not fit has not been designed.                | Wrapped fixed-width tables are hard to read for everyone and worse under magnification.                            |
| 7   | Taxonomy labels are supplied by the SEC's data and are not always present or unique.                                                        | Where a label is missing, output falls back to the element name.                                                   |

## Reporting a Barrier

If something in toros or its documentation is hard or impossible to use with your tools, please tell us. Include:

1. What you were trying to do and which page, function or output was involved.
2. The tool or setup you use (screen reader and browser, notebook front end, terminal, magnifier, and so on).
3. What happened and what you expected.

Ways to reach us:

- Open an issue using the [bug report template](https://github.com/toros-dev/toros/issues/new/choose) and add "accessibility" to the title.
- Email the maintainer at nsunder724@gmail.com if you would rather not file publicly.

We will acknowledge a report, say whether we can reproduce it, and say what we plan to do. This is a small, maintainer-led open-source project, so we cannot promise a timeline, but accessibility reports are treated as bugs, not feature requests.

## Contributing Accessibly

For changes that touch output or documentation:

- **New renderers or fields.** Keep meaning in text, not in color or position alone. Add the same information to `to_text()` and to the structured routes.
- **Statement layout.** Hierarchy, sign, units, vintage, derivation and missingness each have a field. Do not introduce a layout convention that carries one of them without the field.
- **HTML output.** Use semantic elements (`<table>`, `<th>`, `<caption>`), avoid hard-coded colors that assume a light background, and emit no JavaScript.
- **Documentation.** Give every figure alt text that states its conclusion. Use heading levels in order, write descriptive link text (not "here"), and keep tables to real tabular data.
- **Error messages.** Name the offending value and the expected form in a complete sentence, and raise a package exception class, not a raw library one.
- **Docs theme changes.** Check contrast of any new color pair against 4.5:1 for text and 3:1 for large text and interface components, in both light and dark themes, and record the ratio in this file.

Pull requests that close any item under [Known Gaps](#known-gaps) are welcome.