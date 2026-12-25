"""Declares children and attributes of element classes, which become properties and methods."""

import re

from .. import _native as N
from .._etree import _NOT_XML, ElementBase, _xpath, tostring, wrap, wrap_all
from .._native import A
from .exceptions import InvalidXmlError
from .ns import NamespacePrefixedTag, qn
from .parser import OxmlElement


def serialize_for_reading(element):
    """The indented XML of an element."""
    return XmlString(tostring(element, encoding="unicode", pretty_print=True))


class XmlString(str):
    """XML that equals other XML if only the order of attributes differs."""

    _xml_elm_line_patt = re.compile(r"( *</?[\w:]+)(.*?)(/?>)([^<]*</[\w:]+>)?$")

    def __eq__(self, other):
        if not isinstance(other, str):
            return False
        a, b = self.splitlines(), other.splitlines()
        return len(a) == len(b) and all(self._key(x) == self._key(y) for x, y in zip(a, b))

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = None

    @classmethod
    def _parse_line(cls, line):
        m = cls._xml_elm_line_patt.match(line)
        return m.groups() if m else ("", "", "", "")

    @classmethod
    def _key(cls, line):
        front, attrs, close, text = cls._parse_line(line)
        return front, sorted(attrs.split()), close, text


# How a value at the end of a path of children is read and written. The path is `w:pPr/w:jc`; an empty path is the
# element itself.


def get_value(e, path, attr, kind, name=None):
    """The value of a required attribute, or None without its element."""
    v = N.get(A, e._t.h, e._i, path, len(path), attr, len(attr))
    if v is None:
        return None
    if v == b"":
        x = wrap(e._t, N.walk(e._t.h, e._i, path, len(path), 0))
        raise InvalidXmlError("required '%s' attribute not present on element %s" % (attr.decode(), x.tag))
    return kind.from_xml(v)


def get_optional(e, path, attr, kind, default=None, missing=None):
    """The value of an attribute, `default` without the attribute and `missing` without its element."""
    v = N.get(A, e._t.h, e._i, path, len(path), attr, len(attr))
    if v is None:
        return missing
    return default if v == b"" else kind.from_xml(v)


def ensure(e, path):
    N.walk(e._t.h, e._i, path, len(path), 1)


def exists(e, path):
    return N.walk(e._t.h, e._i, path, len(path), 0) != 0


def _write(e, path, attr, text):
    try:
        v = text.encode("utf-8")
    except UnicodeEncodeError:
        ensure(e, path)
        raise
    if N.set(e._t.h, e._i, path, len(path), attr, len(attr), v, len(v)) != 1:
        ensure(e, path)
        raise ValueError(_NOT_XML)


def set_value(e, path, attr, kind, value):
    """Writes a required attribute and adds the elements on the way to it."""
    try:
        text = kind.to_xml(value)
        if text is None:
            raise ValueError("cannot assign %s to this required attribute" % (value,))
    except Exception:
        # The original has added the element by the time it looks at the value.
        ensure(e, path)
        raise
    _write(e, path, attr, text)


def set_optional(e, path, attr, kind, value, default=None):
    """As `set_value`, but None and the default take the attribute away."""
    if not (value is None or value == default):
        try:
            text = kind.to_xml(value)
        except Exception:
            ensure(e, path)
            raise
        if text is not None:
            _write(e, path, attr, text)
            return
    ensure(e, path)
    N.delete(e._t.h, e._i, path, len(path), attr, len(attr))


def drop(e, path, child):
    """Removes the children named `child` of the element at `path`, which is added if it is missing."""
    r = N.walk(e._t.h, e._i, path, len(path), 1)
    N.drop(e._t.h, r & 0xFFFFFFFF, child, len(child))


def value_property(path, attr, kind, doc=None, optional=False, default=None, missing=None, fresh=False, keep=False):
    """A property for the attribute of a grandchild.

    None removes the element, or with `keep` only the attribute if the element is there. `fresh` replaces the
    element on every assignment.
    """
    whole = path.encode()
    parent, _, child = whole.rpartition(b"/")
    attr = attr.encode()

    if optional:

        def getter(self):
            return get_optional(self, whole, attr, kind, default, missing)

    else:

        def getter(self):
            return get_value(self, whole, attr, kind)

    def setter(self, value):
        if value is None and keep:
            if exists(self, whole):
                N.delete(self._t.h, self._i, whole, len(whole), attr, len(attr))
            return
        if value is None or fresh:
            drop(self, parent, child)
            if value is None:
                return
        if optional:
            set_optional(self, whole, attr, kind, value, default)
        else:
            set_value(self, whole, attr, kind, value)

    return property(getter, setter, None, doc)


class MetaOxmlElement(type):
    """Turns the declarations in a class body into members."""

    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)
        for key, value in list(namespace.items()):
            if isinstance(value, (BaseAttribute, _BaseChildElement)) and not isinstance(value, Choice):
                value.populate_class_members(cls, key)


