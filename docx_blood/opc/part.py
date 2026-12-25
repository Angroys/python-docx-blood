"""Parts of a package."""

from ..oxml.parser import parse_xml
from ..shared import lazyproperty
from .oxml import serialize_part_xml
from .packuri import PackURI
from .rel import Relationships
from .shared import cls_method_fn


class Part:
    """A part with contents this package does not look into."""

    def __init__(self, partname, content_type, blob=None, package=None):
        self._partname = partname
        self._content_type = content_type
        self._blob = blob
        self._package = package

    def after_unmarshal(self):
        """Called when all parts and relationships are loaded."""

    def before_marshal(self):
        """Called before the package is written."""

    @property
    def blob(self):
        return self._blob or b""

    @property
    def content_type(self):
        return self._content_type

    def drop_rel(self, rId):
        """Removes a relationship unless the part still refers to it in more than one place."""
        if self._rel_ref_count(rId) < 2:
            del self.rels[rId]

    @classmethod
    def load(cls, partname, content_type, blob, package):
        return cls(partname, content_type, blob, package)

    def load_rel(self, reltype, target, rId, is_external=False):
        return self.rels.add_relationship(reltype, target, rId, is_external)

    @property
    def package(self):
        return self._package

    @property
    def partname(self):
        return self._partname

    @partname.setter
    def partname(self, partname):
        if not isinstance(partname, PackURI):
            raise TypeError("partname must be instance of PackURI, got '%s'" % type(partname).__name__)
        self._partname = partname

    def part_related_by(self, reltype):
        return self.rels.part_with_reltype(reltype)

    def relate_to(self, target, reltype, is_external=False):
        """The id of the relationship to a part or an address, which is added if it is new."""
        if is_external:
            return self.rels.get_or_add_ext_rel(reltype, target)
        return self.rels.get_or_add(reltype, target).rId

    @property
    def related_parts(self):
        return self.rels.related_parts

    @lazyproperty
    def rels(self):
        self._rels = Relationships(self._partname.baseURI)
        return self._rels

    def target_ref(self, rId):
        return self.rels[rId].target_ref

    def _rel_ref_count(self, rId):
        return 0


class PartFactory:
    """Makes the part object for a content type."""

    part_class_selector = None
    part_type_for = {}
    default_part_type = Part

    def __new__(cls, partname, content_type, reltype, blob, package):
        kind = None
        if cls.part_class_selector is not None:
            kind = cls_method_fn(cls, "part_class_selector")(content_type, reltype)
        if kind is None:
            kind = cls._part_cls_for(content_type)
        return kind.load(partname, content_type, blob, package)

    @classmethod
    def _part_cls_for(cls, content_type):
        return cls.part_type_for[content_type] if content_type in cls.part_type_for else cls.default_part_type


class XmlPart(Part):
    """A part with XML that can be changed."""

    def __init__(self, partname, content_type, element, package):
        super().__init__(partname, content_type, package=package)
        self._element = element

    @property
    def blob(self):
        return serialize_part_xml(self._element)

    @property
    def element(self):
        return self._element

    @classmethod
    def load(cls, partname, content_type, blob, package):
        return cls(partname, content_type, parse_xml(blob), package)

    @property
    def part(self):
        return self

    def _rel_ref_count(self, rId):
        return sum(1 for found in self._element.xpath("//@r:id") if found == rId)
