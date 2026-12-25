"""Errors about packages."""


class OpcError(Exception):
    """The base of these errors."""


class PackageNotFoundError(OpcError):
    """There is no package at the path."""
