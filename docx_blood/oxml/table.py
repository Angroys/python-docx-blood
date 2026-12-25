"""Element classes for tables."""

from .. import _native as N
from .._etree import wrap, wrap_all
from .._native import A
from ..enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from ..exceptions import InvalidSpanError
from ..shared import Emu, Length, Twips
from .ns import nsdecls, qn
from .parser import parse_xml
from .shared import CT_DecimalNumber
from .simpletypes import ST_Merge, ST_TblLayoutType, ST_TblWidth, ST_TwipsMeasure, XsdInt
from .text.paragraph import CT_P
from .xmlchemy import (
    BaseOxmlElement,
    OneAndOnlyOne,
    OneOrMore,
    OptionalAttribute,
    RequiredAttribute,
    ZeroOrMore,
    ZeroOrOne,
    ensure,
    value_property,
)


class CT_Height(BaseOxmlElement):
    """`w:trHeight`."""

    val = OptionalAttribute("w:val", ST_TwipsMeasure)
    hRule = OptionalAttribute("w:hRule", WD_ROW_HEIGHT_RULE)


def _height_property(attr, kind):
    """A row height property; assigning always adds `w:trPr`."""
    inner = value_property("w:trPr/w:trHeight", attr, kind, optional=True, keep=True)

    def setter(self, value):
        ensure(self, b"w:trPr")
        inner.fset(self, value)

    return property(inner.fget, setter)


class CT_Row(BaseOxmlElement):
    """`w:tr`."""

    tblPrEx = ZeroOrOne("w:tblPrEx", None)
    trPr = ZeroOrOne("w:trPr", None)
    tc = ZeroOrMore("w:tc")

    trHeight_hRule = _height_property("w:hRule", WD_ROW_HEIGHT_RULE)
    trHeight_val = _height_property("w:val", ST_TwipsMeasure)

    @property
    def grid_after(self):
        trPr = self.trPr
        return 0 if trPr is None else trPr.grid_after

    @property
    def grid_before(self):
        trPr = self.trPr
        return 0 if trPr is None else trPr.grid_before

    def tc_at_grid_offset(self, grid_offset):
        """The cell that starts at a column of the layout grid."""
        left = grid_offset - self.grid_before
        for tc in self.tc_lst:
            if left <= 0:
                if left == 0:
                    return tc
                break
            left -= tc.grid_span
        raise ValueError(f"no `tc` element at grid_offset={grid_offset}")

    @property
    def tr_idx(self):
        return self.getparent().tr_lst.index(self)

    def _new_tc(self):
        return CT_Tc.new()


