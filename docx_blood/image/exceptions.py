"""Errors about images."""


class InvalidImageStreamError(Exception):
    """The image is damaged."""


class UnexpectedEndOfFileError(Exception):
    """The image ends too early."""


class UnrecognizedImageError(Exception):
    """The file is not an image of a kind that is known."""
