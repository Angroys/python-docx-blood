"""The part with an image."""

import hashlib

from ..image.image import Image
from ..opc.part import Part
from ..shared import Emu, Inches


class ImagePart(Part):
    def __init__(self, partname, content_type, blob, image=None):
        super().__init__(partname, content_type, blob)
        self._image = image

    @property
    def default_cx(self):
        """The width at the image's own resolution."""
        image = self.image
        return Inches(image.px_width / image.horz_dpi)

    @property
    def default_cy(self):
        """The height; the original uses the horizontal resolution for it too."""
        image = self.image
        return Emu(int(round(914400 * image.px_height / image.horz_dpi)))

    @property
    def filename(self):
        """The name of the file the image came from, or one made of the extension."""
        return "image.%s" % self.partname.ext if self._image is None else self._image.filename

    @classmethod
    def from_image(cls, image, partname):
        return ImagePart(partname, image.content_type, image.blob, image)

    @property
    def image(self):
        if self._image is None:
            self._image = Image.from_blob(self.blob)
        return self._image

    @classmethod
    def load(cls, partname, content_type, blob, package):
        return cls(partname, content_type, blob)

    @property
    def sha1(self):
        return hashlib.sha1(self.blob).hexdigest()
