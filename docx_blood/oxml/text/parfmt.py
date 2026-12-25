"""Element classes for paragraph properties."""

from ...enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from ...shared import Length
from ..simpletypes import ST_OnOff, ST_SignedTwipsMeasure, ST_String, ST_TwipsMeasure
from ..xmlchemy import (
    BaseOxmlElement,
    OneOrMore,
    OptionalAttribute,
    RequiredAttribute,
    ZeroOrOne,
    value_property,
)


class CT_Ind(BaseOxmlElement):
    """`w:ind`, indentation."""

    left = OptionalAttribute("w:left", ST_SignedTwipsMeasure)
    right = OptionalAttribute("w:right", ST_SignedTwipsMeasure)
    firstLine = OptionalAttribute("w:firstLine", ST_TwipsMeasure)
    hanging = OptionalAttribute("w:hanging", ST_TwipsMeasure)


class CT_Jc(BaseOxmlElement):
    """`w:jc`, alignment."""

    val = RequiredAttribute("w:val", WD_ALIGN_PARAGRAPH)


def _on_off(tag):
    return value_property(tag, "w:val", ST_OnOff, optional=True, default=True)


def _keep(tag, attr, kind):
    return value_property(tag, attr, kind, optional=True, keep=True)


class CT_PPr(BaseOxmlElement):
    """`w:pPr`."""

    pStyle = ZeroOrOne("w:pStyle", None)
    keepNext = ZeroOrOne("w:keepNext", None)
    keepLines = ZeroOrOne("w:keepLines", None)
    pageBreakBefore = ZeroOrOne("w:pageBreakBefore", None)
    widowControl = ZeroOrOne("w:widowControl", None)
    numPr = ZeroOrOne("w:numPr", None)
    tabs = ZeroOrOne("w:tabs", None)
    spacing = ZeroOrOne("w:spacing", None)
    ind = ZeroOrOne("w:ind", None)
    jc = ZeroOrOne("w:jc", None)
    outlineLvl = ZeroOrOne("w:outlineLvl", None)
    sectPr = ZeroOrOne("w:sectPr", None)

    style = value_property("w:pStyle", "w:val", ST_String)
    jc_val = value_property("w:jc", "w:val", WD_ALIGN_PARAGRAPH)
    keepLines_val = _on_off("w:keepLines")
    keepNext_val = _on_off("w:keepNext")
    pageBreakBefore_val = _on_off("w:pageBreakBefore")
    widowControl_val = _on_off("w:widowControl")
    ind_left = _keep("w:ind", "w:left", ST_SignedTwipsMeasure)
    ind_right = _keep("w:ind", "w:right", ST_SignedTwipsMeasure)
    spacing_after = _keep("w:spacing", "w:after", ST_TwipsMeasure)
    spacing_before = _keep("w:spacing", "w:before", ST_TwipsMeasure)
    spacing_line = _keep("w:spacing", "w:line", ST_SignedTwipsMeasure)

    @property
    def first_line_indent(self):
        """The indentation of the first line; negative if the other lines are indented more."""
        ind = self.ind
        if ind is None:
            return None
        hanging = ind.hanging
        return ind.firstLine if hanging is None else Length(-hanging)

    @first_line_indent.setter
    def first_line_indent(self, value):
        if value is None and self.ind is None:
            return
        ind = self.get_or_add_ind()
        ind.firstLine = ind.hanging = None
        if value is None:
            return
        if value < 0:
            ind.hanging = -value
        else:
            ind.firstLine = value

    @property
    def spacing_lineRule(self):
        """The line spacing rule; a line height without one means a multiple of the font's."""
        spacing = self.spacing
        if spacing is None:
            return None
        rule = spacing.lineRule
        if rule is None and spacing.line is not None:
            return WD_LINE_SPACING.MULTIPLE
        return rule

    @spacing_lineRule.setter
    def spacing_lineRule(self, value):
        if value is not None or self.spacing is not None:
            self.get_or_add_spacing().lineRule = value


class CT_Spacing(BaseOxmlElement):
    """`w:spacing` of a paragraph."""

    after = OptionalAttribute("w:after", ST_TwipsMeasure)
    before = OptionalAttribute("w:before", ST_TwipsMeasure)
    line = OptionalAttribute("w:line", ST_SignedTwipsMeasure)
    lineRule = OptionalAttribute("w:lineRule", WD_LINE_SPACING)


class CT_TabStop(BaseOxmlElement):
    """`w:tab`: a tab stop in paragraph properties, a tab in a run."""

    val = RequiredAttribute("w:val", WD_TAB_ALIGNMENT)
    leader = OptionalAttribute("w:leader", WD_TAB_LEADER, default=WD_TAB_LEADER.SPACES)
    pos = RequiredAttribute("w:pos", ST_SignedTwipsMeasure)

    def __str__(self):
        return "\t"


class CT_TabStops(BaseOxmlElement):
    """`w:tabs`."""

    tab = OneOrMore("w:tab", successors=())

    def insert_tab_in_order(self, pos, align, leader):
        new = self._new_tab()
        new.pos, new.val, new.leader = pos, align, leader
        for tab in self.tab_lst:
            if new.pos < tab.pos:
                tab.addprevious(new)
                return new
        self.append(new)
        return new
