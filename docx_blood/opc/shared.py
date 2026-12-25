"""Things that several modules of the package need."""


class CaseInsensitiveDict(dict):
    """A dict whose keys are kept in lower case."""

    def __contains__(self, key):
        return super().__contains__(key.lower())

    def __getitem__(self, key):
        return super().__getitem__(key.lower())

    def __setitem__(self, key, value):
        super().__setitem__(key.lower(), value)


def cls_method_fn(cls, method_name):
    return getattr(cls, method_name)
