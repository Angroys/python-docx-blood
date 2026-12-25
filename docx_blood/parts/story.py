"""What the document, headers, footers and comments have in common."""

from .. import _native as N
from ..opc.constants import RELATIONSHIP_TYPE as RT
from ..opc.part import XmlPart
from ..oxml.shape import CT_Inline
from ..shared import lazyproperty


class StoryPart(XmlPart):
    """A part with paragraphs and tables."""

    def get_or_add_image(self, image_descriptor):
        """The relationship id and the image; the same picture is stored once."""
        package = self._package
        assert package is not None
        image_part = package.get_or_add_image_part(image_descriptor)
        return self.relate_to(image_part, RT.IMAGE), image_part.image

    def get_style(self, style_id, style_type):
        return self._document_part.get_style(style_id, style_type)

    def get_style_id(self, style_or_name, style_type):
        return self._document_part.get_style_id(style_or_name, style_type)

    def new_pic_inline(self, image_descriptor, width=None, height=None):
        """A `wp:inline` with the image."""
        rId, image = self.get_or_add_image(image_descriptor)
        cx, cy = image.scaled_dimensions(width, height)
        return CT_Inline.new_pic_inline(self.next_id, rId, image.filename, cx, cy)

    @property
    def next_id(self):
        """One more than the highest number in an `id` attribute."""
        e = self._element
        n = N.next_id(e._t.h, e._i)
        if n:
            return n
        used = [int(s) for s in e.xpath("//@id") if s.isdigit()]
        return max(used) + 1 if used else 1

    @lazyproperty
    def _document_part(self):
        package = self.package
        assert package is not None
        return package.main_document_part