class CT_Tbl(BaseOxmlElement):
    """`w:tbl`."""

    tblPr = OneAndOnlyOne("w:tblPr")
    tblGrid = OneAndOnlyOne("w:tblGrid")
    tr = ZeroOrMore("w:tr")

    @property
    def bidiVisual_val(self):
        bidiVisual = self.tblPr.bidiVisual
        return None if bidiVisual is None else bidiVisual.val

    @bidiVisual_val.setter
    def bidiVisual_val(self, value):
        tblPr = self.tblPr
        if value is None:
            tblPr._remove_bidiVisual()
        else:
            tblPr.get_or_add_bidiVisual().val = bool(value)

    @property
    def col_count(self):
        return len(self.tblGrid.gridCol_lst)

    def iter_tcs(self):
        """The cells, row by row."""
        for tr in self.tr_lst:
            yield from tr.tc_lst

    @classmethod
    def new_tbl(cls, rows, cols, width):
        """A table with empty cells of equal width."""
        twips = (Emu(width // cols) if cols > 0 else Emu(0)).twips
        # `range` and `*` take numbers only, and so did the text the original builds a table from.
        range(cols)
        "" * rows
        tbl = parse_xml(
            '<w:tbl %s><w:tblPr><w:tblW w:type="auto" w:w="0"/><w:tblLook w:firstColumn="1" w:firstRow="1"'
            ' w:lastColumn="0" w:lastRow="0" w:noHBand="0" w:noVBand="1" w:val="04A0"/></w:tblPr></w:tbl>'
            % nsdecls("w")
        )
        w = b"%d" % twips
        rows, cols = max(rows, 0), max(cols, 0)
        if rows * (cols + 1) > 50_000_000:
            raise MemoryError("a table with %d rows and %d columns is too large" % (rows, cols))
        if N.fill_table(tbl._t.h, tbl._i, rows, cols, w, len(w)) != 1:
            raise MemoryError("the table is too large")
        if cols == 0:
            # Without a child, the line break in the text the original starts from stays.
            for e in [tbl.tblGrid] + tbl.tr_lst:
                e.text = "\n  "
        return tbl

    @property
    def tblStyle_val(self):
        return self.tblPr.style

    @tblStyle_val.setter
    def tblStyle_val(self, styleId):
        self.tblPr.style = styleId

    def _grid(self):
        """The cells of the layout grid as Blood lists them, or None if Python has to find out what is wrong."""
        return _cell_list(self, 0)


def _cell_list(e, what):
    data = N.listing(A, e._t.h, e._i, what)
    return None if data is None else N.refs(data)


class CT_TblGrid(BaseOxmlElement):
    """`w:tblGrid`."""

    gridCol = ZeroOrMore("w:gridCol", None)


class CT_TblGridCol(BaseOxmlElement):
    """`w:gridCol`."""

    w = OptionalAttribute("w:w", ST_TwipsMeasure)

    @property
    def gridCol_idx(self):
        return self.getparent().gridCol_lst.index(self)


class CT_TblLayoutType(BaseOxmlElement):
    """`w:tblLayout`."""

    type = OptionalAttribute("w:type", ST_TblLayoutType)


class CT_TblPr(BaseOxmlElement):
    """`w:tblPr`."""

    tblStyle = ZeroOrOne("w:tblStyle", None)
    bidiVisual = ZeroOrOne("w:bidiVisual", None)
    jc = ZeroOrOne("w:jc", None)
    tblLayout = ZeroOrOne("w:tblLayout", None)

    @property
    def alignment(self):
        jc = self.jc
        return None if jc is None else jc.val

    @alignment.setter
    def alignment(self, value):
        self._remove_jc()
        if value is not None:
            self.get_or_add_jc().val = value

    @property
    def autofit(self):
        tblLayout = self.tblLayout
        return tblLayout is None or tblLayout.type != "fixed"

    @autofit.setter
    def autofit(self, value):
        self.get_or_add_tblLayout().type = "autofit" if value else "fixed"

    @property
    def style(self):
        tblStyle = self.tblStyle
        return None if tblStyle is None else tblStyle.val

    @style.setter
    def style(self, value):
        self._remove_tblStyle()
        if value is not None:
            self._add_tblStyle().val = value


class CT_TblPrEx(BaseOxmlElement):
    """`w:tblPrEx`, exceptions to the table properties in one row."""


class CT_TblWidth(BaseOxmlElement):
    """`w:tcW` and similar."""

    w = RequiredAttribute("w:w", XsdInt)
    type = RequiredAttribute("w:type", ST_TblWidth)

    @property
    def width(self):
        """The width, or None if it is not a length."""
        return Twips(self.w) if self.type == "dxa" else None

    @width.setter
    def width(self, value):
        self.type = "dxa"
        self.w = Emu(value).twips


class CT_Tc(BaseOxmlElement):
    """`w:tc`."""

    tcPr = ZeroOrOne("w:tcPr", None)
    p = OneOrMore("w:p")
    tbl = OneOrMore("w:tbl")

    # -- place in the table ------------------------------------------------

    @property
    def bottom(self):
        """The row below the last one this cell spans."""
        if self.vMerge is not None:
            below = self._tc_below
            if below is not None and below.vMerge == ST_Merge.CONTINUE:
                return below.bottom
        return self._tr_idx + 1

    @property
    def grid_offset(self):
        """The column of the layout grid where the cell starts."""
        return self._tr.grid_before + sum(tc.grid_span for tc in self.xpath("./preceding-sibling::w:tc"))

    left = grid_offset

    @property
    def right(self):
        return self.grid_offset + self.grid_span

    @property
    def top(self):
        if self.vMerge is None or self.vMerge == ST_Merge.RESTART:
            return self._tr_idx
        return self._tc_above.top

    # -- properties --------------------------------------------------------

    @property
    def grid_span(self):
        tcPr = self.tcPr
        return 1 if tcPr is None else tcPr.grid_span

    @grid_span.setter
    def grid_span(self, value):
        self.get_or_add_tcPr().grid_span = value

    @property
    def vMerge(self):
        tcPr = self.tcPr
        return None if tcPr is None else tcPr.vMerge_val

    @vMerge.setter
    def vMerge(self, value):
        self.get_or_add_tcPr().vMerge_val = value

    @property
    def width(self):
        tcPr = self.tcPr
        return None if tcPr is None else tcPr.width

    @width.setter
    def width(self, value):
        self.get_or_add_tcPr().width = value

    # -- content -----------------------------------------------------------

    def clear_content(self):
        """Removes everything but the properties. A cell without a paragraph is not valid, so add one."""
        N.clear(self._t.h, self._i, b"w:tcPr", 6)

    @property
    def inner_content_elements(self):
        return self.xpath("./w:p | ./w:tbl")

    def iter_block_items(self):
        tags = (qn("w:p"), qn("w:tbl"), qn("w:sdt"))
        return (e for e in self if e.tag in tags)

    @classmethod
    def new(cls):
        return parse_xml("<w:tc %s><w:p/></w:tc>" % nsdecls("w"))

    def _new_tbl(self):
        raise NotImplementedError("use CT_Tbl.new_tbl() to add a new table, specifying rows and columns")

    # -- merging -----------------------------------------------------------

    def merge(self, other_tc):
        """Merges the rectangle between this cell and another, and returns its top left cell."""
        top, left, height, width = self._span_dimensions(other_tc)
        tc = self._tbl.tr_lst[top].tc_at_grid_offset(left)
        tc._grow_to(width, height)
        return tc

    def _add_width_of(self, other_tc):
        if self.width and other_tc.width:
            self.width = Length(self.width + other_tc.width)

    def _grow_to(self, width, height, top_tc=None):
        """Spans `width` columns here and in the `height - 1` rows below."""
        top_tc = self if top_tc is None else top_tc
        if top_tc is not self:
            merge = ST_Merge.CONTINUE
        else:
            merge = None if height == 1 else ST_Merge.RESTART
        self._span_to_width(width, top_tc, merge)
        if height > 1:
            below = self._tc_below
            assert below is not None
            below._grow_to(width, height - 1, top_tc)

    @property
    def _is_empty(self):
        """Whether the cell has just one paragraph without runs."""
        items = list(self.iter_block_items())
        if len(items) > 1:
            return False
        return isinstance(items[0], CT_P) and not items[0].r_lst

    def _move_content_to(self, other_tc):
        """Appends the content to another cell and leaves an empty paragraph."""
        if other_tc is self or self._is_empty:
            return
        other_tc._remove_trailing_empty_p()
        for e in list(self.iter_block_items()):
            other_tc.append(e)
        self.append(self._new_p())

    @property
    def _next_tc(self):
        tcs = self.xpath("./following-sibling::w:tc[1]")
        return tcs[0] if tcs else None

    def _remove(self):
        parent = self.getparent()
        assert parent is not None
        parent.remove(self)

    def _remove_trailing_empty_p(self):
        last = list(self.iter_block_items())[-1]
        if isinstance(last, CT_P) and not last.r_lst:
            self.remove(last)

    def _span_dimensions(self, other_tc):
        """Top, left, height and width of the rectangle; an error if the cells do not form one."""
        a, b = self, other_tc
        a_top, a_left, a_bottom, a_right = a.top, a.left, a.bottom, a.right
        b_top, b_left, b_bottom, b_right = b.top, b.left, b.bottom, b.right
        wrong = "requested span not rectangular"
        if (a_top == b_top and a_bottom != b_bottom) or (a_left == b_left and a_right != b_right):
            raise InvalidSpanError(wrong)
        # One cell sticks out of the other's rows or columns on both sides.
        if (a_top < b_top and a_bottom > b_bottom) or (b_top < a_top and b_bottom > a_bottom):
            raise InvalidSpanError(wrong)
        if (a_left < b_left and a_right > b_right) or (b_left < a_left and b_right > a_right):
            raise InvalidSpanError(wrong)
        top, left = min(a_top, b_top), min(a_left, b_left)
        return top, left, max(a_bottom, b_bottom) - top, max(a_right, b_right) - left

    def _span_to_width(self, grid_width, top_tc, vMerge):
        self._move_content_to(top_tc)
        while self.grid_span < grid_width:
            self._swallow_next_tc(grid_width, top_tc)
        self.vMerge = vMerge

    def _swallow_next_tc(self, grid_width, top_tc):
        """Takes in the next cell of the row."""
        tc = self._next_tc
        if tc is None:
            raise InvalidSpanError("not enough grid columns")
        if self.grid_span + tc.grid_span > grid_width:
            raise InvalidSpanError("span is not rectangular")
        tc._move_content_to(top_tc)
        self._add_width_of(tc)
        self.grid_span += tc.grid_span
        tc._remove()

    # -- neighbours --------------------------------------------------------

    @property
    def _tbl(self):
        return self.xpath("./ancestor::w:tbl[position()=1]")[0]

    @property
    def _tr(self):
        return self.xpath("./ancestor::w:tr[position()=1]")[0]

    @property
    def _tr_idx(self):
        return self._tbl.tr_lst.index(self._tr)

    @property
    def _tr_above(self):
        above = self.xpath("./ancestor::w:tr[position()=1]/preceding-sibling::w:tr[1]")
        if not above:
            raise ValueError("no tr above topmost tr in w:tbl")
        return above[0]

    @property
    def _tr_below(self):
        rows = self._tbl.tr_lst
        i = rows.index(self._tr) + 1
        return rows[i] if i < len(rows) else None

    @property
    def _tc_above(self):
        return self._tr_above.tc_at_grid_offset(self.grid_offset)

    @property
    def _tc_below(self):
        below = self._tr_below
        return None if below is None else below.tc_at_grid_offset(self.grid_offset)


class CT_TcPr(BaseOxmlElement):
    """`w:tcPr`."""

    tcW = ZeroOrOne("w:tcW", None)
    gridSpan = ZeroOrOne("w:gridSpan", None)
    vMerge = ZeroOrOne("w:vMerge", None)
    vAlign = ZeroOrOne("w:vAlign", None)

    @property
    def grid_span(self):
        gridSpan = self.gridSpan
        return 1 if gridSpan is None else gridSpan.val

    @grid_span.setter
    def grid_span(self, value):
        self._remove_gridSpan()
        if value > 1:
            self.get_or_add_gridSpan().val = value

    vAlign_val = value_property("w:vAlign", "w:val", WD_CELL_VERTICAL_ALIGNMENT)
    vMerge_val = value_property(
        "w:vMerge", "w:val", ST_Merge, optional=True, default=ST_Merge.CONTINUE, fresh=True
    )

    @property
    def width(self):
        tcW = self.tcW
        return None if tcW is None else tcW.width

    @width.setter
    def width(self, value):
        self.get_or_add_tcW().width = value


class CT_TrPr(BaseOxmlElement):
    """`w:trPr`."""

    gridAfter = ZeroOrOne("w:gridAfter", None)
    gridBefore = ZeroOrOne("w:gridBefore", None)
    trHeight = ZeroOrOne("w:trHeight", None)

    @property
    def grid_after(self):
        gridAfter = self.gridAfter
        return 0 if gridAfter is None else gridAfter.val

    @property
    def grid_before(self):
        gridBefore = self.gridBefore
        return 0 if gridBefore is None else gridBefore.val

    trHeight_hRule = value_property("w:trHeight", "w:hRule", WD_ROW_HEIGHT_RULE, optional=True, keep=True)
    trHeight_val = value_property("w:trHeight", "w:val", ST_TwipsMeasure, optional=True, keep=True)


class CT_VerticalJc(BaseOxmlElement):
    """`w:vAlign` of a cell."""

    val = RequiredAttribute("w:val", WD_CELL_VERTICAL_ALIGNMENT)


class CT_VMerge(BaseOxmlElement):
    """`w:vMerge`. Without a value the cell continues the one above."""

    val = OptionalAttribute("w:val", ST_Merge, default=ST_Merge.CONTINUE)
