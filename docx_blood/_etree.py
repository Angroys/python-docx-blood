"""Elements of a Blood document tree, with the part of the lxml API that python-docx users meet.

An element is a tree and a node number. While somebody holds an element, asking for the same node gives the same
object, as in lxml.
"""

import itertools
import re
from operator import index
from struct import unpack_from
from weakref import ref

from . import _native as N
from ._native import A, GONE

_BAD = 0xFF << 56
_NOT_XML = "All strings must be XML compatible: Unicode or ASCII, no NULL bytes or control characters"
_CHILD = "Element is not a child of this node."


class LxmlError(Exception):
    pass


class LxmlSyntaxError(LxmlError, SyntaxError):
    pass


class ParseError(LxmlSyntaxError):
    pass


class XMLSyntaxError(ParseError):
    pass


class XPathError(LxmlError):
    pass


class XPathEvalError(XPathError):
    pass


def Comment(text=None):
    raise NotImplementedError("python-docx-blood cannot make comments")


def ProcessingInstruction(target, text=None):
    raise NotImplementedError("python-docx-blood cannot make processing instructions")


def Entity(name):
    raise NotImplementedError("python-docx-blood cannot make entity references")


PI = ProcessingInstruction


def _gone():
    return RuntimeError("this document can no longer be used: the Blood library stopped inside it")


class Registry:
    """Which Python class stands for which tag."""

    def __init__(self, default=None):
        self.default = default or ElementBase
        self.classes = {}
        self.version = 0
        self.spare = None
        self.made = 0

    def register(self, clark, cls):
        self.classes[clark] = cls
        self.version += 1

    def scratch(self):
        """A tree for new, loose elements. It is replaced now and then so that old ones can be freed."""
        self.made += 1
        if self.spare is None or self.made > 500:
            self.spare = Tree(self)
            self.made = 0
        return self.spare


class Tree:
    __slots__ = ("h", "cache", "limit", "reg", "names", "version", "tags", "__weakref__")

    def __init__(self, reg):
        self.h = N.new()
        self.cache = {}
        self.limit = 1000
        self.reg = reg
        self.names = {}
        self.tags = {}
        self.version = reg.version

    def __del__(self, free=N.free):
        free(self.h)

    def tag(self, k):
        t = self.tags.get(k)
        if t is None:
            t = self.tags[k] = N.name(A, self.h, k & 0xFFFFFF)
        return t

    def cls(self, k):
        """The class for a name number with the node kind on top."""
        if self.version != self.reg.version:
            self.names.clear()
            self.version = self.reg.version
        kind = k >> 24
        if kind:
            c = (None, _Comment, _ProcessingInstruction, _Entity)[kind]
        else:
            c = self.reg.classes.get(self.tag(k), self.reg.default)
        self.names[k] = c
        return c

    def purge(self):
        self.cache = {i: w for i, w in self.cache.items() if w() is not None}
        self.limit = max(1000, 2 * len(self.cache))


def wrap(t, r, _new=object.__new__):
    """The element for a node reference."""
    if not r:
        return None
    if r >= _BAD:
        raise _gone()
    i = r & 0xFFFFFFFF
    cache = t.cache
    w = cache.get(i)
    if w is not None:
        e = w()
        if e is not None:
            return e
    k = r >> 32
    c = t.names.get(k) if t.version == t.reg.version else None
    e = _new(c or t.cls(k))
    e._t = t
    e._i = i
    e._k = k
    cache[i] = ref(e)
    if len(cache) > t.limit:
        t.purge()
    return e


def wrap_all(t, data):
    return [wrap(t, r) for r in N.refs(data)]


def _utf8(value):
    """Text for the library, with the errors lxml has."""
    if isinstance(value, str):
        return value.encode("utf-8")
    if isinstance(value, (bytes, bytearray)):
        value = bytes(value)
        if not value.isascii():
            raise ValueError(_NOT_XML)
        return value
    raise TypeError("Argument must be bytes or unicode, got '%s'" % type(value).__name__)


_NCNAME = re.compile(r"[^\W\d][\w.\-\u00b7]*\Z")


