"""PNG images."""

from ._header import BaseImageHeader
from .constants import MIME_TYPE


class Png(BaseImageHeader):
    content_type = property(lambda self: MIME_TYPE.PNG)
    default_ext = property(lambda self: "png")
