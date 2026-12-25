"""The element class of the core properties: title, author and so on."""

import datetime as dt
import re

from .ns import nsdecls, qn
from .parser import parse_xml
from .xmlchemy import BaseOxmlElement, ZeroOrOne


def _text(name):
    return property(lambda self: self._text_of_element(name), lambda self, v: self._set_element_text(name, v))


def _date(name):
    return property(lambda self: self._datetime_of_element(name), lambda self, v: self._set_element_datetime(name, v))


class CT_CoreProperties(BaseOxmlElement):
    """`cp:coreProperties`."""

    category = ZeroOrOne("cp:category", successors=())
    contentStatus = ZeroOrOne("cp:contentStatus", successors=())
    created = ZeroOrOne("dcterms:created", successors=())
    creator = ZeroOrOne("dc:creator", successors=())
    description = ZeroOrOne("dc:description", successors=())
    identifier = ZeroOrOne("dc:identifier", successors=())
    keywords = ZeroOrOne("cp:keywords", successors=())
    language = ZeroOrOne("dc:language", successors=())
    lastModifiedBy = ZeroOrOne("cp:lastModifiedBy", successors=())
    lastPrinted = ZeroOrOne("cp:lastPrinted", successors=())
    modified = ZeroOrOne("dcterms:modified", successors=())
    revision = ZeroOrOne("cp:revision", successors=())
    subject = ZeroOrOne("dc:subject", successors=())
    title = ZeroOrOne("dc:title", successors=())
    version = ZeroOrOne("cp:version", successors=())

    author_text = _text("creator")
    category_text = _text("category")
    comments_text = _text("description")
    contentStatus_text = _text("contentStatus")
    identifier_text = _text("identifier")
    keywords_text = _text("keywords")
    language_text = _text("language")
    lastModifiedBy_text = _text("lastModifiedBy")
    subject_text = _text("subject")
    title_text = _text("title")
    version_text = _text("version")
    created_datetime = _date("created")
    lastPrinted_datetime = _date("lastPrinted")
    modified_datetime = _date("modified")

    @classmethod
    def new(cls):
        return parse_xml("<cp:coreProperties %s/>\n" % nsdecls("cp", "dc", "dcterms"))

    @property
    def revision_number(self):
        """The revision, or 0 if it is not a positive number."""
        e = self.revision
        if e is None:
            return 0
        try:
            return max(int(str(e.text)), 0)
        except ValueError:
            return 0

    @revision_number.setter
    def revision_number(self, value):
        if not isinstance(value, int) or value < 1:
            raise ValueError("revision property requires positive int, got '%s'" % value)
        self.get_or_add_revision().text = str(value)

    def _get_or_add(self, prop_name):
        return getattr(self, "get_or_add_" + prop_name)()

    def _text_of_element(self, property_name):
        e = getattr(self, property_name)
        return "" if e is None or e.text is None else e.text

    def _set_element_text(self, prop_name, value):
        if not isinstance(value, str):
            value = str(value)
        if len(value) > 255:
            raise ValueError("exceeded 255 char limit for property, got:\n\n'%s'" % value)
        self._get_or_add(prop_name).text = value

    def _datetime_of_element(self, property_name):
        e = getattr(self, property_name)
        if e is None:
            return None
        try:
            return self._parse_W3CDTF_to_datetime(e.text)
        except ValueError:
            return None

    def _set_element_datetime(self, prop_name, value):
        if not isinstance(value, dt.datetime):
            raise ValueError("property requires <type 'datetime.datetime'> object, got %s" % type(value))
        e = self._get_or_add(prop_name)
        e.text = value.strftime("%Y-%m-%dT%H:%M:%SZ")
        if prop_name in ("created", "modified"):
            # Setting and removing an attribute here leaves the `xsi` prefix declared on the root.
            self.set(qn("xsi:foo"), "bar")
            e.set(qn("xsi:type"), "dcterms:W3CDTF")
            del self.attrib[qn("xsi:foo")]

    _offset_pattern = re.compile(r"([+-])(\d\d):(\d\d)")

    @classmethod
    def _offset_dt(cls, dt_, offset_str):
        """A local time as UTC."""
        m = cls._offset_pattern.match(offset_str)
        if m is None:
            raise ValueError("'%s' is not a valid offset string" % offset_str)
        offset = dt.timedelta(hours=int(m.group(2)), minutes=int(m.group(3)))
        return dt_ - offset if m.group(1) == "+" else dt_ + offset

    @classmethod
    def _parse_W3CDTF_to_datetime(cls, w3cdtf_str):
        """Reads a year, a month, a day or a time with or without an offset, as UTC."""
        day, offset = w3cdtf_str[:19], w3cdtf_str[19:]
        found = None
        for form in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%Y-%m", "%Y"):
            try:
                found = dt.datetime.strptime(day, form)
            except ValueError:
                continue
        if found is None:
            raise ValueError("could not parse W3CDTF datetime string '%s'" % w3cdtf_str)
        if len(offset) == 6:
            found = cls._offset_dt(found, offset)
        return found.replace(tzinfo=dt.timezone.utc)
