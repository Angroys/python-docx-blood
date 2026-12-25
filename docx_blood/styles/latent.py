"""How Word treats built-in styles that a document does not define."""

from .._proxy import through
from ..shared import ElementProxy
from . import BabelFish


def _switch(name, doc):
    def getter(self):
        return self._element.bool_prop(name)

    def setter(self, value):
        self._element.set_bool_prop(name, value)

    return property(getter, setter, None, doc)


def _tristate(name, doc):
    def getter(self):
        return self._element.on_off_prop(name)

    def setter(self, value):
        self._element.set_on_off_prop(name, value)

    return property(getter, setter, None, doc)


class LatentStyles(ElementProxy):
    """The latent styles, by name, and the defaults for those that are not listed."""

    def __getitem__(self, key):
        e = self._element.get_by_name(BabelFish.ui2internal(key))
        if e is None:
            raise KeyError("no latent style with name '%s'" % key)
        return _LatentStyle(e)

    def __iter__(self):
        return (_LatentStyle(e) for e in self._element.lsdException_lst)

    def __len__(self):
        return len(self._element.lsdException_lst)

    def add_latent_style(self, name):
        e = self._element.add_lsdException()
        e.name = BabelFish.ui2internal(name)
        return _LatentStyle(e)

    default_priority = through("_element", "defUIPriority", "The place in the list of styles, or None.")
    default_to_hidden = _switch("defSemiHidden", "Whether styles are hidden.")
    default_to_locked = _switch("defLockedState", "Whether styles are locked.")
    default_to_quick_style = _switch("defQFormat", "Whether styles are in the gallery.")
    default_to_unhide_when_used = _switch("defUnhideWhenUsed", "Whether a style shows once it is used.")
    load_count = through("_element", "count", "How many built-in styles Word knew, or None.")


class _LatentStyle(ElementProxy):
    """What a latent style has different from the defaults. None means the default."""

    def delete(self):
        self._element.delete()
        self._element = None

    hidden = _tristate("semiHidden", "Whether the style is hidden.")
    locked = _tristate("locked", "Whether the style is locked.")
    quick_style = _tristate("qFormat", "Whether the style is in the gallery.")
    unhide_when_used = _tristate("unhideWhenUsed", "Whether the style shows once it is used.")
    priority = through("_element", "uiPriority", "The place in the list of styles.")

    @property
    def name(self):
        return BabelFish.internal2ui(self._element.name)
