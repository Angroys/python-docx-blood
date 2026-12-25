"""Tab stops."""

from .._proxy import through
from ..enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from ..shared import ElementProxy


class TabStops(ElementProxy):
    """The tab stops of a paragraph or a style, by place."""

    def __init__(self, element):
        super().__init__(element, None)
        self._pPr = element

    def __delitem__(self, idx):
        tabs = self._pPr.tabs
        try:
            tabs.remove(tabs[idx])
        except (AttributeError, IndexError):
            raise IndexError("tab index out of range")
        except TypeError:
            if tabs is not None:
                raise
            raise IndexError("tab index out of range")
        if len(tabs) == 0:
            self._pPr.remove(tabs)

    def __getitem__(self, idx):
        tabs = self._pPr.tabs
        if tabs is None:
            raise IndexError("TabStops object is empty")
        return TabStop(tabs.tab_lst[idx])

    def __iter__(self):
        tabs = self._pPr.tabs
        if tabs is not None:
            for tab in tabs.tab_lst:
                yield TabStop(tab)

    def __len__(self):
        tabs = self._pPr.tabs
        return 0 if tabs is None else len(tabs.tab_lst)

    def add_tab_stop(self, position, alignment=WD_TAB_ALIGNMENT.LEFT, leader=WD_TAB_LEADER.SPACES):
        return TabStop(self._pPr.get_or_add_tabs().insert_tab_in_order(position, alignment, leader))

    def clear_all(self):
        self._pPr._remove_tabs()


class TabStop(ElementProxy):
    """A tab stop."""

    def __init__(self, element):
        super().__init__(element, None)
        self._tab = element

    alignment = through("_tab", "val", "A member of `WD_TAB_ALIGNMENT`.")
    leader = through("_tab", "leader", "A member of `WD_TAB_LEADER`, what fills the space.")

    @property
    def position(self):
        """How far from the left edge of the text the stop is."""
        return self._tab.pos

    @position.setter
    def position(self, value):
        old = self._tab
        tabs = old.getparent()
        self._tab = tabs.insert_tab_in_order(value, old.val, old.leader)
        tabs.remove(old)