class BaseAttribute:
    def __init__(self, attr_name, simple_type):
        self._attr_name = attr_name
        self._simple_type = simple_type

    def populate_class_members(self, element_cls, prop_name):
        self._name = (qn(self._attr_name) if ":" in self._attr_name else self._attr_name).encode("utf-8")
        setattr(element_cls, prop_name, self._property())


class OptionalAttribute(BaseAttribute):
    """An attribute that may be missing. Assigning None or the default removes it."""

    def __init__(self, attr_name, simple_type, default=None):
        super().__init__(attr_name, simple_type)
        self._default = default

    def _property(self):
        name, kind, default = self._name, self._simple_type, self._default

        def getter(obj):
            v = N.get(A, obj._t.h, obj._i, b"", 0, name, len(name))
            return default if v is None else kind.from_xml(v)

        def setter(obj, value):
            set_optional(obj, b"", name, kind, value, default)

        return property(
            getter,
            setter,
            None,
            "%s type-converted value of ``%s`` attribute, or |None| (or specified default value) if not present."
            " Assigning the default value causes the attribute to be removed from the element."
            % (kind.__name__, self._attr_name),
        )


class RequiredAttribute(BaseAttribute):
    """An attribute that has to be there."""

    def _property(self):
        name, kind, attr_name = self._name, self._simple_type, self._attr_name

        def getter(obj):
            v = N.get(A, obj._t.h, obj._i, b"", 0, name, len(name))
            if v is None:
                raise InvalidXmlError("required '%s' attribute not present on element %s" % (attr_name, obj.tag))
            return kind.from_xml(v)

        def setter(obj, value):
            set_value(obj, b"", name, kind, value)

        return property(
            getter, setter, None, "%s type-converted value of ``%s`` attribute." % (kind.__name__, attr_name)
        )


class _BaseChildElement:
    """A kind of child. `successors` are the tags it goes before; None means the order Blood knows."""

    def __init__(self, nsptagname, successors=()):
        self._nsptagname = nsptagname
        self._successors = successors

    def populate_class_members(self, element_cls, prop_name):
        self._element_cls = element_cls
        self._prop_name = prop_name

    def _add(self, name, method, doc=None):
        """Adds a method unless the class has its own."""
        if not hasattr(self._element_cls, name):
            method.__name__ = name
            method.__doc__ = doc and doc % self._nsptagname
            setattr(self._element_cls, name, method)

    def _add_getter(self):
        tag = self._nsptagname.encode()

        def getter(obj):
            return wrap(obj._t, N.first(obj._t.h, obj._i, tag, len(tag)))

        doc = "``<%s>`` child element or |None| if not present." % self._nsptagname
        setattr(self._element_cls, self._prop_name, property(getter, None, None, doc))

    def _add_list_getter(self):
        tag = self._nsptagname.encode()

        def getter(obj):
            return wrap_all(obj._t, N.kids(A, obj._t.h, obj._i, tag, len(tag)))

        doc = "A list containing each of the ``<%s>`` child elements, in the order they appear." % self._nsptagname
        setattr(self._element_cls, "%s_lst" % self._prop_name, property(getter, None, None, doc))

    def _add_makers(self):
        """`_new_x`, `_insert_x` and `_add_x`."""
        cls, name, tagname, successors = self._element_cls, self._prop_name, self._nsptagname, self._successors
        new, insert, add = "_new_" + name, "_insert_" + name, "_add_" + name
        plain = successors is None and not hasattr(cls, new) and not hasattr(cls, insert)
        tag = tagname.encode()

        def new_child(obj):
            return OxmlElement(tagname)

        if successors is None:

            def insert_child(obj, child):
                obj._put(child, 0)
                return child

        else:

            def insert_child(obj, child):
                obj.insert_element_before(child, *successors)
                return child

        def add_child(obj, **attrs):
            if plain and not attrs:
                return wrap(obj._t, N.make(obj._t.h, obj._i, tag, len(tag)))
            child = getattr(obj, new)()
            for key, value in attrs.items():
                setattr(child, key, value)
            getattr(obj, insert)(child)
            return child

        self._add(new, new_child, 'Return a "loose", newly created ``<%s>`` element having no attributes, text, or children.')
        self._add(insert, insert_child, "Return the passed ``<%s>`` element after inserting it as a child in the correct sequence.")
        self._add(add, add_child, "Add a new ``<%s>`` child element unconditionally, inserted in the correct sequence.")

    def _add_public_adder(self):
        private = "_add_" + self._prop_name

        def add_child(obj):
            return getattr(obj, private)()

        self._add(
            "add_" + self._prop_name,
            add_child,
            "Add a new ``<%s>`` child element unconditionally, inserted in the correct sequence.",
        )


