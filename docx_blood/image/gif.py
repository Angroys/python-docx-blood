"""GIF images."""

from ._header import BaseImageHeader
from .constants import MIME_TYPE


class Gif(BaseImageHeader):
    _start = b"GIF89a"
    content_type = property(lambda self: MIME_TYPE.GIF)
    default_ext = property(lambda self: "gif")
