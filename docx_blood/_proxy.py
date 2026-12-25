"""Makes properties that pass values on to the element of an object."""


def through(holder, name, doc=None, read_only=False):
    """A property for the attribute `name` of `self.<holder>`."""

    def getter(self):
        return getattr(getattr(self, holder), name)

    def setter(self, value):
        setattr(getattr(self, holder), name, value)

    return property(getter, None if read_only else setter, None, doc)


def through_child(child, name, doc=None):
    """A property for the attribute `name` of a properties element such as `w:rPr`. It is None without the element,
    which assigning adds."""

    def getter(self):
        e = getattr(self._element, child)
        return None if e is None else getattr(e, name)

    def setter(self, value):
        setattr(getattr(self._element, "get_or_add_" + child)(), name, value)

    return property(getter, setter, None, doc)
