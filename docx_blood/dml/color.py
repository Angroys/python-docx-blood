"""The color of text."""

from ..enum.dml import MSO_COLOR_TYPE
from ..oxml.simpletypes import ST_HexColorAuto
from ..shared import ElementProxy


class ColorFormat(ElementProxy):
    """The color of a run or a style."""

    def __init__(self, rPr_parent):
        super().__init__(rPr_parent)

    @property
    def rgb(self):
        """The color, or None if there is none or Word picks it."""
        color = self._color
        if color is None:
            return None
        rgb = color.val
        return None if rgb == ST_HexColorAuto.AUTO else rgb

    @rgb.setter
    def rgb(self, value):
        if value is None and self._color is None:
            return
        rPr = self._element.get_or_add_rPr()
        rPr._remove_color()
        if value is not None:
            rPr.get_or_add_color().val = value

    @property
    def theme_color(self):
        """The member of `MSO_THEME_COLOR`, or None."""
        color = self._color
        return None if color is None else color.themeColor

    @theme_color.setter
    def theme_color(self, value):
        if value is not None:
            self._element.get_or_add_rPr().get_or_add_color().themeColor = value
        elif self._color is not None:
            self._element.rPr._remove_color()

    @property
    def type(self):
        """How the color is given, a member of `MSO_COLOR_TYPE`, or None."""
        color = self._color
        if color is None:
            return None
        if color.themeColor is not None:
            return MSO_COLOR_TYPE.THEME
        return MSO_COLOR_TYPE.AUTO if color.val == ST_HexColorAuto.AUTO else MSO_COLOR_TYPE.RGB

    @property
    def _color(self):
        rPr = self._element.rPr
        return None if rPr is None else rPr.color
