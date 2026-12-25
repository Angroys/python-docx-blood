"""Pictures in the text."""

from .enum.shape import WD_INLINE_SHAPE
from .oxml.ns import nsmap
from .shared import Parented


class InlineShapes(Parented):
    """The pictures and other shapes in the lines of the body."""

    def __init__(self, body_elm, parent):
        super().__init__(parent)
        self._body = body_elm

    def __getitem__(self, idx):
        try:
            inline = self._inline_lst[idx]
        except IndexError:
            raise IndexError("inline shape index [%d] out of range" % idx)
        return InlineShape(inline)

    def __iter__(self):
        return (InlineShape(inline) for inline in self._inline_lst)

    def __len__(self):
        return len(self._inline_lst)

    @property
    def _inline_lst(self):
        return self._body.xpath("//w:p/w:r/w:drawing/wp:inline")


def _side(name, doc):
    """The width or height, which is stored for the shape and for the picture in it."""

    def getter(self):
        return getattr(self._inline.extent, name)

    def setter(self, value):
        setattr(self._inline.extent, name, value)
        setattr(self._inline.graphic.graphicData.pic.spPr, name, value)

    return property(getter, setter, None, doc)


class InlineShape:
    """A shape that sits in a line of text."""

    def __init__(self, inline):
        self._inline = inline

    height = _side("cy", "The height.")
    width = _side("cx", "The width.")

    @property
    def type(self):
        data = self._inline.graphic.graphicData
        uri = data.uri
        if uri == nsmap["pic"]:
            linked = data.pic.blipFill.blip.link is not None
            return WD_INLINE_SHAPE.LINKED_PICTURE if linked else WD_INLINE_SHAPE.PICTURE
        if uri == nsmap["c"]:
            return WD_INLINE_SHAPE.CHART
        return WD_INLINE_SHAPE.SMART_ART if uri == nsmap["dgm"] else WD_INLINE_SHAPE.NOT_IMPLEMENTED
