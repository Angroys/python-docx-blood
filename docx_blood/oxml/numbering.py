"""Element classes for numbered lists."""

from .parser import OxmlElement
from .shared import CT_DecimalNumber
from .simpletypes import ST_DecimalNumber
from .xmlchemy import BaseOxmlElement, OneAndOnlyOne, RequiredAttribute, ZeroOrMore, ZeroOrOne


class CT_Num(BaseOxmlElement):
    """`w:num`, a list that uses an abstract definition."""

    abstractNumId = OneAndOnlyOne("w:abstractNumId")
    lvlOverride = ZeroOrMore("w:lvlOverride")
    numId = RequiredAttribute("w:numId", ST_DecimalNumber)

    def add_lvlOverride(self, ilvl):
        return self._add_lvlOverride(ilvl=ilvl)

    @classmethod
    def new(cls, num_id, abstractNum_id):
        num = OxmlElement("w:num")
        num.numId = num_id
        num.append(CT_DecimalNumber.new("w:abstractNumId", abstractNum_id))
        return num


class CT_NumLvl(BaseOxmlElement):
    """`w:lvlOverride`."""

    startOverride = ZeroOrOne("w:startOverride", None)
    ilvl = RequiredAttribute("w:ilvl", ST_DecimalNumber)

    def add_startOverride(self, val):
        return self._add_startOverride(val=val)


class CT_NumPr(BaseOxmlElement):
    """`w:numPr`, the list and level of a paragraph."""

    ilvl = ZeroOrOne("w:ilvl", None)
    numId = ZeroOrOne("w:numId", None)


class CT_Numbering(BaseOxmlElement):
    """`w:numbering`."""

    num = ZeroOrMore("w:num", None)

    def add_num(self, abstractNum_id):
        return self._insert_num(CT_Num.new(self._next_numId, abstractNum_id))

    def num_having_numId(self, numId):
        found = self.xpath('./w:num[@w:numId="%d"]' % numId)
        if not found:
            raise KeyError("no <w:num> element with numId %d" % numId)
        return found[0]

    @property
    def _next_numId(self):
        """The lowest number that is not taken."""
        taken = {int(s) for s in self.xpath("./w:num/@w:numId")}
        n = 1
        while n in taken:
            n += 1
        return n
