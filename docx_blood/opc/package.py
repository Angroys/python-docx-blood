"""The package as a whole."""

from ..shared import lazyproperty
from .constants import RELATIONSHIP_TYPE as RT
from .packuri import PACKAGE_URI, PackURI
from .part import PartFactory
from .parts.coreprops import CorePropertiesPart
from .pkgreader import PackageReader
from .pkgwriter import PackageWriter
from .rel import Relationships


class OpcPackage:
    """Parts and the relationships that lead to them."""

    def after_unmarshal(self):
        """Called when the package is loaded."""

    @property
    def core_properties(self):
        return self._core_properties_part.core_properties

    def iter_rels(self):
        """Every relationship, following each part once."""

        def walk(source, visited):
            for rel in source.rels.values():
                yield rel
                if rel.is_external or rel.target_part in visited:
                    continue
                visited.append(rel.target_part)
                yield from walk(rel.target_part, visited)

        return walk(self, [])

    def iter_parts(self):
        """Every part once."""

        def walk(source, visited):
            for rel in source.rels.values():
                if rel.is_external or rel.target_part in visited:
                    continue
                part = rel.target_part
                visited.append(part)
                yield part
                yield from walk(part, visited)

        return walk(self, [])

    def load_rel(self, reltype, target, rId, is_external=False):
        return self.rels.add_relationship(reltype, target, rId, is_external)

    @property
    def main_document_part(self):
        return self.part_related_by(RT.OFFICE_DOCUMENT)

    def next_partname(self, template):
        """The first free name for a template such as `/word/header%d.xml`."""
        taken = {part.partname for part in self.iter_parts()}
        n = 1
        while template % n in taken:
            n += 1
        return PackURI(template % n)

    @classmethod
    def open(cls, pkg_file):
        pkg_reader = PackageReader.from_file(pkg_file)
        package = cls()
        Unmarshaller.unmarshal(pkg_reader, package, PartFactory)
        return package

    def part_related_by(self, reltype):
        return self.rels.part_with_reltype(reltype)

    @property
    def parts(self):
        return list(self.iter_parts())

    def relate_to(self, part, reltype):
        return self.rels.get_or_add(reltype, part).rId

    @lazyproperty
    def rels(self):
        return Relationships(PACKAGE_URI.baseURI)

    def save(self, pkg_file):
        for part in self.parts:
            part.before_marshal()
        PackageWriter.write(pkg_file, self.rels, self.parts)

    @property
    def _core_properties_part(self):
        try:
            return self.part_related_by(RT.CORE_PROPERTIES)
        except KeyError:
            part = CorePropertiesPart.default(self)
            self.relate_to(part, RT.CORE_PROPERTIES)
            return part


class Unmarshaller:
    """Makes parts and relationships of what the reader found."""

    @staticmethod
    def unmarshal(pkg_reader, package, part_factory):
        parts = Unmarshaller._unmarshal_parts(pkg_reader, package, part_factory)
        Unmarshaller._unmarshal_relationships(pkg_reader, package, parts)
        for part in parts.values():
            part.after_unmarshal()
        package.after_unmarshal()

    @staticmethod
    def _unmarshal_parts(pkg_reader, package, part_factory):
        return {
            partname: part_factory(partname, content_type, reltype, blob, package)
            for partname, content_type, reltype, blob in pkg_reader.iter_sparts()
        }

    @staticmethod
    def _unmarshal_relationships(pkg_reader, package, parts):
        for source_uri, srel in pkg_reader.iter_srels():
            source = package if source_uri == "/" else parts[source_uri]
            target = srel.target_ref if srel.is_external else parts[srel.target_partname]
            source.load_rel(srel.reltype, target, srel.rId, srel.is_external)
