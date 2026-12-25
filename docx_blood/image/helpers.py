"""Reads numbers and text from a binary file."""

from struct import Struct

from .exceptions import UnexpectedEndOfFileError

BIG_ENDIAN = ">"
LITTLE_ENDIAN = "<"


class StreamReader:
    """Reads values at places counted from `base_offset`."""

    def __init__(self, stream, byte_order, base_offset=0):
        self._stream = stream
        self._byte_order = LITTLE_ENDIAN if byte_order == LITTLE_ENDIAN else BIG_ENDIAN
        self._base_offset = base_offset

    def read(self, count):
        return self._stream.read(count)

    def read_byte(self, base, offset=0):
        return self._unpack("B", base, offset)

    def read_long(self, base, offset=0):
        return self._unpack(self._byte_order + "L", base, offset)

    def read_short(self, base, offset=0):
        return self._unpack(self._byte_order + "H", base, offset)

    def read_str(self, char_count, base, offset=0):
        return self._unpack("%ds" % char_count, base, offset).decode("UTF-8")

    def seek(self, base, offset=0):
        self._stream.seek(self._base_offset + base + offset)

    def tell(self):
        return self._stream.tell()

    def _unpack(self, form, base, offset):
        s = Struct(form)
        self.seek(base, offset)
        data = self._stream.read(s.size)
        if len(data) < s.size:
            raise UnexpectedEndOfFileError
        return s.unpack(data)[0]