class Choice(_BaseChildElement):
    """One of the elements of a `ZeroOrOneChoice`."""

    @property
    def nsptagname(self):
        return self._nsptagname

    def populate_class_members(self, element_cls, group_prop_name, successors):
        self._element_cls = element_cls
        self._prop_name = name = self._nsptagname.rpartition(":")[2]
        self._successors = successors
        self._add_getter()
        self._add_makers()

        def get_or_change_to_child(obj):
            child = getattr(obj, name)
            if child is not None:
                return child
            getattr(obj, "_remove_" + group_prop_name)()
            return getattr(obj, "_add_" + name)()

        self._add(
            "get_or_change_to_" + name,
            get_or_change_to_child,
            "Return the ``<%s>`` child, replacing any other group element if found.",
        )


class OneAndOnlyOne(_BaseChildElement):
    """A child that has to be there."""

    def __init__(self, nsptagname):
        super().__init__(nsptagname, ())

    def populate_class_members(self, element_cls, prop_name):
        super().populate_class_members(element_cls, prop_name)
        tagname = self._nsptagname
        tag = tagname.encode()

        def getter(obj):
            child = wrap(obj._t, N.first(obj._t.h, obj._i, tag, len(tag)))
            if child is None:
                raise InvalidXmlError("required ``<%s>`` child element not present" % tagname)
            return child

        setattr(element_cls, prop_name, property(getter, None, None, "Required ``<%s>`` child element." % tagname))


class ZeroOrMore(_BaseChildElement):
    """A child that can repeat."""

    def populate_class_members(self, element_cls, prop_name):
        super().populate_class_members(element_cls, prop_name)
        self._add_list_getter()
        self._add_makers()
        self._add_public_adder()
        delattr(element_cls, prop_name)


class OneOrMore(ZeroOrMore):
    """A child that can repeat and has to be there."""


class ZeroOrOne(_BaseChildElement):
    """A child that may be missing."""

    def populate_class_members(self, element_cls, prop_name):
        super().populate_class_members(element_cls, prop_name)
        self._add_getter()
        self._add_makers()
        tagname, add = self._nsptagname, "_add_" + prop_name

        def get_or_add_child(obj):
            child = getattr(obj, prop_name)
            return getattr(obj, add)() if child is None else child

        def remove_child(obj):
            obj.remove_all(tagname)

        self._add("get_or_add_" + prop_name, get_or_add_child, "Return the ``<%s>`` child element, newly added if not present.")
        self._add("_remove_" + prop_name, remove_child, "Remove all ``<%s>`` child elements.")


class ZeroOrOneChoice(_BaseChildElement):
    """At most one child out of several kinds."""

    def __init__(self, choices, successors=()):
        self._choices = choices
        self._successors = successors
        self._nsptagname = ""

    def populate_class_members(self, element_cls, prop_name):
        super().populate_class_members(element_cls, prop_name)
        tags = [c.nsptagname for c in self._choices]

        def getter(obj):
            return obj.first_child_found_in(*tags)

        doc = "Return the child element belonging to this element group, or |None| if no member child is present."
        setattr(element_cls, prop_name, property(getter, None, None, doc))
        for choice in self._choices:
            choice.populate_class_members(element_cls, prop_name, self._successors)

        def remove_group(obj):
            obj.remove_all(*tags)

        remove_group.__doc__ = "Remove the current choice group child element if present."
        if not hasattr(element_cls, "_remove_" + prop_name):
            setattr(element_cls, "_remove_" + prop_name, remove_group)


class BaseOxmlElement(ElementBase, metaclass=MetaOxmlElement):
    """The base of the element classes."""

    def __repr__(self):
        return "<%s '<%s>' at 0x%0x>" % (type(self).__name__, self._nsptag, id(self))

    def first_child_found_in(self, *tagnames):
        """The first child with the first of the tags that there is a child for."""
        names = " ".join(map(qn, tagnames)).encode("utf-8")
        return wrap(self._t, N.first(self._t.h, self._i, names, len(names)))

    def insert_element_before(self, elm, *tagnames):
        """Adds `elm` before the first child found among the tags, or last."""
        successor = self.first_child_found_in(*tagnames)
        if successor is None:
            self.append(elm)
        else:
            successor.addprevious(elm)
        return elm

    def remove_all(self, *tagnames):
        """Removes every child with one of the tags."""
        for tagname in tagnames:
            n = qn(tagname).encode("utf-8")
            N.drop(self._t.h, self._i, n, len(n))

    @property
    def xml(self):
        """The indented XML, for reading and for tests."""
        return serialize_for_reading(self)

    def xpath(self, xpath_str):
        """Evaluates an XPath expression that can use the prefixes in `nsmap`."""
        return _xpath(self, xpath_str, b"")

    @property
    def _nsptag(self):
        return NamespacePrefixedTag.from_clark_name(self.tag)
