"""Tables."""

from . import _native as N
from ._etree import wrap
from ._native import A
from ._proxy import through, through_child
from .blkcntnr import BlockItemContainer
from .enum.style import WD_STYLE_TYPE
from .oxml.simpletypes import ST_Merge
from .oxml.table import CT_Row, CT_Tbl, CT_Tc, _cell_list
from .shared import Inches, Parented, StoryChild, lazyproperty

_SAME = 1 << 63


class Table(StoryChild):
    """A table."""

    def __init__(self, tbl, parent):
        super().__init__(parent)
        self._element = self._tbl = tbl

    def add_column(self, width):
        """Adds a column on the right."""
        gridCol = self._tbl.tblGrid.add_gridCol()
        gridCol.w = width
        for tr in self._tbl.tr_lst:
            tr.add_tc().width = width
        return _Column(gridCol, self)

    def add_row(self):
        """Adds a row at the bottom, with cells as wide as the columns."""
        tr = self._tbl.add_tr()
        for gridCol in self._tbl.tblGrid.gridCol_lst:
            tc = tr.add_tc()
            if gridCol.w is not None:
                tc.width = gridCol.w
        return _Row(tr, self)

    alignment = through("_tblPr", "alignment", "A member of `WD_TABLE_ALIGNMENT`, or None.")
    autofit = through("_tblPr", "autofit", "Whether Word may change the widths of columns.")
    table_direction = through("_tbl", "bidiVisual_val", "A member of `WD_TABLE_DIRECTION`, or None.")

    def cell(self, row_idx, col_idx):
        """The cell at a place in the layout grid."""
        at = col_idx + row_idx * self._column_count
        refs = self._refs()
        return self._cells[at] if refs is None else self._some(refs, [at])[0]

    def column_cells(self, column_idx):
        """The cells of a column, once for every row."""
        refs = self._refs()
        if refs is None:
            cells = self._cells
            return [cells[i] for i in range(column_idx, len(cells), self._column_count)]
        return self._some(refs, range(column_idx, len(refs), self._column_count))

    @lazyproperty
    def columns(self):
        return _Columns(self._tbl, self)

    def row_cells(self, row_idx):
        """The cells of a row, once for every column."""
        count = self._column_count
        start = row_idx * count
        refs = self._refs()
        if refs is None:
            return self._cells[start : start + count]
        return self._some(refs, range(len(refs))[start : start + count])

    @lazyproperty
    def rows(self):
        return _Rows(self._tbl, self)

    @property
    def style(self):
        """The style of the table; assign a style, its name or None."""
        return self.part.get_style(self._tbl.tblStyle_val, WD_STYLE_TYPE.TABLE)

    @style.setter
    def style(self, style_or_name):
        self._tbl.tblStyle_val = self.part.get_style_id(style_or_name, WD_STYLE_TYPE.TABLE)

    @property
    def table(self):
        return self

    def _refs(self):
        """The cells of the layout grid as numbers. None means that something in the table is wrong; going through it
        in Python then has the right error."""
        return self._tbl._grid() if isinstance(self._tbl, CT_Tbl) else None

    def _some(self, refs, places):
        """The cells at some places of the grid. A cell that spans several is one object."""
        made = {}
        out = []
        t = self._tbl._t
        for at in places:
            r = refs[at]
            if r & _SAME:
                r = refs[r ^ _SAME]
            cell = made.get(r)
            if cell is None:
                cell = made[r] = _Cell(wrap(t, r), self)
            out.append(cell)
        return out

    @property
    def _cells(self):
        """A cell for each place in the layout grid, row by row."""
        refs = self._refs()
        if refs is not None:
            return self._some(refs, range(len(refs)))
        count = self._column_count
        cells = []
        for tc in self._tbl.iter_tcs():
            for i in range(tc.grid_span):
                if tc.vMerge == ST_Merge.CONTINUE:
                    cells.append(cells[-count])
                elif i > 0:
                    cells.append(cells[-1])
                else:
                    cells.append(_Cell(tc, self))
        return cells

    @property
    def _column_count(self):
        return self._tbl.col_count

    @property
    def _tblPr(self):
        return self._tbl.tblPr


