"""Names of parts in a package."""

import posixpath
import re


class PackURI(str):
    """The name of a part, such as `/word/document.xml`."""

    _filename_re = re.compile("([a-zA-Z]+)([1-9][0-9]*)?")

    def __new__(cls, pack_uri_str):
        if pack_uri_str[0] != "/":
            raise ValueError("PackURI must begin with slash, got '%s'" % pack_uri_str)
        return str.__new__(cls, pack_uri_str)

    @staticmethod
    def from_rel_ref(baseURI, relative_ref):
        return PackURI(posixpath.abspath(posixpath.join(baseURI, relative_ref)))

    @property
    def baseURI(self):
        """The folder."""
        return posixpath.dirname(self)

    @property
    def ext(self):
        """The extension without its dot."""
        return posixpath.splitext(self)[1][1:]

    @property
    def filename(self):
        return posixpath.basename(self)

    @property
    def idx(self):
        """The number in a name such as `header2.xml`, or None."""
        m = self._filename_re.match(posixpath.splitext(self.filename)[0])
        return int(m.group(2)) if m and m.group(2) else None

    @property
    def membername(self):
        """The name in the zip file."""
        return self[1:]

    def relative_ref(self, baseURI):
        return self[1:] if baseURI == "/" else posixpath.relpath(self, baseURI)

    @property
    def rels_uri(self):
        """The name of the part with this part's relationships."""
        return PackURI(posixpath.join(self.baseURI, "_rels", "%s.rels" % self.filename))


PACKAGE_URI = PackURI("/")
CONTENT_TYPES_URI = PackURI("/[Content_Types].xml")