def _check_name(name, what):
    if isinstance(name, bytes):
        name = name.decode("ascii")
    if not isinstance(name, str):
        raise TypeError("Argument must be bytes or unicode, got '%s'" % type(name).__name__)
    local = name
    if name[:1] == "{":
        uri, brace, local = name[1:].partition("}")
        if not brace:
            raise ValueError("Invalid tag name %r" % name)
        if not uri:
            name = local
    if not local:
        raise ValueError("Empty %s name" % what if what == "tag" else "Invalid attribute name %r" % name)
    if not _NCNAME.match(local):
        raise ValueError("Invalid %s name %r" % (what, local))
    return name.encode("utf-8")


class _ElementUnicodeResult(str):
    """A string that an XPath expression found, with the element it came from."""

    _parent = None
    attrname = None
    is_attribute = is_tail = is_text = False

    def getparent(self):
        return self._parent


_XPATH_ERRORS = {
    b"E0": "Invalid expression", b"E1": "Undefined namespace prefix", b"E2": "Unregistered function",
    b"E3": "Invalid number of arguments", b"E4": "Invalid type", b"E5": "Undefined variable",
    b"E6": "Operation limit exceeded", b"E7": "Invalid predicate",
}


_ODD = re.compile("[\0-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def _xpath(e, path, ns):
    p = _utf8(path)
    if _ODD.search(path if isinstance(path, str) else path.decode("ascii")):
        raise ValueError(_NOT_XML)
    t = e._t
    data = N.xpath(A, t.h, e._i, p, len(p), ns, len(ns))
    k = data[:1]
    if k == b"N":
        return [wrap(t, r) for r in N.refs(data)[1:]]
    if k == b"F":
        return unpack_from("<d", data, 1)[0]
    if k == b"T" or k == b"U":
        return k == b"T"
    if k == b"S":
        return data[1:].decode("utf-8")
    if k == b"E":
        raise XPathEvalError(_XPATH_ERRORS[data])
    out = []
    at = 1
    while at < len(data):
        r, what, n, m = unpack_from("<4Q", data, at)
        at += 32
        owner = wrap(t, r)
        if what:
            s = _ElementUnicodeResult(data[at : at + n].decode("utf-8"))
            s._parent = owner
            s.is_text, s.is_tail, s.is_attribute = what == 1, what == 2, what == 3
            if what == 3:
                s.attrname = data[at + n : at + n + m].decode("utf-8")
            owner = s
        at += n + m
        out.append(owner)
    return out


def _pairs(namespaces):
    if not namespaces:
        return b"\0\0"
    out = []
    for k, v in dict(namespaces).items():
        if not k:
            raise TypeError("empty namespace prefix is not supported in XPath")
        out += (_utf8(k), b"\0", _utf8(v), b"\0")
    return b"".join(out)


class _Attrib:
    """The attributes of an element as a mapping."""

    __slots__ = ("_e",)

    def __init__(self, e):
        self._e = e

    def items(self):
        e = self._e
        parts = N.attrs(A, e._t.h, e._i).split("\0")
        return list(zip(parts[0::2], parts[1::2]))

    def keys(self):
        return [k for k, _ in self.items()]

    def values(self):
        return [v for _, v in self.items()]

    def __iter__(self):
        return iter(self.keys())

    iterkeys = __iter__

    def itervalues(self):
        return iter(self.values())

    def iteritems(self):
        return iter(self.items())

    def __len__(self):
        return len(self.items())

    def __bool__(self):
        return bool(self.items())

    def __contains__(self, name):
        return self._e.get(name) is not None

    has_key = __contains__

    def get(self, name, default=None):
        return self._e.get(name, default)

    def __getitem__(self, name):
        v = self._e.get(name)
        if v is None:
            raise KeyError(name)
        return v

    def __setitem__(self, name, value):
        self._e.set(name, value)

    def __delitem__(self, name):
        e = self._e
        n = _attr_name(name)
        if n is None or N.delete(e._t.h, e._i, b"", 0, n, len(n)) != 1:
            raise KeyError(name)

    def pop(self, name, *default):
        v = self._e.get(name)
        if v is None:
            if default:
                return default[0]
            raise KeyError(name)
        del self[name]
        return v

    def clear(self):
        for k in self.keys():
            del self[k]

    def update(self, other):
        for k, v in other.items() if hasattr(other, "items") else other:
            self[k] = v

    def __copy__(self):
        return dict(self.items())

    def __deepcopy__(self, memo):
        return dict(self.items())

    def __eq__(self, other):
        try:
            return dict(self.items()) == dict(other)
        except (TypeError, ValueError):
            return NotImplemented

    __hash__ = None

    def __repr__(self):
        return repr(dict(self.items()))


def _attr_name(name):
    """The bytes of an attribute name, or None if no attribute can have it."""
    n = name.encode("utf-8") if isinstance(name, str) else bytes(name)
    if n[:1] == b"{":
        return n[2:] if n[1:2] == b"}" else n
    return None if b":" in n else n


class _Node:
    """What elements, comments, processing instructions and entity references share."""

    __slots__ = ("_t", "_i", "_k", "__weakref__")

    def getparent(self):
        return wrap(self._t, N.rel(self._t.h, self._i, 0))

    def getnext(self):
        return wrap(self._t, N.rel(self._t.h, self._i, 3))

    def getprevious(self):
        return wrap(self._t, N.rel(self._t.h, self._i, 4))

    def getroottree(self):
        return _ElementTree(wrap(self._t, N.rel(self._t.h, self._i, 5)))

    def _get_text(self, which):
        return N.text(A, self._t.h, self._i, which)

    def _set_text(self, which, value):
        if value is None:
            N.set_text(self._t.h, self._i, which, b"", 0, 1)
            return
        try:
            v = _utf8(value)
            if N.set_text(self._t.h, self._i, which, v, len(v), 0) != 1:
                raise ValueError(_NOT_XML)
        except (ValueError, TypeError):
            # lxml has removed the old text by the time it looks at the new one.
            if which == 1 or isinstance(self, ElementBase):
                N.set_text(self._t.h, self._i, which, b"", 0, 1)
            raise

    @property
    def text(self):
        return N.text(A, self._t.h, self._i, 0)

    @text.setter
    def text(self, value):
        self._set_text(0, value)

    @property
    def tail(self):
        return N.text(A, self._t.h, self._i, 1)

    @tail.setter
    def tail(self, value):
        self._set_text(1, value)

    def _put(self, e, how):
        """Moves `e` to this element: 0 by schema, 1 last inside, 2 before, 3 after."""
        if not isinstance(e, _Node):
            raise TypeError(
                "Argument 'element' has incorrect type (expected an element of docx_blood, got %s)" % type(e).__name__
            )
        t = self._t
        if e._t is not t:
            _adopt(t, e)
        if N.put(t.h, self._i, e._i, how) != 1:
            if how >= 2 and N.rel(t.h, self._i, 0) == 0:
                raise TypeError("Only processing instructions and comments can be siblings of the root element")
            raise ValueError("cannot append parent to itself")

    def addnext(self, element):
        self._put(element, 3)

    def addprevious(self, element):
        self._put(element, 2)

    def itersiblings(self, tag=None, *tags, preceding=False):
        ok = _matcher((tag,) + tags)
        e = self.getprevious() if preceding else self.getnext()
        while e is not None:
            if ok(e):
                yield e
            e = e.getprevious() if preceding else e.getnext()

    def iterancestors(self, tag=None, *tags):
        ok = _matcher((tag,) + tags)
        e = self.getparent()
        while e is not None:
            if ok(e):
                yield e
            e = e.getparent()

    def __copy__(self):
        return self.__deepcopy__(None)

    def __deepcopy__(self, memo):
        t = self._t
        s = t.reg.scratch()
        if s is t:
            t.reg.spare = None
            s = t.reg.scratch()
        pairs = N.refs(N.take(A, s.h, t.h, self._i))
        return wrap(s, self._k_of(s, pairs[0] & 0xFFFFFFFF))

    @staticmethod
    def _k_of(t, i):
        # The first child's parent link would do too, but a loose node has neither.
        return N.rel(t.h, i, 5)

    def __reduce_ex__(self, protocol):
        raise TypeError("cannot pickle %r object" % type(self).__name__)


def _adopt(t, e):
    """Moves a subtree of another tree into `t`, and every element object that somebody holds in it."""
    old = e._t
    pairs = N.refs(N.take(A, t.h, old.h, e._i))
    N.unlink(old.h, e._i)
    cache = old.cache
    for p in pairs:
        w = cache.pop(p >> 32, None)
        if w is not None:
            x = w()
            if x is not None:
                i = p & 0xFFFFFFFF
                x._t = t
                x._i = i
                x._k = None
                t.cache[i] = w


def _matcher(tags):
    tags = [t for t in tags if t is not None]
    if not tags or "*" in tags:
        return (lambda e: True) if not tags else (lambda e: isinstance(e, ElementBase) or any(e.tag is t for t in tags))

    def ok(e):
        tag = e.tag
        for t in tags:
            if tag == t:
                return True
            if isinstance(t, str) and isinstance(tag, str):
                if t[-2:] == "}*" and tag.startswith(t[:-1]):
                    return True
                if t[:3] == "{*}" and tag.rpartition("}")[2] == t[3:]:
                    return True
                if t[:2] == "{}" and tag == t[2:]:
                    return True
        return False

    return ok


class ElementBase(_Node):
    __slots__ = ()

    def __new__(cls, *args, **kwargs):
        raise TypeError("%s() cannot be called: use OxmlElement() or parse_xml()" % cls.__name__)

    # -- names -------------------------------------------------------------

    @property
    def tag(self):
        k = self._k
        if k is None:
            r = N.walk(self._t.h, self._i, b"", 0, 0)
            k = self._k = r >> 32
        return self._t.tag(k)

    @tag.setter
    def tag(self, value):
        raise NotImplementedError("python-docx-blood cannot rename an element")

    @property
    def prefix(self):
        return N.text(A, self._t.h, self._i, 2)

    @property
    def nsmap(self):
        parts = N.nsmap(A, self._t.h, self._i).split("\0")
        out = {}
        for k, v in zip(parts[0::2], parts[1::2]):
            out.setdefault(k or None, v)
        return out

    base = None
    sourceline = None

    def __repr__(self):
        return "<Element %s at 0x%x>" % (self.tag, id(self))

    # -- attributes --------------------------------------------------------

    @property
    def attrib(self):
        return _Attrib(self)

    def get(self, key, default=None):
        n = _attr_name(key)
        if n is None:
            return default
        v = N.get(A, self._t.h, self._i, b"", 0, n, len(n))
        return default if v is None else v

    def set(self, key, value):
        n = _check_name(key, "attribute")
        v = _utf8(value)
        if N.set(self._t.h, self._i, b"", 0, n, len(n), v, len(v)) != 1:
            raise ValueError(_NOT_XML)

    def keys(self):
        return self.attrib.keys()

    def values(self):
        return self.attrib.values()

    def items(self):
        return self.attrib.items()

    # -- children ----------------------------------------------------------

    def _kids(self):
        return N.refs(N.kids(A, self._t.h, self._i, b"", 0))

    def __len__(self):
        return len(N.kids(A, self._t.h, self._i, b"", 0)) // 8

    def __bool__(self):
        return N.rel(self._t.h, self._i, 1) != 0

    def __iter__(self):
        return iter(self.getchildren())

    def __reversed__(self):
        return reversed(self.getchildren())

    def getchildren(self):
        return wrap_all(self._t, N.kids(A, self._t.h, self._i, b"", 0))

    def __contains__(self, e):
        return isinstance(e, _Node) and e._t is self._t and N.rel(e._t.h, e._i, 0) & 0xFFFFFFFF == self._i

    def __getitem__(self, x):
        r = self._kids()
        if isinstance(x, slice):
            return [wrap(self._t, k) for k in r[x]]
        try:
            return wrap(self._t, r[index(x)])
        except IndexError:
            raise IndexError("list index out of range") from None

    def __delitem__(self, x):
        for e in self[x] if isinstance(x, slice) else [self[x]]:
            self.remove(e)

    def __setitem__(self, x, value):
        if not isinstance(x, slice):
            self.replace(self[x], value)
            return
        new = list(value)
        kids = self.getchildren()
        spot = x.indices(len(kids))
        if spot[2] != 1:
            old = kids[x]
            if len(old) != len(new):
                raise ValueError(
                    "attempt to assign sequence of size %d to extended slice of size %d" % (len(new), len(old))
                )
            for a, b in zip(old, new):
                self.replace(a, b)
            return
        after = kids[max(spot[0], spot[1])] if max(spot[0], spot[1]) < len(kids) else None
        for e in kids[x]:
            self.remove(e)
        for e in new:
            if after is None:
                self.append(e)
            else:
                after.addprevious(e)

    def index(self, child, start=None, stop=None):
        if child in self:
            n = self._kids_index(child)
            low, high, _ = slice(start, stop).indices(len(self))
            if low <= n < high:
                return n
            raise ValueError("list.index(x): x not in slice")
        raise ValueError(_CHILD)

    def _kids_index(self, child):
        i = child._i
        for n, r in enumerate(self._kids()):
            if r & 0xFFFFFFFF == i:
                return n
        raise ValueError(_CHILD)

    def append(self, element):
        self._put(element, 1)

    def extend(self, elements):
        for e in elements:
            self._put(e, 1)

    def insert(self, index, element):
        r = self._kids()
        if index < 0:
            index += len(r)
            if index < 0:
                self._put(element, 1)
                return
        if index >= len(r):
            self._put(element, 1)
        else:
            at = wrap(self._t, r[index])
            if at is not element:
                at._put(element, 2)

    def remove(self, element):
        if element not in self:
            if not isinstance(element, _Node):
                raise TypeError(
                    "Argument 'element' has incorrect type (expected an element of docx_blood, got %s)"
                    % type(element).__name__
                )
            raise ValueError(_CHILD)
        N.unlink(self._t.h, element._i)

    def replace(self, old_element, new_element):
        if old_element not in self:
            raise ValueError(_CHILD)
        if new_element is old_element:
            return
        old_element._put(new_element, 2)
        N.unlink(self._t.h, old_element._i)

    def clear(self, keep_tail=False):
        for e in self.getchildren():
            self.remove(e)
        self.text = None
        if not keep_tail:
            self.tail = None
        self.attrib.clear()

    def makeelement(self, tag, attrib=None, nsmap=None, **extra):
        return make_element(self._t.reg, tag, attrib, nsmap, extra)

    # -- searching ---------------------------------------------------------

    def iter(self, tag=None, *tags):
        ok = _matcher((tag,) + tags)
        return (e for e in wrap_all(self._t, N.all_nodes(A, self._t.h, self._i)) if ok(e))

    getiterator = iter

    def iterdescendants(self, tag=None, *tags):
        ok = _matcher((tag,) + tags)
        return (e for e in wrap_all(self._t, N.all_nodes(A, self._t.h, self._i))[1:] if ok(e))

    def iterchildren(self, tag=None, *tags, reversed=False):
        ok = _matcher((tag,) + tags)
        kids = self.getchildren()
        return (e for e in (kids[::-1] if reversed else kids) if ok(e))

    def itertext(self, tag=None, *tags, with_tail=True):
        ok = _matcher((tag,) + tags)

        def walk():
            # Elements to enter, and after each its tail. A stack, as files made by hand can be nested deeply.
            todo = [(self, False)]
            while todo:
                e, left = todo.pop()
                if left:
                    if e.tail is not None:
                        yield e.tail
                    continue
                if with_tail and e is not self and (not isinstance(e, ElementBase) or ok(e)):
                    todo.append((e, True))
                if isinstance(e, ElementBase):
                    if ok(e) and e.text is not None:
                        yield e.text
                    todo.extend((c, False) for c in reversed(e.getchildren()))

        return walk()

    def find(self, path, namespaces=None):
        if isinstance(path, str) and path[:1] == "{" and _PLAIN.match(path):
            p = path.encode("utf-8")
            return wrap(self._t, N.first(self._t.h, self._i, p, len(p)))
        return next(iter(self._findall(path, namespaces)), None)

    def findall(self, path, namespaces=None):
        if isinstance(path, str) and path[:1] == "{" and _PLAIN.match(path):
            p = path.encode("utf-8")
            return wrap_all(self._t, N.kids(A, self._t.h, self._i, p, len(p)))
        return self._findall(path, namespaces)

    def iterfind(self, path, namespaces=None):
        return iter(self.findall(path, namespaces))

    def findtext(self, path, default=None, namespaces=None):
        e = self.find(path, namespaces)
        return default if e is None else e.text or ""

    def _findall(self, path, namespaces):
        return _xpath(self, _element_path(path, namespaces), b"\0\0")

    def xpath(self, _path, *, namespaces=None, extensions=None, smart_strings=True, **variables):
        if extensions or variables:
            raise NotImplementedError("python-docx-blood has no XPath variables or extension functions")
        return _xpath(self, _path, _pairs(namespaces))


_PLAIN = re.compile(r"\{[^{}\s]*\}[^\W\d][\w.\-]*\Z")
_PATH_TOKEN = re.compile(r"(\{[^}]*\})?([^\W\d][\w.\-]*:)?([^\W\d][\w.\-]*|\*)|(//|\.\.|\(\)|[/.*:\[\]\(\)@=])|('[^']*'|\"[^\"]*\")|(\d+)|(\s+)|(!=)|(-)")


def _element_path(path, namespaces):
    """Turns an ElementPath expression into XPath with `{uri}local` names."""
    if not isinstance(path, str):
        path = getattr(path, "text", path)
        if not isinstance(path, str):
            raise TypeError("expected a string, got %s" % type(path).__name__)
    if path[:1] == "/":
        raise SyntaxError("cannot use absolute path on element")
    out = []
    at = 0
    while at < len(path):
        m = _PATH_TOKEN.match(path, at)
        if m is None:
            raise SyntaxError("invalid path")
        at = m.end()
        if m.group(2):
            pfx = m.group(2)[:-1]
            if not namespaces or pfx not in namespaces:
                raise SyntaxError("prefix %r not found in prefix map" % pfx)
            out.append("{%s}%s" % (namespaces[pfx], m.group(3)))
        elif m.group(3) and not m.group(1) and namespaces and namespaces.get(None) and m.group(3) not in ("*", "last", "position"):
            out.append("{%s}%s" % (namespaces[None], m.group(3)))
        else:
            out.append(m.group())
    s = "".join(out)
    if s.endswith("/"):
        s += "*"
    if not s or s.count("[") != s.count("]"):
        raise SyntaxError("invalid path")
    return s


class _Special(_Node):
    __slots__ = ()
    attrib = {}

    def __len__(self):
        return 0

    def __iter__(self):
        return iter(())

    def get(self, key, default=None):
        return None

    def keys(self):
        return []

    items = values = keys


class _Comment(_Special):
    __slots__ = ()
    tag = property(lambda self: Comment)

    def __repr__(self):
        return "<!--%s-->" % self.text


class _ProcessingInstruction(_Special):
    __slots__ = ()
    tag = property(lambda self: ProcessingInstruction)

    @property
    def target(self):
        return self._t.tag(N.walk(self._t.h, self._i, b"", 0, 0) >> 32 & 0xFFFFFF)

    def __repr__(self):
        return "<?%s %s?>" % (self.target, self.text)


class _Entity(_Special):
    __slots__ = ()
    tag = property(lambda self: Entity)

    @property
    def name(self):
        return self._t.tag(N.walk(self._t.h, self._i, b"", 0, 0) >> 32 & 0xFFFFFF)

    @property
    def text(self):
        return "&%s;" % self.name

    def __repr__(self):
        return self.text


class _ElementTree:
    """The document around a root element."""

    def __init__(self, root):
        self._root = root

    def getroot(self):
        return self._root

    def find(self, path, namespaces=None):
        return self._root.find(path, namespaces)

    def findall(self, path, namespaces=None):
        return self._root.findall(path, namespaces)

    def iter(self, tag=None, *tags):
        return self._root.iter(tag, *tags)

    def xpath(self, path, **kw):
        return self._root.xpath(path, **kw)


_DECLARED = re.compile(r"^[^<]*<\?xml[^>]+encoding\s*=\s*[\"'][^\"']*[\"']", re.A)
_ENCODING = re.compile(rb"^<\?xml[^>]+?encoding\s*=\s*[\"']([^\"']*)[\"']")
_BOMS = ((b"\xff\xfe\0\0", "utf-32-le"), (b"\0\0\xfe\xff", "utf-32-be"), (b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be"), (b"<\0", "utf-16-le"), (b"\0<", "utf-16-be"))


# Python has more names for encodings than libxml2.
_KNOWN_CODE = re.compile(
    r"(iso-?8859-\d+|latin-?1|windows-125\d|cp(125\d|866|874|932|936|949|950)|utf-7|koi8-[ru]|gb2312|gbk|gb18030|big5|euc-(jp|kr|tw|cn)|shift_jis|sjis"
    r"|iso-2022-(jp|kr)|tis-620|macintosh|(utf|ucs)-?(16|32|2|4)(le|be)?|iso-10646-ucs-[24])\Z",
    re.I,
)


def _syntax_error(message, line=1, column=1):
    m = re.search(r"line (\d+), column (\d+)$", message)
    if m:
        line, column = int(m.group(1)), int(m.group(2))
    return XMLSyntaxError(message, ("<string>", line, column, None))


def _to_utf8(data):
    """The document as UTF-8 without a byte order mark."""
    if data[:3] == b"\xef\xbb\xbf":
        return data[3:]
    code = None
    for mark, name in _BOMS:
        if data.startswith(mark):
            code = name
            data = data[len(mark):] if b"<" not in mark else data
            break
    else:
        if data[:5] == b"<?xml":
            m = _ENCODING.match(data[:400])
            if m:
                name = m.group(1).decode("latin-1")
                if name.lower() in ("utf-8", "utf8", "us-ascii", "ascii") or not name:
                    return data
                import codecs

                try:
                    if not _KNOWN_CODE.match(name):
                        raise LookupError(name)
                    code = codecs.lookup(name).name
                    b"<".decode(code)
                except (LookupError, UnicodeError):
                    raise _syntax_error("Unsupported encoding: %s, line 1, column %d" % (name, m.end() + 1)) from None
                if code.startswith("utf-16") or code.startswith("utf-32"):
                    return data
    if code is None:
        return data
    try:
        return data.decode(code).encode("utf-8")
    except UnicodeError:
        raise _syntax_error("Invalid bytes in character encoding, line 1, column 1") from None


def fromstring(text, reg, keep_blanks=False):
    if isinstance(text, str):
        if _DECLARED.match(text):
            raise ValueError(
                "Unicode strings with encoding declaration are not supported. Please use bytes input or XML fragments"
                " without declaration."
            )
        data = text.encode("utf-8")
    else:
        data = _to_utf8(bytes(memoryview(text)))
    t = Tree(reg)
    r = N.parse(t.h, data, len(data), keep_blanks)
    if r == GONE:
        raise _gone()
    if not r:
        raise _syntax_error(N.error(A, t.h))
    return wrap(t, r)


def tostring(element, encoding=None, pretty_print=False, standalone=None, with_tail=True):
    """The element as text, or as UTF-8 bytes with a declaration."""
    e = element
    if encoding in ("unicode", str):
        return N.write(A, e._t.h, e._i, bool(pretty_print), bool(with_tail), 0)
    if standalone:
        return N.write(A, e._t.h, e._i, bool(pretty_print), bool(with_tail), 1)
    s = N.write(A, e._t.h, e._i, bool(pretty_print), bool(with_tail), 0)
    return s.encode("utf-8") if encoding else s.encode("ascii", "xmlcharrefreplace")


def make_element(reg, tag, attrib=None, nsmap=None, extra=None):
    name = _check_name(tag, "tag")
    ns = b""
    for k, v in (nsmap or {}).items():
        ns += _utf8(k or "") + b"\0" + _utf8(v) + b"\0"
    t = reg.scratch()
    e = wrap(t, N.loose(t.h, name, len(name), ns, len(ns)))
    for k, v in itertools.chain((attrib or {}).items(), (extra or {}).items()):
        e.set(k, v)
    return e
