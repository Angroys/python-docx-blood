"""Page breaks that Word noted when it last laid out the document."""

from ..shared import Parented


class RenderedPageBreak(Parented):
    """The place where a page ended. It can give the parts of its paragraph on either side."""

    def __init__(self, lastRenderedPageBreak, parent):
        super().__init__(parent)
        self._element = self._lastRenderedPageBreak = lastRenderedPageBreak

    @property
    def preceding_paragraph_fragment(self):
        """A paragraph with what comes before the break, or None if that is nothing."""
        from .paragraph import Paragraph

        e = self._lastRenderedPageBreak
        return None if e.precedes_all_content else Paragraph(e.preceding_fragment_p, self._parent)

    @property
    def following_paragraph_fragment(self):
        """A paragraph with what comes after the break, or None if that is nothing."""
        from .paragraph import Paragraph

        e = self._lastRenderedPageBreak
        return None if e.follows_all_content else Paragraph(e.following_fragment_p, self._parent)
