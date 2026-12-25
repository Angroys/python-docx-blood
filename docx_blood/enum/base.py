"""The base classes of the enumerations."""

import enum
import textwrap


class BaseEnum(int, enum.Enum):
    """Members have the number that Word's own API uses, and a description."""

    def __new__(cls, ms_api_value, docstr):
        self = int.__new__(cls, ms_api_value)
        self._value_ = ms_api_value
        self.__doc__ = docstr.strip()
        return self

    def __str__(self):
        return "%s (%d)" % (self.name, self.value)


class BaseXmlEnum(int, enum.Enum):
    """As `BaseEnum`, with the text that stands for the member in XML."""

    def __new__(cls, ms_api_value, xml_value, docstr):
        self = int.__new__(cls, ms_api_value)
        self._value_ = ms_api_value
        self.xml_value = xml_value
        self.__doc__ = docstr.strip()
        return self

    def __str__(self):
        return "%s (%d)" % (self.name, self.value)

    @classmethod
    def from_xml(cls, xml_value):
        for member in cls:
            if member.xml_value == xml_value:
                return member
        raise ValueError("%s has no XML mapping for '%s'" % (cls.__name__, xml_value))

    @classmethod
    def to_xml(cls, value):
        member = cls(value)
        if not member.xml_value:
            raise ValueError("%s.%s has no XML representation" % (cls.__name__, member.name))
        return member.xml_value


class DocsPageFormatter:
    """Makes a documentation page for an enumeration."""

    def __init__(self, clsname, clsdict):
        self._clsname = clsname
        self._clsdict = clsdict

    @property
    def page_str(self):
        title = "``%s``\n%s" % (self._clsname, "=" * (len(self._clsname) + 4))
        intro = textwrap.dedent(self._clsdict.get("__doc__") or "").strip()
        members = "\n".join(self._member_def(m) for m in self._clsdict["__members__"] if m.name is not None)
        return ".. _%s:\n\n%s\n\n%s\n\n----\n\n%s" % (self._clsdict["__ms_name__"], title, intro, members)

    def _member_def(self, member):
        text = textwrap.dedent(member.__doc__).strip()
        return "%s\n%s\n" % (
            member.name,
            textwrap.fill(text, width=78, initial_indent="    ", subsequent_indent="    "),
        )
