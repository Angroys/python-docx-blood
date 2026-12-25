"""The styles of a document."""

from warnings import warn

from ..shared import ElementProxy
from . import BabelFish
from .latent import LatentStyles
from .style import BaseStyle, StyleFactory


class Styles(ElementProxy):
    """The styles, by name."""

    def __init__(self, styles):
        super().__init__(styles)

    def __contains__(self, name):
        stored = BabelFish.ui2internal(name)
        return any(style.name_val == stored for style in self._element.style_lst)

    def __getitem__(self, key):
        e = self._element.get_by_name(BabelFish.ui2internal(key))
        if e is None:
            e = self._element.get_by_id(key)
            if e is None:
                raise KeyError("no style with name '%s'" % key)
            warn(
                "style lookup by style_id is deprecated. Use style name as key instead.",
                UserWarning,
                stacklevel=2,
            )
        return StyleFactory(e)

    def __iter__(self):
        return (StyleFactory(style) for style in self._element.style_lst)

    def __len__(self):
        return len(self._element.style_lst)

    def add_style(self, name, style_type, builtin=False):
        stored = BabelFish.ui2internal(name)
        if stored in self:
            raise ValueError("document already contains style '%s'" % name)
        return StyleFactory(self._element.add_style_of_type(stored, style_type, builtin))

    def default(self, style_type):
        """The default style of a type, or None."""
        e = self._element.default_for(style_type)
        return None if e is None else StyleFactory(e)

    def get_by_id(self, style_id, style_type):
        """The style with an id and type, or the default of the type."""
        return self.default(style_type) if style_id is None else self._get_by_id(style_id, style_type)

    def get_style_id(self, style_or_name, style_type):
        """The id of a style, or None for None and for the default style."""
        if style_or_name is None:
            return None
        if isinstance(style_or_name, BaseStyle):
            return self._get_style_id_from_style(style_or_name, style_type)
        return self._get_style_id_from_name(style_or_name, style_type)

    @property
    def latent_styles(self):
        return LatentStyles(self._element.get_or_add_latentStyles())

    def _get_by_id(self, style_id, style_type):
        e = self._element.get_by_id(style_id) if style_id else None
        if e is None or e.type != style_type:
            return self.default(style_type)
        return StyleFactory(e)

    def _get_style_id_from_name(self, style_name, style_type):
        return self._get_style_id_from_style(self[style_name], style_type)

    def _get_style_id_from_style(self, style, style_type):
        if style.type != style_type:
            raise ValueError("assigned style is type %s, need type %s" % (style.type, style_type))
        return None if style == self.default(style_type) else style.style_id
