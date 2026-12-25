"""The part with the core properties."""

import datetime as dt

from ...oxml.coreprops import CT_CoreProperties
from ..constants import CONTENT_TYPE as CT
from ..coreprops import CoreProperties
from ..packuri import PackURI
from ..part import XmlPart


class CorePropertiesPart(XmlPart):
    """`/docProps/core.xml`."""

    @classmethod
    def default(cls, package):
        """A part for a document that has none."""
        part = cls._new(package)
        props = part.core_properties
        props.title = "Word Document"
        props.last_modified_by = "python-docx"
        props.revision = 1
        props.modified = dt.datetime.now(dt.timezone.utc)
        return part

    @property
    def core_properties(self):
        return CoreProperties(self.element)

    @classmethod
    def _new(cls, package):
        return CorePropertiesPart(
            PackURI("/docProps/core.xml"), CT.OPC_CORE_PROPERTIES, CT_CoreProperties.new(), package
        )
