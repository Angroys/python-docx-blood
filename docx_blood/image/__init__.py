"""Finds the size and resolution of images."""

from .bmp import Bmp
from .gif import Gif
from .jpeg import Exif, Jfif
from .png import Png
from .tiff import Tiff

# The class, the place and the bytes that an image of this kind starts with.
SIGNATURES = (
    (Png, 0, b"\x89PNG\r\n\x1a\n"),
    (Jfif, 6, b"JFIF"),
    (Exif, 6, b"Exif"),
    (Gif, 0, b"GIF87a"),
    (Gif, 0, b"GIF89a"),
    (Tiff, 0, b"MM\x00*"),
    (Tiff, 0, b"II*\x00"),
    (Bmp, 0, b"BM"),
)
