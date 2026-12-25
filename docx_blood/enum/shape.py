"""Enumerations about shapes."""

import enum


class WD_INLINE_SHAPE_TYPE(enum.Enum):
    CHART = 12
    LINKED_PICTURE = 4
    PICTURE = 3
    SMART_ART = 15
    NOT_IMPLEMENTED = -6


WD_INLINE_SHAPE = WD_INLINE_SHAPE_TYPE
