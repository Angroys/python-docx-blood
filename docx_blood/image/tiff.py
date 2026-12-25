"""TIFF images."""

from ._header import BaseImageHeader
from .constants import MIME_TYPE


class Tiff(BaseImageHeader):
    content_type = property(lambda self: MIME_TYPE.TIFF)
    default_ext = property(lambda self: "tiff")
