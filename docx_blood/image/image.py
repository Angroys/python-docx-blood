"""An image and its size."""

import hashlib
import io
import os

from ..shared import Emu, Inches, lazyproperty
from ._header import BaseImageHeader
from .exceptions import UnrecognizedImageError

__all__ = ["BaseImageHeader", "Image"]


class Image:
    """The bytes of an image with what its header says."""

    def __init__(self, blob, filename, image_header):
        self._blob = blob
        self._filename = filename
        self._image_header = image_header

    @classmethod
    def from_blob(cls, blob):
        return cls._from_stream(io.BytesIO(blob), blob)

    @classmethod
    def from_file(cls, image_descriptor):
        """The image at a path or in an open file."""
        if isinstance(image_descriptor, str):
            with open(image_descriptor, "rb") as f:
                blob = f.read()
            return cls._from_stream(io.BytesIO(blob), blob, os.path.basename(image_descriptor))
        image_descriptor.seek(0)
        return cls._from_stream(image_descriptor, image_descriptor.read(), None)

    blob = property(lambda self: self._blob)
    content_type = property(lambda self: self._image_header.content_type)
    filename = property(lambda self: self._filename)
    px_width = property(lambda self: self._image_header.px_width)
    px_height = property(lambda self: self._image_header.px_height)
    horz_dpi = property(lambda self: self._image_header.horz_dpi)
    vert_dpi = property(lambda self: self._image_header.vert_dpi)

    @lazyproperty
    def ext(self):
        """The extension of the file name, without a dot."""
        return os.path.splitext(self._filename)[1][1:]

    @property
    def width(self):
        """The width at the image's own resolution."""
        return Inches(self.px_width / self.horz_dpi)

    @property
    def height(self):
        """The height at the image's own resolution."""
        return Inches(self.px_height / self.vert_dpi)

    def scaled_dimensions(self, width=None, height=None):
        """Width and height, where a missing one follows from the other."""
        if width is None and height is None:
            return self.width, self.height
        if width is None:
            width = round(self.width * (float(height) / float(self.height)))
        elif height is None:
            height = round(self.height * (float(width) / float(self.width)))
        return Emu(width), Emu(height)

    @lazyproperty
    def sha1(self):
        return hashlib.sha1(self._blob).hexdigest()

    @classmethod
    def _from_stream(cls, stream, blob, filename=None):
        header = _ImageHeaderFactory(stream)
        return cls(blob, "image.%s" % header.default_ext if filename is None else filename, header)


def _ImageHeaderFactory(stream):
    """The header object for the kind of image that a stream starts with."""
    from . import SIGNATURES

    stream.seek(0)
    start = stream.read(32)
    for cls, offset, signature in SIGNATURES:
        if start[offset : offset + len(signature)] == signature:
            return cls.from_stream(stream)
    raise UnrecognizedImageError
