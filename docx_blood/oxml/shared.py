"""Element classes that several parts of the schema use."""

from .ns import qn
from .parser import OxmlElement
from .simpletypes import ST_DecimalNumber, ST_OnOff, ST_String
from .xmlchemy import BaseOxmlElement, OptionalAttribute, RequiredAttribute


class CT_DecimalNumber(BaseOxmlElement):
    """An element with a whole number in `w:val`."""

    val = RequiredAttribute("w:val", ST_DecimalNumber)

    @classmethod
    def new(cls, nsptagname, val):
        return OxmlElement(nsptagname, attrs={qn("w:val"): str(val)})


class CT_OnOff(BaseOxmlElement):
    """A switch: its presence means on, unless `w:val` says otherwise."""

    val = OptionalAttribute("w:val", ST_OnOff, default=True)


class CT_String(BaseOxmlElement):
    """An element with text in `w:val`, such as `w:pStyle`."""

    val = RequiredAttribute("w:val", ST_String)

    @classmethod
    def new(cls, nsptagname, val):
        e = OxmlElement(nsptagname)
        e.val = val
        return e
