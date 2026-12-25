"""The part with the styles."""

from ..opc.constants import CONTENT_TYPE as CT
from ..opc.packuri import PackURI
from ..opc.part import XmlPart
from ..oxml.parser import parse_xml
from ..styles.styles import Styles
from ._template import template


class StylesPart(XmlPart):
    @classmethod
    def default(cls, package):
        return cls(PackURI("/word/styles.xml"), CT.WML_STYLES, parse_xml(cls._default_styles_xml()), package)

    @property
    def styles(self):
        return Styles(self.element)

    @classmethod
    def _default_styles_xml(cls):
        return template("default-styles.xml")
