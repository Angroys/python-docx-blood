"""Element classes for content types and relationships."""

from .. import _etree
from .constants import NAMESPACE as NS
from .constants import RELATIONSHIP_TARGET_MODE as RTM

element_class_lookup = _etree.Registry()

nsmap = {"ct": NS.OPC_CONTENT_TYPES, "pr": NS.OPC_RELATIONSHIPS, "r": NS.OFC_RELATIONSHIPS}


def parse_xml(text):
    return _etree.fromstring(text, element_class_lookup)


def qn(tag):
    prefix, local = tag.split(":")
    return "{%s}%s" % (nsmap[prefix], local)


def serialize_part_xml(part_elm):
    """The bytes to store for a part."""
    return _etree.tostring(part_elm, encoding="UTF-8", standalone=True)


def serialize_for_reading(element):
    return _etree.tostring(element, encoding="unicode", pretty_print=True)


def _new(prefix, name, **attrs):
    e = _etree.make_element(element_class_lookup, qn("%s:%s" % (prefix, name)), None, {None: nsmap[prefix]})
    for key, value in attrs.items():
        e.set(key, value)
    return e


def _attr(name, default=None):
    return property(lambda self: self.get(name, default))


class BaseOxmlElement(_etree.ElementBase):
    @property
    def xml(self):
        return serialize_for_reading(self)


class CT_Default(BaseOxmlElement):
    """The content type of an extension."""

    content_type = _attr("ContentType")
    extension = _attr("Extension")

    @staticmethod
    def new(ext, content_type):
        return _new("ct", "Default", Extension=ext, ContentType=content_type)


class CT_Override(BaseOxmlElement):
    """The content type of one part."""

    content_type = _attr("ContentType")
    partname = _attr("PartName")

    @staticmethod
    def new(partname, content_type):
        return _new("ct", "Override", PartName=partname, ContentType=content_type)


class CT_Relationship(BaseOxmlElement):
    rId = _attr("Id")
    reltype = _attr("Type")
    target_ref = _attr("Target")
    target_mode = _attr("TargetMode", RTM.INTERNAL)

    @staticmethod
    def new(rId, reltype, target, target_mode=RTM.INTERNAL):
        e = _new("pr", "Relationship", Id=rId, Type=reltype, Target=target)
        if target_mode == RTM.EXTERNAL:
            e.set("TargetMode", RTM.EXTERNAL)
        return e


class CT_Relationships(BaseOxmlElement):
    def add_rel(self, rId, reltype, target, is_external=False):
        self.append(CT_Relationship.new(rId, reltype, target, RTM.EXTERNAL if is_external else RTM.INTERNAL))

    @staticmethod
    def new():
        return _new("pr", "Relationships")

    @property
    def Relationship_lst(self):
        return self.findall(qn("pr:Relationship"))

    @property
    def xml(self):
        """The bytes to store in the package."""
        return serialize_part_xml(self)


class CT_Types(BaseOxmlElement):
    def add_default(self, ext, content_type):
        self.append(CT_Default.new(ext, content_type))

    def add_override(self, partname, content_type):
        self.append(CT_Override.new(partname, content_type))

    @property
    def defaults(self):
        return self.findall(qn("ct:Default"))

    @property
    def overrides(self):
        return self.findall(qn("ct:Override"))

    @staticmethod
    def new():
        return _new("ct", "Types")


for _tag, _cls in (
    ("ct:Default", CT_Default),
    ("ct:Override", CT_Override),
    ("ct:Types", CT_Types),
    ("pr:Relationship", CT_Relationship),
    ("pr:Relationships", CT_Relationships),
):
    element_class_lookup.register(qn(_tag), _cls)
