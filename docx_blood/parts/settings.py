"""The part with the document settings."""

from ..opc.constants import CONTENT_TYPE as CT
from ..opc.packuri import PackURI
from ..opc.part import XmlPart
from ..oxml.parser import parse_xml
from ..settings import Settings
from ._template import template


class SettingsPart(XmlPart):
    def __init__(self, partname, content_type, element, package):
        super().__init__(partname, content_type, element, package)
        self._settings = element

    @classmethod
    def default(cls, package):
        return cls(PackURI("/word/settings.xml"), CT.WML_SETTINGS, parse_xml(cls._default_settings_xml()), package)

    @property
    def settings(self):
        return Settings(self._settings)

    @classmethod
    def _default_settings_xml(cls):
        return template("default-settings.xml")
