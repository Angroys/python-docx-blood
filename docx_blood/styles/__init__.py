"""Styles."""


class BabelFish:
    """Translates between the style names Word shows and the ones it stores."""

    style_aliases = tuple(
        (name, name.lower()) for name in ["Caption", "Footer", "Header"] + ["Heading %d" % n for n in range(1, 10)]
    )
    internal_style_names = dict(style_aliases)
    ui_style_names = {stored: shown for shown, stored in style_aliases}

    @classmethod
    def ui2internal(cls, ui_style_name):
        return cls.internal_style_names.get(ui_style_name, ui_style_name)

    @classmethod
    def internal2ui(cls, internal_style_name):
        return cls.ui_style_names.get(internal_style_name, internal_style_name)
