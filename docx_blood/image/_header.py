"""Reads image headers with Blood."""

import ctypes
import struct

from .. import _native as N
from .._native import GONE
from .exceptions import InvalidImageStreamError, UnexpectedEndOfFileError, UnrecognizedImageError

_ERRORS = {
    1: UnrecognizedImageError,
    2: UnexpectedEndOfFileError,
    3: lambda: InvalidImageStreamError("no IHDR chunk in PNG image"),
    4: lambda: Exception("unexpected end of file"),
    5: lambda: KeyError("no APP0 marker in image"),
    6: lambda: KeyError("no APP1 marker in image"),
    7: lambda: KeyError("no start of frame (SOFn) marker in image"),
    8: lambda: struct.error("the image header is cut off"),
    9: lambda: TypeError("the image header has a value of the wrong type"),
    10: lambda: UnicodeDecodeError("utf-8", b"", 0, 0, "the image header has text that is not UTF-8"),
    11: lambda: ZeroDivisionError("division by zero"),
}


def read(blob):
    """The width and height in pixels, and the dots per inch in both directions."""
    out = (ctypes.c_uint64 * 5)()
    code = N.image(blob, len(blob), out, 5)
    if code:
        raise _ERRORS.get(code, UnrecognizedImageError)()
    return [None if v == GONE else v for v in out[1:]]


class BaseImageHeader:
    """What is known about an image."""

    _start = b""

    def __init__(self, px_width, px_height, horz_dpi, vert_dpi):
        self._px_width = px_width
        self._px_height = px_height
        self._horz_dpi = horz_dpi
        self._vert_dpi = vert_dpi

    @classmethod
    def from_stream(cls, stream):
        """Reads the header, whatever the signature says for the kinds that have nothing else to go by."""
        stream.seek(0)
        blob = bytes(stream.read())
        if cls._start:
            blob = cls._start + blob[len(cls._start) :]
        return cls(*read(blob))

    @property
    def content_type(self):
        raise NotImplementedError(
            "content_type property must be implemented by all subclasses of BaseImageHeader"
        )

    @property
    def default_ext(self):
        raise NotImplementedError(
            "default_ext property must be implemented by all subclasses of BaseImageHeader"
        )

    px_width = property(lambda self: self._px_width)
    px_height = property(lambda self: self._px_height)
    horz_dpi = property(lambda self: self._horz_dpi)
    vert_dpi = property(lambda self: self._vert_dpi)
