"""Enumerations about sections."""

from .base import BaseXmlEnum


class WD_HEADER_FOOTER_INDEX(BaseXmlEnum):
    PRIMARY = (1, "default", "Header for odd pages or all if no even header.")
    FIRST_PAGE = (2, "first", "Header for first page of section.")
    EVEN_PAGE = (3, "even", "Header for even pages of recto/verso section.")


WD_HEADER_FOOTER = WD_HEADER_FOOTER_INDEX


class WD_ORIENTATION(BaseXmlEnum):
    PORTRAIT = (0, "portrait", "Portrait orientation.")
    LANDSCAPE = (1, "landscape", "Landscape orientation.")


WD_ORIENT = WD_ORIENTATION


class WD_SECTION_START(BaseXmlEnum):
    CONTINUOUS = (0, "continuous", "Continuous section break.")
    NEW_COLUMN = (1, "nextColumn", "New column section break.")
    NEW_PAGE = (2, "nextPage", "New page section break.")
    EVEN_PAGE = (3, "evenPage", "Even pages section break.")
    ODD_PAGE = (4, "oddPage", "Section begins on next odd page.")


WD_SECTION = WD_SECTION_START
