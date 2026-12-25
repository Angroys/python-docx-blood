"""The parts of headers and footers."""

from ..opc.constants import CONTENT_TYPE as CT
from ..oxml.parser import parse_xml
from ._template import template
from .story import StoryPart


class FooterPart(StoryPart):
    @classmethod
    def new(cls, package):
        partname = package.next_partname("/word/footer%d.xml")
        return cls(partname, CT.WML_FOOTER, parse_xml(cls._default_footer_xml()), package)

    @classmethod
    def _default_footer_xml(cls):
        return template("default-footer.xml")


class HeaderPart(StoryPart):
    @classmethod
    def new(cls, package):
        partname = package.next_partname("/word/header%d.xml")
        return cls(partname, CT.WML_HEADER, parse_xml(cls._default_header_xml()), package)

    @classmethod
    def _default_header_xml(cls):
        return template("default-header.xml")
