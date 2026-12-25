"""The element class of the document settings."""

from .xmlchemy import BaseOxmlElement, ZeroOrOne


class CT_Settings(BaseOxmlElement):
    """`w:settings`."""

    evenAndOddHeaders = ZeroOrOne("w:evenAndOddHeaders", None)

    @property
    def evenAndOddHeaders_val(self):
        e = self.evenAndOddHeaders
        return False if e is None else e.val

    @evenAndOddHeaders_val.setter
    def evenAndOddHeaders_val(self, value):
        if value is None or value is False:
            self._remove_evenAndOddHeaders()
        else:
            self.get_or_add_evenAndOddHeaders().val = value
