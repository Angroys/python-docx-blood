"""The part with the comments."""

from ..comments import Comments
from ..opc.constants import CONTENT_TYPE as CT
from ..opc.packuri import PackURI
from ..oxml.parser import parse_xml
from ._template import template
from .story import StoryPart


class CommentsPart(StoryPart):
    def __init__(self, partname, content_type, element, package):
        super().__init__(partname, content_type, element, package)
        self._comments = element

    @property
    def comments(self):
        return Comments(self._comments, self)

    @classmethod
    def default(cls, package):
        return cls(PackURI("/word/comments.xml"), CT.WML_COMMENTS, parse_xml(cls._default_comments_xml()), package)

    @classmethod
    def _default_comments_xml(cls):
        return template("default-comments.xml")
