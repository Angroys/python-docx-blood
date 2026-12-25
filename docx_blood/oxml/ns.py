"""The XML namespaces of a Word document and the prefixes used for them."""

_OOXML = "http://schemas.openxmlformats.org/"

nsmap = {
    "a": _OOXML + "drawingml/2006/main",
    "c": _OOXML + "drawingml/2006/chart",
    "cp": _OOXML + "package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
    "dcmitype": "http://purl.org/dc/dcmitype/",
    "dcterms": "http://purl.org/dc/terms/",
    "dgm": _OOXML + "drawingml/2006/diagram",
    "m": _OOXML + "officeDocument/2006/math",
    "pic": _OOXML + "drawingml/2006/picture",
    "r": _OOXML + "officeDocument/2006/relationships",
    "sl": _OOXML + "schemaLibrary/2006/main",
    "w": _OOXML + "wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "wp": _OOXML + "drawingml/2006/wordprocessingDrawing",
    "xml": "http://www.w3.org/XML/1998/namespace",
    "xsi": "http://www.w3.org/2001/XMLSchema-instance",
}

pfxmap = {uri: pfx for pfx, uri in nsmap.items()}


class NamespacePrefixedTag(str):
    """A tag such as `w:p`, with its parts."""

    def __new__(cls, nstag):
        return super().__new__(cls, nstag)

    def __init__(self, nstag):
        self._pfx, self._local_part = nstag.split(":")
        self._ns_uri = nsmap[self._pfx]

    @property
    def clark_name(self):
        return "{%s}%s" % (self._ns_uri, self._local_part)

    @classmethod
    def from_clark_name(cls, clark_name):
        uri, local = clark_name[1:].split("}")
        return cls("%s:%s" % (pfxmap[uri], local))

    @property
    def local_part(self):
        return self._local_part

    @property
    def nsmap(self):
        return {self._pfx: self._ns_uri}

    @property
    def nspfx(self):
        return self._pfx

    @property
    def nsuri(self):
        return self._ns_uri


def nsdecls(*prefixes):
    """The `xmlns` declarations for some prefixes."""
    return " ".join('xmlns:%s="%s"' % (p, nsmap[p]) for p in prefixes)


def nspfxmap(*nspfxs):
    return {p: nsmap[p] for p in nspfxs}


def qn(tag):
    """`w:p` as `{uri}p`."""
    prefix, local = tag.split(":")
    return "{%s}%s" % (nsmap[prefix], local)
