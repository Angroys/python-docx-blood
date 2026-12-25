"""The element class of a page break that Word noted when it last laid out the document."""

import copy

from ...shared import lazyproperty
from ..xmlchemy import BaseOxmlElement

_CONTENT = " | ".join("self::w:%s" % t for t in ("br", "cr", "drawing", "noBreakHyphen", "ptab", "t", "tab"))


class CT_LastRenderedPageBreak(BaseOxmlElement):
    """`w:lastRenderedPageBreak`. It can split its paragraph in two."""

    @property
    def following_fragment_p(self):
        """A copy of the paragraph with only what comes after the break."""
        self._check_first()
        return self._following

    @property
    def preceding_fragment_p(self):
        """A copy of the paragraph with only what comes before the break."""
        self._check_first()
        return self._preceding

    @property
    def follows_all_content(self):
        return not self._is_in_hyperlink and bool(
            self._enclosing_p.xpath(
                "(./w:r)[last()]/w:lastRenderedPageBreak[not(following-sibling::*[%s])]" % _CONTENT
            )
        )

    @property
    def precedes_all_content(self):
        return not self._is_in_hyperlink and bool(
            self._enclosing_p.xpath("./w:r[1]/w:lastRenderedPageBreak[not(preceding-sibling::*[%s])]" % _CONTENT)
        )

    @property
    def _enclosing_p(self):
        return self.xpath("./ancestor::w:p[1]")[0]

    @lazyproperty
    def _is_in_hyperlink(self):
        return bool(self.xpath("./parent::w:r/parent::w:hyperlink"))

    def _first_lrpb_in_p(self, p):
        found = p.lastRenderedPageBreaks
        if not found:
            raise ValueError("no rendered page-breaks in paragraph element")
        return found[0]

    def _check_first(self):
        if self != self._first_lrpb_in_p(self._enclosing_p):
            raise ValueError("only defined on first rendered page-break in paragraph")

    # The copies are made once for as long as the element object lives, as in the original.
    @lazyproperty
    def _following(self):
        return self._fragment("preceding")

    @lazyproperty
    def _preceding(self):
        return self._fragment("following")

    def _fragment(self, side):
        """A copy of the paragraph without what is on one side of the break. A hyperlink stays whole, on the first
        page."""
        p = copy.deepcopy(self._enclosing_p)
        lrpb = self._first_lrpb_in_p(p)
        r = lrpb.getparent()
        outer = r.getparent() if self._is_in_hyperlink else r
        for e in outer.xpath("./%s-sibling::*[not(self::w:pPr)]" % side):
            p.remove(e)
        if self._is_in_hyperlink:
            if side == "preceding":
                p.remove(outer)
            else:
                r.remove(lrpb)
            return p
        for e in lrpb.xpath("./%s-sibling::*[not(self::w:rPr)]" % side):
            r.remove(e)
        r.remove(lrpb)
        return p
