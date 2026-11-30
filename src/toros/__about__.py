# filepath: /src/toros/__about__.py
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
r"""Package metadata: the single source of the version and the identity strings.

The build reads ``__version__`` from this file (``[tool.hatch.version]``
in ``pyproject.toml`` points here), so the distribution's version and
the installed package's agree by construction rather than by a release
checklist; bump it here and nowhere else. The remaining names are the
identity strings the documentation build and the distribution metadata
share -- title, one-line and long descriptions, author, licence,
repository and documentation URLs -- kept as plain module attributes.
This module itself imports none of ``pyarrow``, ``xarray`` or
``pandas``, so the build backend and the documentation build can read
it from source without them.

The version follows PEP 440. A pre-release tag (``1.0.0a1``) marks an
API that may still move; a final ``1.0.0`` is the point after which a
breaking change to the stable core named in ``ROADMAP.md`` requires a
major version. The concept map carries a version of its own, which is
not this one: a release can change which tag supplies a concept without
changing any signature, and says so in the ``CHANGELOG``.

Example:
    >>> import re
    >>> from toros.__about__ import __version__, __title__, __license__
    >>> __title__, __license__
    ('toros', 'MIT')
    >>> bool(re.fullmatch(r"\d+\.\d+\.\d+((a|b|rc)\d+)?(\.post\d+)?(\.dev\d+)?", __version__))
    True
"""

from __future__ import annotations

__title__ = "toros"
__description__ = (
    "Point-in-time financial statements: XBRL facts on a concept x period x vintage cube,"
    " with the tag lineage that produced each number."
)
__summary__ = "Point-in-time financial statements from XBRL facts."
__version__ = "1.0.0a1"
__copyright__ = "Copyright (c) 2026 Nikhil Sunder, John Bernardin, Charlie Tucker and Jake Schultz"
__author__ = "Nikhil Sunder, John Bernardin, Charlie Tucker and Jake Schultz"
__email__ = "nsunder724@gmail.com, jbbernardin725@gmail.com"
__license__ = "MIT"
__repository__ = "https://github.com/toros-dev/toros"
__docs__ = "https://toros-dev.github.io/toros"