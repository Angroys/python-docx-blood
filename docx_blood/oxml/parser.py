"""Parsing, and which class stands for which element."""

from .. import _etree
from .ns import NamespacePrefixedTag, nsmap


element_class_lookup = _etree.Registry()


class _Parser:
    """Stands in for the lxml parser: it drops blank text between elements and keeps entity references."""

    def makeelement(self, tag, attrib=None, nsmap=None, **extra):
        return _etree.make_element(element_class_lookup, tag, attrib, nsmap, extra)


oxml_parser = _Parser()


def parse_xml(xml):
    """The root element of `xml`, which is text or bytes."""
    return _etree.fromstring(xml, element_class_lookup)


def register_element_cls(tag, cls):
    """Makes `cls` the class of elements named `tag`, such as `w:p`."""
    prefix, local = tag.split(":")
    element_class_lookup.register("{%s}%s" % (nsmap[prefix], local), cls)


def OxmlElement(nsptag_str, attrs=None, nsdecls=None):
    """A new, loose element. `attrs` has `{uri}name` keys; `nsdecls` maps prefixes to declare."""
    tag = NamespacePrefixedTag(nsptag_str)
    return oxml_parser.makeelement(tag.clark_name, attrib=attrs, nsmap=tag.nsmap if nsdecls is None else nsdecls)
