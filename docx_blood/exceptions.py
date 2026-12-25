"""Errors of the package."""


class PythonDocxError(Exception):
    """The base of these errors."""


class InvalidSpanError(PythonDocxError):
    """The cells to merge do not form a rectangle."""


class InvalidXmlError(PythonDocxError):
    """The XML breaks the schema."""
