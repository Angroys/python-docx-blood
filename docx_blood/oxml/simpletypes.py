"""Conversion between attribute text and Python values."""

import datetime as dt

from ..shared import Emu, Pt, RGBColor, Twips
from .exceptions import InvalidXmlError


class BaseSimpleType:
    @classmethod
    def from_xml(cls, xml_value):
        return cls.convert_from_xml(xml_value)

    @classmethod
    def to_xml(cls, value):
        cls.validate(value)
        return cls.convert_to_xml(value)

    @classmethod
    def convert_from_xml(cls, str_value):
        return int(str_value)

    @classmethod
    def convert_to_xml(cls, value):
        return None

    @classmethod
    def validate(cls, value):
        return None

    @classmethod
    def validate_int(cls, value):
        if not isinstance(value, int):
            raise TypeError("value must be <type 'int'>, got %s" % type(value))

    @classmethod
    def validate_int_in_range(cls, value, min_inclusive, max_inclusive):
        cls.validate_int(value)
        if not min_inclusive <= value <= max_inclusive:
            raise ValueError(
                "value must be in range %d to %d inclusive, got %d" % (min_inclusive, max_inclusive, value)
            )

    @classmethod
    def validate_string(cls, value):
        if not isinstance(value, str):
            raise TypeError("value must be a string, got %s" % type(value))
        return value


class BaseIntType(BaseSimpleType):
    @classmethod
    def convert_to_xml(cls, value):
        return str(value)

    @classmethod
    def validate(cls, value):
        cls.validate_int(value)


class BaseStringType(BaseSimpleType):
    @classmethod
    def convert_from_xml(cls, str_value):
        return str_value

    @classmethod
    def convert_to_xml(cls, value):
        return value

    @classmethod
    def validate(cls, value):
        cls.validate_string(value)


class BaseStringEnumerationType(BaseStringType):
    _members = ()

    @classmethod
    def validate(cls, value):
        cls.validate_string(value)
        if value not in cls._members:
            raise ValueError("must be one of %s, got '%s'" % (cls._members, value))


class XsdAnyUri(BaseStringType):
    pass


class XsdBoolean(BaseSimpleType):
    _true = ("1", "true")
    _false = ("0", "false")
    _wanted = "'1', '0', 'true' or 'false'"

    @classmethod
    def convert_from_xml(cls, str_value):
        if str_value in cls._true:
            return True
        if str_value in cls._false:
            return False
        raise InvalidXmlError("value must be one of %s, got '%s'" % (cls._wanted, str_value))

    @classmethod
    def convert_to_xml(cls, value):
        return {True: "1", False: "0"}[value]

    @classmethod
    def validate(cls, value):
        if value not in (True, False):
            raise TypeError("only True or False (and possibly None) may be assigned, got '%s'" % value)


class XsdId(BaseStringType):
    pass


def _whole(name, low, high):
    """A type for whole numbers in a range."""

    def validate(cls, value):
        cls.validate_int_in_range(value, low, high)

    return type(name, (BaseIntType,), {"validate": classmethod(validate), "__module__": __name__})


XsdInt = _whole("XsdInt", -(2**31), 2**31 - 1)
XsdLong = _whole("XsdLong", -(2**63), 2**63 - 1)
XsdUnsignedInt = _whole("XsdUnsignedInt", 0, 2**32 - 1)
XsdUnsignedLong = _whole("XsdUnsignedLong", 0, 2**64 - 1)


class XsdString(BaseStringType):
    pass


class XsdStringEnumeration(BaseStringEnumerationType):
    pass


class XsdToken(BaseStringType):
    pass


class _OneOf(XsdString):
    """Text that is checked against a list, but only when it is assigned."""

    _values = ()

    @classmethod
    def validate(cls, value):
        cls.validate_string(value)
        if value not in cls._values:
            raise ValueError("must be one of %s, got '%s'" % (cls._values, value))


class ST_BrClear(_OneOf):
    _values = ("none", "left", "right", "all")


class ST_BrType(_OneOf):
    _values = ("page", "column", "textWrapping")


class ST_TblLayoutType(_OneOf):
    _values = ("fixed", "autofit")


class ST_TblWidth(_OneOf):
    _values = ("auto", "dxa", "nil", "pct")


def _has_unit(s):
    return "i" in s or "m" in s or "p" in s


class ST_Coordinate(BaseIntType):
    @classmethod
    def convert_from_xml(cls, str_value):
        if _has_unit(str_value):
            return ST_UniversalMeasure.convert_from_xml(str_value)
        return Emu(int(str_value))

    @classmethod
    def validate(cls, value):
        ST_CoordinateUnqualified.validate(value)


