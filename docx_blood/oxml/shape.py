"""Element classes for pictures in a line of text."""

from .ns import nsdecls, nsmap
from .parser import parse_xml
from .simpletypes import ST_Coordinate, ST_DrawingElementId, ST_PositiveCoordinate, ST_RelationshipId, XsdString, XsdToken
from .xmlchemy import BaseOxmlElement, OneAndOnlyOne, OptionalAttribute, RequiredAttribute, ZeroOrOne


class CT_Anchor(BaseOxmlElement):
    """`wp:anchor`, a drawing with a place of its own on the page."""


class CT_Blip(BaseOxmlElement):
    """`a:blip`, which names the image."""

    embed = OptionalAttribute("r:embed", ST_RelationshipId)
    link = OptionalAttribute("r:link", ST_RelationshipId)


class CT_BlipFillProperties(BaseOxmlElement):
    """`pic:blipFill`."""

    blip = ZeroOrOne("a:blip", None)


class CT_GraphicalObject(BaseOxmlElement):
    """`a:graphic`."""

    graphicData = OneAndOnlyOne("a:graphicData")


class CT_GraphicalObjectData(BaseOxmlElement):
    """`a:graphicData`."""

    pic = ZeroOrOne("pic:pic")
    uri = RequiredAttribute("uri", XsdToken)


class CT_Inline(BaseOxmlElement):
    """`wp:inline`, a drawing that sits in the text like a letter."""

    extent = OneAndOnlyOne("wp:extent")
    docPr = OneAndOnlyOne("wp:docPr")
    graphic = OneAndOnlyOne("a:graphic")

    @classmethod
    def new(cls, cx, cy, shape_id, pic):
        inline = parse_xml(cls._inline_xml())
        inline.extent.cx = cx
        inline.extent.cy = cy
        inline.docPr.id = shape_id
        inline.docPr.name = "Picture %d" % shape_id
        data = inline.graphic.graphicData
        data.uri = nsmap["pic"]
        data._insert_pic(pic)
        return inline

    @classmethod
    def new_pic_inline(cls, shape_id, rId, filename, cx, cy):
        return cls.new(cx, cy, shape_id, CT_Picture.new(0, filename, rId, cx, cy))

    @classmethod
    def _inline_xml(cls):
        return (
            '<wp:inline %s><wp:extent cx="914400" cy="914400"/><wp:docPr id="666" name="unnamed"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic><a:graphicData uri="URI not set"/></a:graphic></wp:inline>' % nsdecls("wp", "a", "pic", "r")
        )


class CT_NonVisualDrawingProps(BaseOxmlElement):
    """`wp:docPr` and `pic:cNvPr`."""

    id = RequiredAttribute("id", ST_DrawingElementId)
    name = RequiredAttribute("name", XsdString)


class CT_NonVisualPictureProperties(BaseOxmlElement):
    """`pic:cNvPicPr`."""


class CT_Picture(BaseOxmlElement):
    """`pic:pic`."""

    nvPicPr = OneAndOnlyOne("pic:nvPicPr")
    blipFill = OneAndOnlyOne("pic:blipFill")
    spPr = OneAndOnlyOne("pic:spPr")

    @classmethod
    def new(cls, pic_id, filename, rId, cx, cy):
        pic = parse_xml(cls._pic_xml())
        pic.nvPicPr.cNvPr.id = pic_id
        pic.nvPicPr.cNvPr.name = filename
        pic.blipFill.blip.embed = rId
        pic.spPr.cx = cx
        pic.spPr.cy = cy
        return pic

    @classmethod
    def _pic_xml(cls):
        return (
            '<pic:pic %s><pic:nvPicPr><pic:cNvPr id="666" name="unnamed"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
            "<a:blip/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm>"
            '<a:off x="0" y="0"/><a:ext cx="914400" cy="914400"/></a:xfrm><a:prstGeom prst="rect"/></pic:spPr></pic:pic>'
            % nsdecls("pic", "a", "r")
        )


class CT_PictureNonVisual(BaseOxmlElement):
    """`pic:nvPicPr`."""

    cNvPr = OneAndOnlyOne("pic:cNvPr")


class CT_Point2D(BaseOxmlElement):
    """`a:off`."""

    x = RequiredAttribute("x", ST_Coordinate)
    y = RequiredAttribute("y", ST_Coordinate)


class CT_PositiveSize2D(BaseOxmlElement):
    """`wp:extent` and `a:ext`."""

    cx = RequiredAttribute("cx", ST_PositiveCoordinate)
    cy = RequiredAttribute("cy", ST_PositiveCoordinate)


class CT_PresetGeometry2D(BaseOxmlElement):
    """`a:prstGeom`."""


class CT_RelativeRect(BaseOxmlElement):
    """`a:fillRect`."""


def _size(child, attr):
    """The width or height of a child, which is added on assignment."""

    def getter(self):
        e = getattr(self, child)
        return None if e is None else getattr(e, attr)

    def setter(self, value):
        setattr(getattr(self, "get_or_add_" + child)(), attr, value)

    return property(getter, setter)


class CT_ShapeProperties(BaseOxmlElement):
    """`pic:spPr`."""

    xfrm = ZeroOrOne("a:xfrm", None)
    cx = _size("xfrm", "cx")
    cy = _size("xfrm", "cy")


class CT_StretchInfoProperties(BaseOxmlElement):
    """`a:stretch`."""


class CT_Transform2D(BaseOxmlElement):
    """`a:xfrm`."""

    off = ZeroOrOne("a:off", None)
    ext = ZeroOrOne("a:ext", None)
    cx = _size("ext", "cx")
    cy = _size("ext", "cy")
