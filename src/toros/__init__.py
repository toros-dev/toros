# filepath: /src/toros/__init__.py
#
# Copyright (c) 2026 Nikhil Sunder, John Bernardin, Charlie Tucker and Jake Schultz
# SPDX-License-Identifier: MIT
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""Toros: point-in-time financial statements from XBRL facts.

The package turns what a company reported to the SEC into one object: a
cube indexed by concept, period and vintage, in which every cell is a
fact record rather than a bare number. A financial statement is a slice
of that cube, a line item is a time series through it, and a
restatement is a second vintage of a cell that already existed. The
workflow the layout follows runs in the order the data does. Fetch a
filer's facts with ``edgar-sec``; build the fact table, which validates
every value, date and period at the boundary; resolve as-filed tags to
canonical concepts through the versioned concept map; view the table as
a cube and select a vintage; and read a statement or a series from that
selection, with the lineage of every number attached.

The package has one rule that every module keeps: a number never
travels without its provenance. The fact table is the only place a
value is stored, and the cube and every statement are views over it
that hold nothing of their own. Each value they return keeps reachable
the as-filed tag and the accession that supplied it; a derived value
carries its inputs and says that it is derived; and a later filing adds
a vintage and never overwrites an earlier one. That is what lets two
readers who disagree about a figure see that they chose different
vintages, and what keeps a reported number and a computed one distinct
wherever the two could be confused.

Names are imported from the module that defines them: ``from toros.cube
import FactCube``, ``from toros.periods import Period``. Nothing below
the module level is re-exported here, so an import path names the layer
and the class. The modules are also reachable as attributes
(``toros.cube``) and are imported on first access rather than with the
package, so ``import toros`` loads none of ``pyarrow``, ``xarray`` or
``pandas``, and neither does importing :mod:`~toros.periods` or
:mod:`~toros.concepts`, which need only the standard library.

Layout, from the bottom layer up. :mod:`~toros.exceptions` is the error
hierarchy every module raises from. :mod:`~toros.periods` holds the
typed reporting period, fiscal calendars and the arithmetic between
year-to-date and discrete quarters, and :mod:`~toros.concepts` the
canonical concepts, the concept map and the conflict policy that picks
between competing tags. :mod:`~toros.facts` builds the fact table from
an ``edgar-sec`` response and is the only module that reads one.
:mod:`~toros.cube` is the concept by period by vintage view, with as-of
selection, series and lineage, and :mod:`~toros.statements` the balance
sheet, income statement and cash flow statement read from it. Each
layer imports only from the layers before it. toros performs no network
I/O: fetching is ``edgar-sec``'s, sync or async, and nothing here opens
a socket.

Example:
    The modules are listed in ``__all__`` and loaded on first access:

    >>> import toros
    >>> toros.__all__
    ['concepts', 'cube', 'exceptions', 'facts', 'periods', 'statements']
    >>> toros.periods.__name__
    'toros.periods'
"""

from __future__ import annotations