class ST_CoordinateUnqualified(XsdLong):
    @classmethod
    def validate(cls, value):
        cls.validate_int_in_range(value, -27273042329600, 27273042316900)


class ST_PositiveCoordinate(XsdLong):
    @classmethod
    def convert_from_xml(cls, str_value):
        return Emu(int(str_value))

    @classmethod
    def validate(cls, value):
        cls.validate_int_in_range(value, 0, 27273042316900)


class ST_DateTime(BaseSimpleType):
    @staticmethod
    def _parse(s):
        plain = "%Y-%m-%dT%H:%M:%S"
        if s.endswith("Z"):
            try:
                d = dt.datetime.strptime(s, plain + ".%fZ")
            except ValueError:
                d = dt.datetime.strptime(s, plain + "Z")
            return d.replace(tzinfo=dt.timezone.utc)
        try:
            return dt.datetime.fromisoformat(s)
        except ValueError:
            pass
        try:
            return dt.datetime.strptime(s, plain + ".%f")
        except ValueError:
            return dt.datetime.strptime(s, plain)

    @classmethod
    def convert_from_xml(cls, str_value):
        # A date that cannot be read becomes the start of 1970, as in the original.
        try:
            return cls._parse(str_value)
        except Exception:
            return dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)

    @classmethod
    def convert_to_xml(cls, value):
        # A time without a zone is local time.
        if value.tzinfo is None:
            value = value.astimezone()
        return value.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    @classmethod
    def validate(cls, value):
        if not isinstance(value, dt.datetime):
            raise TypeError("only a datetime.datetime object may be assigned, got '%s'" % value)


class ST_DecimalNumber(XsdInt):
    pass


class ST_DrawingElementId(XsdUnsignedInt):
    pass


class ST_HexColor(BaseStringType):
    @classmethod
    def convert_from_xml(cls, str_value):
        return ST_HexColorAuto.AUTO if str_value == "auto" else RGBColor.from_string(str_value)

    @classmethod
    def convert_to_xml(cls, value):
        return "%02X%02X%02X" % value

    @classmethod
    def validate(cls, value):
        if not isinstance(value, RGBColor):
            raise ValueError("rgb color value must be RGBColor object, got %s %s" % (type(value), value))


class ST_HexColorAuto(XsdStringEnumeration):
    AUTO = "auto"
    _members = (AUTO,)


class ST_HpsMeasure(XsdUnsignedLong):
    """Half points."""

    @classmethod
    def convert_from_xml(cls, str_value):
        if "m" in str_value or "n" in str_value or "p" in str_value:
            return ST_UniversalMeasure.convert_from_xml(str_value)
        return Pt(int(str_value) / 2.0)

    @classmethod
    def convert_to_xml(cls, value):
        return str(int(Emu(value).pt * 2))


class ST_Merge(XsdStringEnumeration):
    CONTINUE = "continue"
    RESTART = "restart"
    _members = (CONTINUE, RESTART)


class ST_OnOff(XsdBoolean):
    _true = ("1", "true", "on")
    _false = ("0", "false", "off")
    _wanted = "'1', '0', 'true', 'false', 'on', or 'off'"


class ST_RelationshipId(XsdString):
    pass


class ST_SignedTwipsMeasure(XsdInt):
    @classmethod
    def convert_from_xml(cls, str_value):
        if _has_unit(str_value):
            return ST_UniversalMeasure.convert_from_xml(str_value)
        return Twips(int(round(float(str_value))))

    @classmethod
    def convert_to_xml(cls, value):
        return str(Emu(value).twips)


class ST_String(XsdString):
    pass


class ST_TwipsMeasure(XsdUnsignedLong):
    @classmethod
    def convert_from_xml(cls, str_value):
        if _has_unit(str_value):
            return ST_UniversalMeasure.convert_from_xml(str_value)
        return Twips(int(str_value))

    @classmethod
    def convert_to_xml(cls, value):
        return str(Emu(value).twips)


class ST_UniversalMeasure(BaseSimpleType):
    """A number with a unit, such as `2.5cm`."""

    _emus = {"mm": 36000, "cm": 360000, "in": 914400, "pt": 12700, "pc": 152400, "pi": 152400}

    @classmethod
    def convert_from_xml(cls, str_value):
        quantity = float(str_value[:-2])
        return Emu(int(round(quantity * cls._emus[str_value[-2:]])))


class ST_VerticalAlignRun(XsdStringEnumeration):
    BASELINE = "baseline"
    SUPERSCRIPT = "superscript"
    SUBSCRIPT = "subscript"
    _members = (BASELINE, SUPERSCRIPT, SUBSCRIPT)
