"""Element classes for styles."""

from .. import _native as N
from .._etree import wrap
from ..enum.style import WD_STYLE_TYPE
from .simpletypes import ST_DecimalNumber, ST_OnOff, ST_String
from .xmlchemy import (
    BaseOxmlElement,
    OptionalAttribute,
    RequiredAttribute,
    ZeroOrMore,
    ZeroOrOne,
    value_property,
)


def styleId_from_name(name):
    """The id Word gives a style: `heading 1` is `Heading1`, others lose their blanks."""
    return _IDS.get(name, name).replace(" ", "")


_IDS = {name: name.capitalize() for name in ["caption"] + ["heading %d" % n for n in range(1, 10)]}


def _lookup(e, child, sub, attr, value):
    v = value.encode("utf-8")
    return wrap(e._t, N.lookup(e._t.h, e._i, child, len(child), sub, len(sub), attr, len(attr), v, len(v)))


class CT_LatentStyles(BaseOxmlElement):
    """`w:latentStyles`: how Word treats the built-in styles the document does not define."""

    lsdException = ZeroOrMore("w:lsdException", successors=())
    count = OptionalAttribute("w:count", ST_DecimalNumber)
    defLockedState = OptionalAttribute("w:defLockedState", ST_OnOff)
    defQFormat = OptionalAttribute("w:defQFormat", ST_OnOff)
    defSemiHidden = OptionalAttribute("w:defSemiHidden", ST_OnOff)
    defUIPriority = OptionalAttribute("w:defUIPriority", ST_DecimalNumber)
    defUnhideWhenUsed = OptionalAttribute("w:defUnhideWhenUsed", ST_OnOff)

    def bool_prop(self, attr_name):
        value = getattr(self, attr_name)
        return False if value is None else value

    def get_by_name(self, name):
        if type(name) is str and '\"' not in name and name.isprintable():
            return _lookup(self, b"w:lsdException", b"", b"w:name", name)
        return next(iter(self.xpath('w:lsdException[@w:name="%s"]' % name)), None)

    def set_bool_prop(self, attr_name, value):
        setattr(self, attr_name, bool(value))


class CT_LsdException(BaseOxmlElement):
    """`w:lsdException`, one latent style."""

    locked = OptionalAttribute("w:locked", ST_OnOff)
    name = RequiredAttribute("w:name", ST_String)
    qFormat = OptionalAttribute("w:qFormat", ST_OnOff)
    semiHidden = OptionalAttribute("w:semiHidden", ST_OnOff)
    uiPriority = OptionalAttribute("w:uiPriority", ST_DecimalNumber)
    unhideWhenUsed = OptionalAttribute("w:unhideWhenUsed", ST_OnOff)

    def delete(self):
        self.getparent().remove(self)

    def on_off_prop(self, attr_name):
        return getattr(self, attr_name)

    def set_on_off_prop(self, attr_name, value):
        setattr(self, attr_name, value)


def _switch(name):
    """A property that is False without its element; anything true adds it anew."""
    tag = "w:" + name

    def getter(self):
        e = getattr(self, name)
        return False if e is None else e.val

    def setter(self, value):
        self.remove_all(tag)
        if bool(value):
            e = getattr(self, "_add_" + name)()
            if name != "qFormat":
                e.val = value

    return property(getter, setter)


class CT_Style(BaseOxmlElement):
    """`w:style`."""

    name = ZeroOrOne("w:name", None)
    basedOn = ZeroOrOne("w:basedOn", None)
    next = ZeroOrOne("w:next", None)
    uiPriority = ZeroOrOne("w:uiPriority", None)
    semiHidden = ZeroOrOne("w:semiHidden", None)
    unhideWhenUsed = ZeroOrOne("w:unhideWhenUsed", None)
    qFormat = ZeroOrOne("w:qFormat", None)
    locked = ZeroOrOne("w:locked", None)
    pPr = ZeroOrOne("w:pPr", None)
    rPr = ZeroOrOne("w:rPr", None)
    type = OptionalAttribute("w:type", WD_STYLE_TYPE)
    styleId = OptionalAttribute("w:styleId", ST_String)
    default = OptionalAttribute("w:default", ST_OnOff)
    customStyle = OptionalAttribute("w:customStyle", ST_OnOff)

    basedOn_val = value_property("w:basedOn", "w:val", ST_String)
    name_val = value_property("w:name", "w:val", ST_String, fresh=True)
    uiPriority_val = value_property("w:uiPriority", "w:val", ST_DecimalNumber, fresh=True)
    locked_val = _switch("locked")
    qFormat_val = _switch("qFormat")
    semiHidden_val = _switch("semiHidden")
    unhideWhenUsed_val = _switch("unhideWhenUsed")

    def _sibling(self, e):
        return None if e is None else self.getparent().get_by_id(e.val)

    @property
    def base_style(self):
        return self._sibling(self.basedOn)

    @property
    def next_style(self):
        return self._sibling(self.next)

    def delete(self):
        self.getparent().remove(self)


class CT_Styles(BaseOxmlElement):
    """`w:styles`."""

    latentStyles = ZeroOrOne("w:latentStyles", None)
    style = ZeroOrMore("w:style", successors=())

    def add_style_of_type(self, name, style_type, builtin):
        style = self.add_style()
        style.type = style_type
        style.customStyle = None if builtin else True
        style.styleId = styleId_from_name(name)
        style.name_val = name
        return style

    def default_for(self, style_type):
        """The last style of a type that says it is the default."""
        found = [s for s in self._iter_styles() if s.type == style_type and s.default]
        return found[-1] if found else None

    def get_by_id(self, styleId):
        if type(styleId) is str and '\"' not in styleId and styleId.isprintable():
            return _lookup(self, b"w:style", b"", b"w:styleId", styleId)
        return next(iter(self.xpath('w:style[@w:styleId="%s"]' % (styleId,))), None)

    def get_by_name(self, name):
        if type(name) is str and '\"' not in name and name.isprintable():
            return _lookup(self, b"w:style", b"w:name", b"w:val", name)
        return next(iter(self.xpath('w:style[w:name/@w:val="%s"]' % name)), None)

    def _iter_styles(self):
        return iter(self.style_lst)