class _Cell(BlockItemContainer):
    """A cell of a table."""

    def __init__(self, tc, parent):
        super().__init__(tc, parent)
        self._tc = tc

    def add_table(self, rows, cols):
        """Adds a table, and the empty paragraph that has to follow it."""
        width = self.width
        table = super().add_table(rows, cols, Inches(1) if width is None else width)
        self.add_paragraph()
        return table

    grid_span = through("_tc", "grid_span", "How many columns the cell spans.", read_only=True)
    width = through("_tc", "width", "The width, or None.")
    vertical_alignment = through_child("tcPr", "vAlign_val", "A member of `WD_CELL_VERTICAL_ALIGNMENT`, or None.")

    def merge(self, other_cell):
        """Merges the rectangle with this cell and another in opposite corners."""
        return _Cell(self._tc.merge(other_cell._tc), self._parent)

    @property
    def text(self):
        """The text of the paragraphs, one per line."""
        tc = self._tc
        if type(tc) is CT_Tc:
            return N.words(A, tc._t.h, tc._i, 3)
        return "\n".join(p.text for p in self.paragraphs)

    @text.setter
    def text(self, text):
        self._tc.clear_content()
        self._tc.add_p().add_r().text = text


class _Column(Parented):
    """A column of a table."""

    def __init__(self, gridCol, parent):
        super().__init__(parent)
        self._gridCol = gridCol

    @property
    def cells(self):
        return tuple(self.table.column_cells(self._index))

    @property
    def table(self):
        return self._parent.table

    width = through("_gridCol", "w", "The width, or None.")

    @property
    def _index(self):
        return self._gridCol.gridCol_idx


class _Columns(Parented):
    """The columns of a table."""

    def __init__(self, tbl, parent):
        super().__init__(parent)
        self._tbl = tbl

    def __getitem__(self, idx):
        try:
            gridCol = self._gridCol_lst[idx]
        except IndexError:
            raise IndexError("column index [%d] is out of range" % idx)
        return _Column(gridCol, self)

    def __iter__(self):
        for gridCol in self._gridCol_lst:
            yield _Column(gridCol, self)

    def __len__(self):
        return len(self._gridCol_lst)

    @property
    def table(self):
        return self._parent.table

    @property
    def _gridCol_lst(self):
        return self._tbl.tblGrid.gridCol_lst


class _Row(Parented):
    """A row of a table."""

    def __init__(self, tr, parent):
        super().__init__(parent)
        self._tr = self._element = tr

    @property
    def cells(self):
        """A cell for each column the row has cells for."""
        tr = self._tr
        refs = _cell_list(tr, 1) if isinstance(tr, CT_Row) else None
        if refs is None:
            return tuple(self._slow_cells())
        out = []
        table = self.table
        for r in refs:
            out.append(out[r ^ _SAME] if r & _SAME else _Cell(wrap(tr._t, r), table))
        return tuple(out)

    def _slow_cells(self):
        for tc in self._tr.tc_lst:
            while tc.vMerge == "continue":
                tc = tc._tc_above
            cell = _Cell(tc, self.table)
            for _ in range(tc.grid_span):
                yield cell

    grid_cols_after = through("_tr", "grid_after", "Columns without a cell at the end.", read_only=True)
    grid_cols_before = through("_tr", "grid_before", "Columns without a cell at the start.", read_only=True)
    height = through("_tr", "trHeight_val", "The height, or None.")
    height_rule = through("_tr", "trHeight_hRule", "A member of `WD_ROW_HEIGHT_RULE`, or None.")

    @property
    def table(self):
        return self._parent.table

    @property
    def _index(self):
        return self._tr.tr_idx


class _Rows(Parented):
    """The rows of a table."""

    def __init__(self, tbl, parent):
        super().__init__(parent)
        self._tbl = tbl

    def __getitem__(self, idx):
        return list(self)[idx]

    def __iter__(self):
        return (_Row(tr, self) for tr in self._tbl.tr_lst)

    def __len__(self):
        return len(self._tbl.tr_lst)

    @property
    def table(self):
        return self._parent.table
