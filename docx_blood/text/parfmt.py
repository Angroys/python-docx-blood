"""The formatting of paragraphs."""

from .._proxy import through_child
from ..enum.text import WD_LINE_SPACING
from ..shared import ElementProxy, Emu, Length, Pt, Twips, lazyproperty
from .tabstops import TabStops

# Rules that stand for a multiple of a line, in twentieths of a point.
_LINES = {WD_LINE_SPACING.SINGLE: 240, WD_LINE_SPACING.ONE_POINT_FIVE: 360, WD_LINE_SPACING.DOUBLE: 480}


class ParagraphFormat(ElementProxy):
    """The formatting of a paragraph or a style. None means that it comes from the style."""

    alignment = through_child("pPr", "jc_val", "A member of `WD_ALIGN_PARAGRAPH`.")
    first_line_indent = through_child("pPr", "first_line_indent", "Negative if the other lines are indented more.")
    keep_together = through_child("pPr", "keepLines_val", "Keeps the paragraph on one page.")
    keep_with_next = through_child("pPr", "keepNext_val", "Keeps it on the page of the next paragraph.")
    left_indent = through_child("pPr", "ind_left", "The space on the left.")
    page_break_before = through_child("pPr", "pageBreakBefore_val", "Starts on a new page.")
    right_indent = through_child("pPr", "ind_right", "The space on the right.")
    space_after = through_child("pPr", "spacing_after", "The space below.")
    space_before = through_child("pPr", "spacing_before", "The space above.")
    widow_control = through_child("pPr", "widowControl_val", "Keeps single lines from a page of their own.")

    @property
    def line_spacing(self):
        """A number of lines, or a length."""
        pPr = self._element.pPr
        return None if pPr is None else self._line_spacing(pPr.spacing_line, pPr.spacing_lineRule)

    @line_spacing.setter
    def line_spacing(self, value):
        pPr = self._element.get_or_add_pPr()
        if value is None:
            pPr.spacing_line = pPr.spacing_lineRule = None
        elif isinstance(value, Length):
            pPr.spacing_line = value
            if pPr.spacing_lineRule != WD_LINE_SPACING.AT_LEAST:
                pPr.spacing_lineRule = WD_LINE_SPACING.EXACTLY
        else:
            pPr.spacing_line = Emu(value * Twips(240))
            pPr.spacing_lineRule = WD_LINE_SPACING.MULTIPLE

    @property
    def line_spacing_rule(self):
        """A member of `WD_LINE_SPACING`."""
        pPr = self._element.pPr
        return None if pPr is None else self._line_spacing_rule(pPr.spacing_line, pPr.spacing_lineRule)

    @line_spacing_rule.setter
    def line_spacing_rule(self, value):
        pPr = self._element.get_or_add_pPr()
        for rule, twips in _LINES.items():
            if value == rule:
                pPr.spacing_line = Twips(twips)
                value = WD_LINE_SPACING.MULTIPLE
                break
        pPr.spacing_lineRule = value

    @lazyproperty
    def tab_stops(self):
        return TabStops(self._element.get_or_add_pPr())

    @staticmethod
    def _line_spacing(spacing_line, spacing_lineRule):
        if spacing_line is not None and spacing_lineRule == WD_LINE_SPACING.MULTIPLE:
            return spacing_line / Pt(12)
        return spacing_line

    @staticmethod
    def _line_spacing_rule(line, lineRule):
        if lineRule == WD_LINE_SPACING.MULTIPLE:
            for rule, twips in _LINES.items():
                if line == Twips(twips):
                    return rule
        return lineRule
