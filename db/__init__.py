"""
db/__init__.py - Marks the 'db' folder as a Python package.

Why this file stays simple:
Just like data/__init__.py and i18n/__init__.py, keeping db/__init__.py as a
package marker lets other modules import from db.connection cleanly and also
allows running `python -m db.connection` directly without Python import-order warnings.
"""
