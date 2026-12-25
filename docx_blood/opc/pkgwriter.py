"""Writing a package."""

from .constants import CONTENT_TYPE as CT
from .oxml import CT_Types, serialize_part_xml
from .packuri import CONTENT_TYPES_URI, PACKAGE_URI
from .phys_pkg import PhysPkgWriter
from .shared import CaseInsensitiveDict
from .spec import default_content_types


class PackageWriter:
    """Writes content types, relationships and parts to a zip file."""

    @staticmethod
    def write(pkg_file, pkg_rels, parts):
        phys_writer = PhysPkgWriter(pkg_file)
        PackageWriter._write_content_types_stream(phys_writer, parts)
        PackageWriter._write_pkg_rels(phys_writer, pkg_rels)
        PackageWriter._write_parts(phys_writer, parts)
        phys_writer.close()

    @staticmethod
    def _write_content_types_stream(phys_writer, parts):
        phys_writer.write(CONTENT_TYPES_URI, _ContentTypesItem.from_parts(parts).blob)

    @staticmethod
    def _write_pkg_rels(phys_writer, pkg_rels):
        phys_writer.write(PACKAGE_URI.rels_uri, pkg_rels.xml)

    @staticmethod
    def _write_parts(phys_writer, parts):
        for part in parts:
            phys_writer.write(part.partname, part.blob)
            if len(part.rels):
                phys_writer.write(part.partname.rels_uri, part.rels.xml)


class _ContentTypesItem:
    """The part that says what the other parts are."""

    def __init__(self):
        self._defaults = CaseInsensitiveDict()
        self._overrides = {}

    @property
    def blob(self):
        return serialize_part_xml(self._element)

    @classmethod
    def from_parts(cls, parts):
        item = cls()
        item._defaults["rels"] = CT.OPC_RELATIONSHIPS
        item._defaults["xml"] = CT.XML
        for part in parts:
            item._add_content_type(part.partname, part.content_type)
        return item

    def _add_content_type(self, partname, content_type):
        ext = partname.ext
        if (ext.lower(), content_type) in default_content_types:
            self._defaults[ext] = content_type
        else:
            self._overrides[partname] = content_type

    @property
    def _element(self):
        types = CT_Types.new()
        for ext in sorted(self._defaults):
            types.add_default(ext, self._defaults[ext])
        for partname in sorted(self._overrides):
            types.add_override(partname, self._overrides[partname])
        return types
