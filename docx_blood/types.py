"""Kinds of objects, for type hints."""

from typing import Protocol


class ProvidesStoryPart(Protocol):
    """Has a `part` that is a story, which can find styles and images."""

    @property
    def part(self): ...


class ProvidesXmlPart(Protocol):
    """Has a `part` with XML."""

    @property
    def part(self): ...
