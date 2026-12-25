"""Element classes for comments."""

from .ns import nsdecls
from .parser import parse_xml
from .simpletypes import ST_DateTime, ST_DecimalNumber, ST_String
from .xmlchemy import BaseOxmlElement, OptionalAttribute, RequiredAttribute, ZeroOrMore


class CT_Comments(BaseOxmlElement):
    """`w:comments`."""

    comment = ZeroOrMore("w:comment")

    def add_comment(self):
        """Adds a comment with the paragraph Word starts one with."""
        comment = parse_xml(
            '<w:comment %s w:id="%d" w:author=""><w:p><w:pPr><w:pStyle w:val="CommentText"/></w:pPr><w:r><w:rPr>'
            '<w:rStyle w:val="CommentReference"/></w:rPr><w:annotationRef/></w:r></w:p></w:comment>'
            % (nsdecls("w"), self._next_available_comment_id())
        )
        self.append(comment)
        return comment

    def get_comment_by_id(self, comment_id):
        found = self.xpath("(./w:comment[@w:id='%s'])[1]" % (comment_id,))
        return found[0] if found else None

    def _next_available_comment_id(self):
        used = [int(s) for s in self.xpath("./w:comment/@w:id")]
        following = max(used, default=-1) + 1
        if following < 2**31:
            return following
        # Word takes no larger ids, so use the first gap.
        for expected, actual in enumerate(sorted(used)):
            if expected != actual:
                return expected
        return len(used)


class CT_Comment(BaseOxmlElement):
    """`w:comment`."""

    id = RequiredAttribute("w:id", ST_DecimalNumber)
    author = RequiredAttribute("w:author", ST_String)
    initials = OptionalAttribute("w:initials", ST_String)
    date = OptionalAttribute("w:date", ST_DateTime)
    p = ZeroOrMore("w:p", successors=())
    tbl = ZeroOrMore("w:tbl", successors=())

    @property
    def inner_content_elements(self):
        return self.xpath("./w:p | ./w:tbl")
