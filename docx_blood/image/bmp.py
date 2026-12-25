"""BMP images."""

from ._header import BaseImageHeader
from .constants import MIME_TYPE


class Bmp(BaseImageHeader):
    _start = b"BM"
    content_type = property(lambda self: MIME_TYPE.BMP)
    default_ext = property(lambda self: "bmp")
