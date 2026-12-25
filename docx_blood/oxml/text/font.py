"""Element classes for run properties."""

from ...enum.dml import MSO_THEME_COLOR
from ...enum.text import WD_COLOR_INDEX, WD_UNDERLINE
from ..ns import nsdecls
from ..parser import parse_xml
from ..simpletypes import ST_HexColor, ST_HpsMeasure, ST_OnOff, ST_String, ST_VerticalAlignRun
from ..xmlchemy import BaseOxmlElement, OptionalAttribute, RequiredAttribute, ZeroOrOne, value_property


class CT_Color(BaseOxmlElement):
    """`w:color`."""

    val = RequiredAttribute("w:val", ST_HexColor)
    themeColor = OptionalAttribute("w:themeColor", MSO_THEME_COLOR)


class CT_Fonts(BaseOxmlElement):
    """`w:rFonts`."""

    ascii = OptionalAttribute("w:ascii", ST_String)
    hAnsi = OptionalAttribute("w:hAnsi", ST_String)


class CT_Highlight(BaseOxmlElement):
    """`w:highlight`."""

    val = RequiredAttribute("w:val", WD_COLOR_INDEX)


class CT_HpsMeasure(BaseOxmlElement):
    """`w:sz`, a size in half points."""

    val = RequiredAttribute("w:val", ST_HpsMeasure)


def _script_property(kind):
    """`subscript` and `superscript`, which share `w:vertAlign`."""

    def getter(self):
        vertAlign = self.vertAlign
        return None if vertAlign is None else vertAlign.val == kind

    def setter(self, value):
        if value is None:
            self._remove_vertAlign()
        elif bool(value):
            self.get_or_add_vertAlign().val = kind
        elif getter(self):
            self._remove_vertAlign()

    return property(getter, setter)


class CT_RPr(BaseOxmlElement):
    """`w:rPr`."""

    rStyle = ZeroOrOne("w:rStyle", None)
    rFonts = ZeroOrOne("w:rFonts", None)
    b = ZeroOrOne("w:b", None)
    bCs = ZeroOrOne("w:bCs", None)
    i = ZeroOrOne("w:i", None)
    iCs = ZeroOrOne("w:iCs", None)
    caps = ZeroOrOne("w:caps", None)
    smallCaps = ZeroOrOne("w:smallCaps", None)
    strike = ZeroOrOne("w:strike", None)
    dstrike = ZeroOrOne("w:dstrike", None)
    outline = ZeroOrOne("w:outline", None)
    shadow = ZeroOrOne("w:shadow", None)
    emboss = ZeroOrOne("w:emboss", None)
    imprint = ZeroOrOne("w:imprint", None)
    noProof = ZeroOrOne("w:noProof", None)
    snapToGrid = ZeroOrOne("w:snapToGrid", None)
    vanish = ZeroOrOne("w:vanish", None)
    webHidden = ZeroOrOne("w:webHidden", None)
    color = ZeroOrOne("w:color", None)
    sz = ZeroOrOne("w:sz", None)
    highlight = ZeroOrOne("w:highlight", None)
    u = ZeroOrOne("w:u", None)
    vertAlign = ZeroOrOne("w:vertAlign", None)
    rtl = ZeroOrOne("w:rtl", None)
    cs = ZeroOrOne("w:cs", None)
    specVanish = ZeroOrOne("w:specVanish", None)
    oMath = ZeroOrOne("w:oMath", None)

    highlight_val = value_property("w:highlight", "w:val", WD_COLOR_INDEX)
    rFonts_ascii = value_property("w:rFonts", "w:ascii", ST_String, optional=True)
    rFonts_hAnsi = value_property("w:rFonts", "w:hAnsi", ST_String, optional=True, keep=True)
    style = value_property("w:rStyle", "w:val", ST_String)
    sz_val = value_property("w:sz", "w:val", ST_HpsMeasure)
    u_val = value_property("w:u", "w:val", WD_UNDERLINE, optional=True, fresh=True)
    subscript = _script_property(ST_VerticalAlignRun.SUBSCRIPT)
    superscript = _script_property(ST_VerticalAlignRun.SUPERSCRIPT)

    def _new_color(self):
        return parse_xml('<w:color %s w:val="000000"/>' % nsdecls("w"))

    def _get_bool_val(self, name):
        return self._switches[name].fget(self)

    def _set_bool_val(self, name, value):
        self._switches[name].fset(self, value)

    _switches = {
        name: value_property("w:" + name, "w:val", ST_OnOff, optional=True, default=True)
        for name in (
            "b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish"
            " webHidden rtl cs specVanish oMath"
        ).split()
    }


class CT_Underline(BaseOxmlElement):
    """`w:u`."""

    val = OptionalAttribute("w:val", WD_UNDERLINE)


class CT_VerticalAlignRun(BaseOxmlElement):
    """`w:vertAlign`."""

    val = RequiredAttribute("w:val", ST_VerticalAlignRun)
