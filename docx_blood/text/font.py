"""The formatting of characters."""

from .._proxy import through_child
from ..dml.color import ColorFormat
from ..enum.text import WD_UNDERLINE
from ..shared import ElementProxy, Emu


def _tristate(name, doc):
    """True, False, or None for what the style says."""

    def getter(self):
        return self._get_bool_prop(name)

    def setter(self, value):
        self._set_bool_prop(name, value)

    return property(getter, setter, None, doc)


class Font(ElementProxy):
    """The formatting of a run or a style. None means that it comes from the style."""

    def __init__(self, r, parent=None):
        super().__init__(r, parent)
        self._r = r

    all_caps = _tristate("caps", "Capital letters.")
    bold = _tristate("b", "Bold.")
    complex_script = _tristate("cs", "Treats the text as a complex script.")
    cs_bold = _tristate("bCs", "Bold for complex scripts.")
    cs_italic = _tristate("iCs", "Italic for complex scripts.")
    double_strike = _tristate("dstrike", "Two lines through the text.")
    emboss = _tristate("emboss", "Raised.")
    hidden = _tristate("vanish", "Hidden.")
    italic = _tristate("i", "Italic.")
    imprint = _tristate("imprint", "Pressed in.")
    math = _tristate("oMath", "Treats the text as mathematics.")
    no_proof = _tristate("noProof", "Not checked for spelling.")
    outline = _tristate("outline", "Outlined.")
    rtl = _tristate("rtl", "From right to left.")
    shadow = _tristate("shadow", "With a shadow.")
    small_caps = _tristate("smallCaps", "Small capitals.")
    snap_to_grid = _tristate("snapToGrid", "Uses the grid of the document.")
    spec_vanish = _tristate("specVanish", "Always hidden, for paragraph marks.")
    strike = _tristate("strike", "A line through the text.")
    web_hidden = _tristate("webHidden", "Hidden in web view.")

    highlight_color = through_child("rPr", "highlight_val", "A member of `WD_COLOR_INDEX`.")
    subscript = through_child("rPr", "subscript", "Below the line.")
    superscript = through_child("rPr", "superscript", "Above the line.")

    @property
    def color(self):
        return ColorFormat(self._element)

    @property
    def name(self):
        """The name of the typeface."""
        rPr = self._element.rPr
        return None if rPr is None else rPr.rFonts_ascii

    @name.setter
    def name(self, value):
        rPr = self._element.get_or_add_rPr()
        rPr.rFonts_ascii = value
        rPr.rFonts_hAnsi = value

    @property
    def size(self):
        """The size as a length."""
        rPr = self._element.rPr
        return None if rPr is None else rPr.sz_val

    @size.setter
    def size(self, emu):
        rPr = self._element.get_or_add_rPr()
        rPr.sz_val = None if emu is None else Emu(emu)

    @property
    def underline(self):
        """True for a single line, False for none, or another member of `WD_UNDERLINE`."""
        rPr = self._element.rPr
        val = None if rPr is None else rPr.u_val
        if val is None or val == WD_UNDERLINE.INHERITED:
            return None
        if val == WD_UNDERLINE.SINGLE:
            return True
        return False if val == WD_UNDERLINE.NONE else val

    @underline.setter
    def underline(self, value):
        rPr = self._element.get_or_add_rPr()
        if value is True:
            value = WD_UNDERLINE.SINGLE
        elif value is False:
            value = WD_UNDERLINE.NONE
        rPr.u_val = value

    def _get_bool_prop(self, name):
        rPr = self._element.rPr
        return None if rPr is None else rPr._get_bool_val(name)

    def _set_bool_prop(self, name, value):
        self._element.get_or_add_rPr()._set_bool_val(name, value)
