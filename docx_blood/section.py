"""Sections, headers and footers."""

from collections.abc import Sequence

from ._proxy import through
from .blkcntnr import BlockItemContainer
from .enum.section import WD_HEADER_FOOTER
from .oxml.text.paragraph import CT_P
from .shared import lazyproperty
from .table import Table
from .text.paragraph import Paragraph


class Section:
    """A part of the document with its own page settings, headers and footers."""

    def __init__(self, sectPr, document_part):
        self._sectPr = sectPr
        self._document_part = document_part

    bottom_margin = through("_sectPr", "bottom_margin", "The bottom margin.")
    left_margin = through("_sectPr", "left_margin", "The left margin.")
    right_margin = through("_sectPr", "right_margin", "The right margin.")
    top_margin = through("_sectPr", "top_margin", "The top margin.")
    gutter = through("_sectPr", "gutter", "Extra room for binding.")
    footer_distance = through("_sectPr", "footer", "From the bottom of the page to the footer.")
    header_distance = through("_sectPr", "header", "From the top of the page to the header.")
    orientation = through("_sectPr", "orientation", "A member of `WD_ORIENTATION`; the size does not change with it.")
    page_height = through("_sectPr", "page_height", "The height of the page.")
    page_width = through("_sectPr", "page_width", "The width of the page.")
    start_type = through("_sectPr", "start_type", "A member of `WD_SECTION_START`.")
    different_first_page_header_footer = through(
        "_sectPr", "titlePg_val", "Whether the first page has a header and footer of its own."
    )

    @property
    def even_page_footer(self):
        return _Footer(self._sectPr, self._document_part, WD_HEADER_FOOTER.EVEN_PAGE)

    @property
    def even_page_header(self):
        return _Header(self._sectPr, self._document_part, WD_HEADER_FOOTER.EVEN_PAGE)

    @property
    def first_page_footer(self):
        return _Footer(self._sectPr, self._document_part, WD_HEADER_FOOTER.FIRST_PAGE)

    @property
    def first_page_header(self):
        return _Header(self._sectPr, self._document_part, WD_HEADER_FOOTER.FIRST_PAGE)

    @lazyproperty
    def footer(self):
        """The footer of all pages, or of odd pages if even pages have their own."""
        return _Footer(self._sectPr, self._document_part, WD_HEADER_FOOTER.PRIMARY)

    @lazyproperty
    def header(self):
        """The header of all pages, or of odd pages if even pages have their own."""
        return _Header(self._sectPr, self._document_part, WD_HEADER_FOOTER.PRIMARY)

    def iter_inner_content(self):
        """The paragraphs and tables of the section."""
        for e in self._sectPr.iter_inner_content():
            yield Paragraph(e, self) if isinstance(e, CT_P) else Table(e, self)

    @property
    def part(self):
        return self._document_part


class Sections(Sequence):
    """The sections of a document."""

    def __init__(self, document_elm, document_part):
        self._document_elm = document_elm
        self._document_part = document_part

    def __getitem__(self, key):
        found = self._document_elm.sectPr_lst[key]
        if isinstance(key, slice):
            return [Section(e, self._document_part) for e in found]
        return Section(found, self._document_part)

    def __iter__(self):
        for e in self._document_elm.sectPr_lst:
            yield Section(e, self._document_part)

    def __len__(self):
        return len(self._document_elm.sectPr_lst)


class _BaseHeaderFooter(BlockItemContainer):
    """A header or footer. A section without its own uses that of the section before; the first gets one as soon as
    something is read or written."""

    def __init__(self, sectPr, document_part, header_footer_index):
        self._sectPr = sectPr
        self._document_part = document_part
        self._hdrftr_index = header_footer_index

    @property
    def is_linked_to_previous(self):
        """Whether the section uses the one of the section before."""
        return not self._has_definition

    @is_linked_to_previous.setter
    def is_linked_to_previous(self, value):
        linked = bool(value)
        if linked == self.is_linked_to_previous:
            return
        if linked:
            self._drop_definition()
        else:
            self._add_definition()

    @property
    def part(self):
        return self._get_or_add_definition()

    def _add_definition(self):
        raise NotImplementedError("must be implemented by each subclass")

    @property
    def _definition(self):
        raise NotImplementedError("must be implemented by each subclass")

    def _drop_definition(self):
        raise NotImplementedError("must be implemented by each subclass")

    @property
    def _element(self):
        return self._get_or_add_definition().element

    def _get_or_add_definition(self):
        if self._has_definition:
            return self._definition
        before = self._prior_headerfooter
        return before._get_or_add_definition() if before else self._add_definition()

    @property
    def _has_definition(self):
        raise NotImplementedError("must be implemented by each subclass")

    @property
    def _prior_headerfooter(self):
        raise NotImplementedError("must be implemented by each subclass")


class _Footer(_BaseHeaderFooter):
    def _add_definition(self):
        part, rId = self._document_part.add_footer_part()
        self._sectPr.add_footerReference(self._hdrftr_index, rId)
        return part

    @property
    def _definition(self):
        reference = self._sectPr.get_footerReference(self._hdrftr_index)
        assert reference is not None
        return self._document_part.footer_part(reference.rId)

    def _drop_definition(self):
        self._document_part.drop_rel(self._sectPr.remove_footerReference(self._hdrftr_index))

    @property
    def _has_definition(self):
        return self._sectPr.get_footerReference(self._hdrftr_index) is not None

    @property
    def _prior_headerfooter(self):
        before = self._sectPr.preceding_sectPr
        return None if before is None else _Footer(before, self._document_part, self._hdrftr_index)


class _Header(_BaseHeaderFooter):
    def _add_definition(self):
        part, rId = self._document_part.add_header_part()
        self._sectPr.add_headerReference(self._hdrftr_index, rId)
        return part

    @property
    def _definition(self):
        reference = self._sectPr.get_headerReference(self._hdrftr_index)
        assert reference is not None
        return self._document_part.header_part(reference.rId)

    def _drop_definition(self):
        self._document_part.drop_header_part(self._sectPr.remove_headerReference(self._hdrftr_index))

    @property
    def _has_definition(self):
        return self._sectPr.get_headerReference(self._hdrftr_index) is not None

    @property
    def _prior_headerfooter(self):
        before = self._sectPr.preceding_sectPr
        return None if before is None else _Header(before, self._document_part, self._hdrftr_index)
