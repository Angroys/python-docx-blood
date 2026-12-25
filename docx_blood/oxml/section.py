"""Element classes for sections, headers and footers."""

from copy import deepcopy

from .. import _native as N
from .._etree import wrap_all
from .._native import A
from ..enum.section import WD_HEADER_FOOTER, WD_ORIENTATION, WD_SECTION_START
from ..shared import Length
from .simpletypes import ST_OnOff, ST_SignedTwipsMeasure, ST_TwipsMeasure, XsdString
from .xmlchemy import BaseOxmlElement, OptionalAttribute, RequiredAttribute, ZeroOrMore, ZeroOrOne


class CT_HdrFtr(BaseOxmlElement):
    """`w:hdr` and `w:ftr`."""

    p = ZeroOrMore("w:p", successors=())
    tbl = ZeroOrMore("w:tbl", successors=())

    @property
    def inner_content_elements(self):
        return self.xpath("./w:p | ./w:tbl")


class CT_HdrFtrRef(BaseOxmlElement):
    """`w:headerReference` and `w:footerReference`."""

    type_ = RequiredAttribute("w:type", WD_HEADER_FOOTER)
    rId = RequiredAttribute("r:id", XsdString)


class CT_PageMar(BaseOxmlElement):
    """`w:pgMar`, the page margins."""

    top = OptionalAttribute("w:top", ST_SignedTwipsMeasure)
    right = OptionalAttribute("w:right", ST_TwipsMeasure)
    bottom = OptionalAttribute("w:bottom", ST_SignedTwipsMeasure)
    left = OptionalAttribute("w:left", ST_TwipsMeasure)
    header = OptionalAttribute("w:header", ST_TwipsMeasure)
    footer = OptionalAttribute("w:footer", ST_TwipsMeasure)
    gutter = OptionalAttribute("w:gutter", ST_TwipsMeasure)


class CT_PageSz(BaseOxmlElement):
    """`w:pgSz`, the page size."""

    w = OptionalAttribute("w:w", ST_TwipsMeasure)
    h = OptionalAttribute("w:h", ST_TwipsMeasure)
    orient = OptionalAttribute("w:orient", WD_ORIENTATION, default=WD_ORIENTATION.PORTRAIT)


def _through(child, attr, as_length=False):
    """A property for an attribute of `w:pgMar` or `w:pgSz`."""

    def getter(self):
        e = getattr(self, child)
        return None if e is None else getattr(e, attr)

    def setter(self, value):
        e = getattr(self, "get_or_add_" + child)()
        if as_length and value is not None and not isinstance(value, Length):
            value = Length(value)
        setattr(e, attr, value)

    return property(getter, setter)


class CT_SectPr(BaseOxmlElement):
    """`w:sectPr`, at the end of its section."""

    headerReference = ZeroOrMore("w:headerReference", None)
    footerReference = ZeroOrMore("w:footerReference", None)
    type = ZeroOrOne("w:type", None)
    pgSz = ZeroOrOne("w:pgSz", None)
    pgMar = ZeroOrOne("w:pgMar", None)
    titlePg = ZeroOrOne("w:titlePg", None)

    top_margin = _through("pgMar", "top")
    right_margin = _through("pgMar", "right")
    bottom_margin = _through("pgMar", "bottom", True)
    left_margin = _through("pgMar", "left", True)
    header = _through("pgMar", "header", True)
    footer = _through("pgMar", "footer", True)
    gutter = _through("pgMar", "gutter", True)
    page_width = _through("pgSz", "w")
    page_height = _through("pgSz", "h")

    def _add_reference(self, e, type_, rId):
        e.type_ = type_
        e.rId = rId
        return e

    def add_footerReference(self, type_, rId):
        return self._add_reference(self._add_footerReference(), type_, rId)

    def add_headerReference(self, type_, rId):
        return self._add_reference(self._add_headerReference(), type_, rId)

    def _reference(self, tag, type_):
        found = self.xpath("./%s[@w:type='%s']" % (tag, WD_HEADER_FOOTER.to_xml(type_)))
        return found[0] if found else None

    def get_footerReference(self, type_):
        return self._reference("w:footerReference", type_)

    def get_headerReference(self, type_):
        return self._reference("w:headerReference", type_)

    def _drop_reference(self, e, what):
        if e is None:
            raise ValueError("CT_SectPr has no %s reference" % what)
        rId = e.rId
        self.remove(e)
        return rId

    def remove_footerReference(self, type_):
        return self._drop_reference(self.get_footerReference(type_), "footer")

    def remove_headerReference(self, type_):
        return self._drop_reference(self.get_headerReference(type_), "header")

    def clone(self):
        """A copy without the revision ids in the attributes."""
        copy = deepcopy(self)
        copy.attrib.clear()
        return copy

    def iter_inner_content(self):
        """The paragraphs and tables of the section."""
        data = N.listing(A, self._t.h, self._i, 2)
        if data is None:
            raise ValueError("%r is not in list" % (self,))
        yield from wrap_all(self._t, data)

    @property
    def orientation(self):
        pgSz = self.pgSz
        return WD_ORIENTATION.PORTRAIT if pgSz is None else pgSz.orient

    @orientation.setter
    def orientation(self, value):
        self.get_or_add_pgSz().orient = value if value else WD_ORIENTATION.PORTRAIT

    @property
    def preceding_sectPr(self):
        found = self.xpath("./preceding::w:sectPr[1]")
        return found[0] if found else None

    @property
    def start_type(self):
        type_ = self.type
        val = None if type_ is None else type_.val
        return WD_SECTION_START.NEW_PAGE if val is None else val

    @start_type.setter
    def start_type(self, value):
        if value is None or value is WD_SECTION_START.NEW_PAGE:
            self._remove_type()
        else:
            self.get_or_add_type().val = value

    @property
    def titlePg_val(self):
        titlePg = self.titlePg
        return False if titlePg is None else titlePg.val

    @titlePg_val.setter
    def titlePg_val(self, value):
        if value in [None, False]:
            self._remove_titlePg()
        else:
            self.get_or_add_titlePg().val = True


class CT_SectType(BaseOxmlElement):
    """`w:type` of a section."""

    val = OptionalAttribute("w:val", WD_SECTION_START)
