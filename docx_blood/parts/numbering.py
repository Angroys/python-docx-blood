"""The part with the definitions of numbered lists."""

from ..opc.part import XmlPart
from ..shared import lazyproperty


class NumberingPart(XmlPart):
    @classmethod
    def new(cls):
        raise NotImplementedError

    @lazyproperty
    def numbering_definitions(self):
        return _NumberingDefinitions(self._element)


class _NumberingDefinitions:
    def __init__(self, numbering_elm):
        self._numbering = numbering_elm

    def __len__(self):
        return len(self._numbering.num_lst)
