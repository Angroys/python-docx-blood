"""The package of a Word document."""

from .image.image import Image
from .opc.constants import RELATIONSHIP_TYPE as RT
from .opc.package import OpcPackage
from .opc.packuri import PackURI
from .parts.image import ImagePart
from .shared import lazyproperty


class Package(OpcPackage):
    """A package that stores each image once."""

    def after_unmarshal(self):
        self._gather_image_parts()

    def get_or_add_image_part(self, image_descriptor):
        return self.image_parts.get_or_add_image_part(image_descriptor)

    @lazyproperty
    def image_parts(self):
        return ImageParts()

    def _gather_image_parts(self):
        for rel in self.iter_rels():
            if not rel.is_external and rel.reltype == RT.IMAGE and rel.target_part not in self.image_parts:
                self.image_parts.append(rel.target_part)


class ImageParts:
    """The image parts of a package."""

    def __init__(self):
        self._image_parts = []

    def __contains__(self, item):
        return item in self._image_parts

    def __iter__(self):
        return iter(self._image_parts)

    def __len__(self):
        return len(self._image_parts)

    def append(self, item):
        self._image_parts.append(item)

    def get_or_add_image_part(self, image_descriptor):
        """The part with the same bytes as a file, or a new one."""
        image = Image.from_file(image_descriptor)
        part = self._get_by_sha1(image.sha1)
        return self._add_image_part(image) if part is None else part

    def _add_image_part(self, image):
        part = ImagePart.from_image(image, self._next_image_partname(image.ext))
        self.append(part)
        return part

    def _get_by_sha1(self, sha1):
        return next((part for part in self._image_parts if part.sha1 == sha1), None)

    def _next_image_partname(self, ext):
        used = [part.partname.idx for part in self]
        n = 1
        while n <= len(self) and n in used:
            n += 1
        return PackURI("/word/media/image%d.%s" % (n, ext))
