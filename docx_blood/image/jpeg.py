"""JPEG images."""

from ._header import BaseImageHeader
from .constants import MIME_TYPE


class Jpeg(BaseImageHeader):
    content_type = property(lambda self: MIME_TYPE.JPEG)
    default_ext = property(lambda self: "jpg")


class Exif(Jpeg):
    """An image with its details in Exif form, as from a camera."""


class Jfif(Jpeg):
    """An image with its details in JFIF form."""
