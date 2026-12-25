"""Reading the parts and relationships of a package."""

from .constants import RELATIONSHIP_TARGET_MODE as RTM
from .oxml import parse_xml
from .packuri import PACKAGE_URI, PackURI
from .phys_pkg import PhysPkgReader
from .shared import CaseInsensitiveDict


class PackageReader:
    """What is in a package, before parts are made of it."""

    def __init__(self, content_types, pkg_srels, sparts):
        self._pkg_srels = pkg_srels
        self._sparts = sparts

    @staticmethod
    def from_file(pkg_file):
        phys_reader = PhysPkgReader(pkg_file)
        content_types = _ContentTypeMap.from_xml(phys_reader.content_types_xml)
        pkg_srels = PackageReader._srels_for(phys_reader, PACKAGE_URI)
        sparts = PackageReader._load_serialized_parts(phys_reader, pkg_srels, content_types)
        phys_reader.close()
        return PackageReader(content_types, pkg_srels, sparts)

    def iter_sparts(self):
        for s in self._sparts:
            yield s.partname, s.content_type, s.reltype, s.blob

    def iter_srels(self):
        """Every relationship with the name of the part it starts from."""
        for srel in self._pkg_srels:
            yield PACKAGE_URI, srel
        for spart in self._sparts:
            for srel in spart.srels:
                yield spart.partname, srel

    @staticmethod
    def _load_serialized_parts(phys_reader, pkg_srels, content_types):
        return tuple(
            _SerializedPart(partname, content_types[partname], reltype, blob, srels)
            for partname, blob, reltype, srels in PackageReader._walk_phys_parts(phys_reader, pkg_srels)
        )

    @staticmethod
    def _srels_for(phys_reader, source_uri):
        return _SerializedRelationships.load_from_xml(source_uri.baseURI, phys_reader.rels_xml_for(source_uri))

    @staticmethod
    def _walk_phys_parts(phys_reader, srels, visited_partnames=None):
        """The parts that can be reached, each once, deepest relationships first."""
        seen = [] if visited_partnames is None else visited_partnames
        for srel in srels:
            if srel.is_external or srel.target_partname in seen:
                continue
            partname = srel.target_partname
            seen.append(partname)
            part_srels = PackageReader._srels_for(phys_reader, partname)
            yield partname, phys_reader.blob_for(partname), srel.reltype, part_srels
            yield from PackageReader._walk_phys_parts(phys_reader, part_srels, seen)


class _ContentTypeMap:
    """The content type of each part."""

    def __init__(self):
        self._overrides = CaseInsensitiveDict()
        self._defaults = CaseInsensitiveDict()

    def __getitem__(self, partname):
        if not isinstance(partname, PackURI):
            raise KeyError("_ContentTypeMap key must be <type 'PackURI'>, got %s" % type(partname))
        if partname in self._overrides:
            return self._overrides[partname]
        if partname.ext in self._defaults:
            return self._defaults[partname.ext]
        raise KeyError("no content type for partname '%s' in [Content_Types].xml" % partname)

    @staticmethod
    def from_xml(content_types_xml):
        types = parse_xml(content_types_xml)
        m = _ContentTypeMap()
        for o in types.overrides:
            m._add_override(o.partname, o.content_type)
        for d in types.defaults:
            m._add_default(d.extension, d.content_type)
        return m

    def _add_default(self, extension, content_type):
        self._defaults[extension] = content_type

    def _add_override(self, partname, content_type):
        self._overrides[partname] = content_type


class _SerializedPart:
    """A part as it is in the package."""

    def __init__(self, partname, content_type, reltype, blob, srels):
        self._partname = partname
        self._content_type = content_type
        self._reltype = reltype
        self._blob = blob
        self._srels = srels

    partname = property(lambda self: self._partname)
    content_type = property(lambda self: self._content_type)
    blob = property(lambda self: self._blob)
    reltype = property(lambda self: self._reltype)
    srels = property(lambda self: self._srels)


class _SerializedRelationship:
    """A relationship as it is in the package."""

    def __init__(self, baseURI, rel_elm):
        self._baseURI = baseURI
        self._rId = rel_elm.rId
        self._reltype = rel_elm.reltype
        self._target_mode = rel_elm.target_mode
        self._target_ref = rel_elm.target_ref

    rId = property(lambda self: self._rId)
    reltype = property(lambda self: self._reltype)
    target_mode = property(lambda self: self._target_mode)
    target_ref = property(lambda self: self._target_ref)
    is_external = property(lambda self: self._target_mode == RTM.EXTERNAL)

    @property
    def target_partname(self):
        if self.is_external:
            raise ValueError(
                'target_partname attribute on Relationship is undefined where TargetMode == "External"'
            )
        if not hasattr(self, "_target_partname"):
            self._target_partname = PackURI.from_rel_ref(self._baseURI, self.target_ref)
        return self._target_partname


class _SerializedRelationships:
    """The relationships from one part."""

    def __init__(self):
        self._srels = []

    def __iter__(self):
        return iter(self._srels)

    @staticmethod
    def load_from_xml(baseURI, rels_item_xml):
        srels = _SerializedRelationships()
        if rels_item_xml is not None:
            for e in parse_xml(rels_item_xml).Relationship_lst:
                srels._srels.append(_SerializedRelationship(baseURI, e))
        return srels
