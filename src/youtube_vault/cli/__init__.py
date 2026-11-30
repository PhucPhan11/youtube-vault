"""Command-line interface (Typer + Rich).

User-visible text (``help=``, command docstrings, which Typer shows as help, and console
messages) is Vietnamese. Always ``escape()`` titles, paths and error text before printing:
Rich would otherwise swallow ``[jNQX…]`` ids and ``[twitter]`` tags as markup.
"""

from __future__ import annotations

from .main import app

__all__ = ["app"]
