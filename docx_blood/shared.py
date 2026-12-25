"""Lengths, colors and the base classes of the objects around XML elements."""

import functools


class Length(int):
    """A length in English Metric Units, 914,400 to the inch."""

    _EMUS_PER_INCH = 914400
    _EMUS_PER_CM = 360000
    _EMUS_PER_MM = 36000
    _EMUS_PER_PT = 12700
    _EMUS_PER_TWIP = 635

    def __new__(cls, emu):
        return int.__new__(cls, emu)

    @property
    def cm(self):
        return self / 360000.0

    @property
    def emu(self):
        return self

    @property
    def inches(self):
        return self / 914400.0

    @property
    def mm(self):
        return self / 36000.0

    @property
    def pt(self):
        return self / 12700.0

    @property
    def twips(self):
        return int(round(self / 635.0))


class Inches(Length):
    def __new__(cls, inches):
        return Length.__new__(cls, int(inches * Length._EMUS_PER_INCH))


class Cm(Length):
    def __new__(cls, cm):
        return Length.__new__(cls, int(cm * Length._EMUS_PER_CM))


class Emu(Length):
    def __new__(cls, emu):
        return Length.__new__(cls, int(emu))


class Mm(Length):
    def __new__(cls, mm):
        return Length.__new__(cls, int(mm * Length._EMUS_PER_MM))


class Pt(Length):
    def __new__(cls, points):
        return Length.__new__(cls, int(points * Length._EMUS_PER_PT))


class Twips(Length):
    """Twentieths of a point."""

    def __new__(cls, twips):
        return Length.__new__(cls, int(twips * Length._EMUS_PER_TWIP))


class RGBColor(tuple):
    """A color as three numbers from 0 to 255."""

    def __new__(cls, r, g, b):
        message = "RGBColor() takes three integer values 0-255"
        for v in (r, g, b):
            if not isinstance(v, int):
                raise TypeError(message)
            if not 0 <= v <= 255:
                raise ValueError(message)
        return super().__new__(cls, (r, g, b))

    def __repr__(self):
        return "RGBColor(0x%02x, 0x%02x, 0x%02x)" % self

    def __str__(self):
        return "%02X%02X%02X" % self

    @classmethod
    def from_string(cls, rgb_hex_str):
        """The color for text such as `3C2F80`."""
        return cls(int(rgb_hex_str[:2], 16), int(rgb_hex_str[2:4], 16), int(rgb_hex_str[4:], 16))


class lazyproperty:
    """A read-only property that is worked out once. `None` is not kept."""

    def __init__(self, fget):
        self._fget = fget
        self._name = fget.__name__
        functools.update_wrapper(self, fget)

    def __class_getitem__(cls, item):
        return cls

    def __get__(self, obj, type=None):
        if obj is None:
            return self
        value = obj.__dict__.get(self._name)
        if value is None:
            value = obj.__dict__[self._name] = self._fget(obj)
        return value

    def __set__(self, obj, value):
        raise AttributeError("can't set attribute")


def write_only_property(f):
    """A property that can only be assigned."""
    return property(fset=f, doc=f.__doc__)


class ElementProxy:
    """An object around an XML element. Two are equal if they are around the same element."""

    def __init__(self, element, parent=None):
        self._element = element
        self._parent = parent

    def __eq__(self, other):
        return isinstance(other, ElementProxy) and self._element is other._element

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = None

    @property
    def element(self):
        return self._element

    @property
    def part(self):
        if self._parent is None:
            raise ValueError("part is not accessible from this element")
        return self._parent.part


class Parented:
    """An object that finds its part through its parent."""

    def __init__(self, parent):
        self._parent = parent

    @property
    def part(self):
        return self._parent.part


class StoryChild:
    """An object in a story, such as the body, a header or a comment."""

    def __init__(self, parent):
        self._parent = parent

    @property
    def part(self):
        return self._parent.part


class TextAccumulator:
    """Collects text until `pop` gives it as one string, or nothing if there is none."""

    def __init__(self, separator=""):
        self._separator = separator
        self._texts = []

    def push(self, text):
        self._texts.append(text)

    def pop(self):
        if self._texts:
            text = self._separator.join(self._texts)
            self._texts.clear()
            yield text
