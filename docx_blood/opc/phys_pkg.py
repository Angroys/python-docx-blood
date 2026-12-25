"""Reading and writing the files of a package: a zip file, or a folder to read from."""

import os
import time
import warnings
from zipfile import ZIP_DEFLATED, ZipFile, is_zipfile

from .. import _native as N
from .._native import A, GONE
from .exceptions import PackageNotFoundError
from .packuri import CONTENT_TYPES_URI


class PhysPkgReader:
    """Makes the reader that suits a path or an open file."""

    def __new__(cls, pkg_file):
        kind = _ZipPkgReader
        if isinstance(pkg_file, str):
            if os.path.isdir(pkg_file):
                kind = _DirPkgReader
            elif not is_zipfile(pkg_file):
                raise PackageNotFoundError("Package not found at '%s'" % pkg_file)
        return super().__new__(kind)

    @property
    def content_types_xml(self):
        return self.blob_for(CONTENT_TYPES_URI)

    def rels_xml_for(self, source_uri):
        """The relationships of a part, or None if it has none."""
        try:
            return self.blob_for(source_uri.rels_uri)
        except self._missing:
            return None


class PhysPkgWriter:
    """Makes a writer for a path or an open file."""

    def __new__(cls, pkg_file):
        return super().__new__(_ZipPkgWriter)


class _DirPkgReader(PhysPkgReader):
    """Reads a package that was unpacked into a folder."""

    _missing = OSError

    def __init__(self, path):
        self._path = os.path.abspath(path)

    def blob_for(self, pack_uri):
        with open(os.path.join(self._path, pack_uri.membername), "rb") as f:
            return f.read()

    def close(self):
        pass


def _contents(pkg_file):
    """All bytes of a path or a file that can seek, or None."""
    if isinstance(pkg_file, (str, os.PathLike)):
        with open(pkg_file, "rb") as f:
            return f.read()
    try:
        at = pkg_file.tell()
        pkg_file.seek(0)
        data = pkg_file.read()
        pkg_file.seek(at)
    except (AttributeError, OSError, ValueError):
        return None
    return data if isinstance(data, bytes) else None


class _ZipPkgReader(PhysPkgReader):
    """Reads a zip file with Blood. An archive that Blood finds damaged or unusual goes to `zipfile`, which knows more
    kinds and has the errors that users of the original expect."""

    _missing = KeyError

    def __init__(self, pkg_file):
        self._zip = None
        self._file = pkg_file
        self._data = data = _contents(pkg_file)
        listing = None if data is None else N.zip_list(A, data, len(data))
        if listing is None:
            self._data = None
            self._zip = ZipFile(pkg_file, "r")
            return
        self._entries = {}
        fields = N.refs(listing)
        for i in range(0, len(fields), 7):
            at, name, name_len, *rest = fields[i : i + 7]
            self._entries[data[name : name + name_len].decode("ascii")] = (at, *rest)

    @property
    def _zipf(self):
        """The archive as a `ZipFile`."""
        if self._zip is None:
            self._zip = ZipFile(self._file, "r")
        return self._zip

    def blob_for(self, pack_uri):
        name = pack_uri.membername
        if self._zip is None:
            if name not in self._entries:
                raise KeyError("There is no item named %r in the archive" % name)
            blob = N.zip_read(A, self._data, len(self._data), *self._entries[name])
            if blob is not None:
                return blob
        return self._zipf.read(name)

    def close(self):
        self._data = None
        self._entries = {}
        if self._zip is not None:
            self._zip.close()


class _ZipPkgWriter(PhysPkgWriter):
    """Writes a zip file. Blood packs the parts; the file is written when the package is closed."""

    def __init__(self, pkg_file):
        self._zip = None
        self._h = 0
        self._own = isinstance(pkg_file, (str, os.PathLike))
        if self._own:
            self._file = open(pkg_file, "w+b")
        else:
            self._file = pkg_file
            try:
                start = pkg_file.tell()
            except (AttributeError, OSError):
                start = None
            if start != 0:
                # `zipfile` knows how to write in the middle of a file, and to one that cannot tell where it is.
                self._zip = ZipFile(pkg_file, "w", compression=ZIP_DEFLATED)
                return
        self._names = set()
        self._h = N.zip_new()

    @property
    def _zipf(self):
        raise AttributeError("python-docx-blood writes the archive itself, so there is no ZipFile")

    def write(self, pack_uri, blob):
        name = pack_uri.membername
        if self._zip is not None:
            self._zip.writestr(name, blob)
            return
        if isinstance(blob, str):
            blob = blob.encode("utf-8")
        if name in self._names:
            warnings.warn("Duplicate name: %r" % name, stacklevel=3)
        self._names.add(name)
        t = time.localtime(time.time())
        stamp = (((t[0] - 1980) << 9 | t[1] << 5 | t[2]) << 16) | t[3] << 11 | t[4] << 5 | t[5] // 2
        blob = bytes(blob)
        n = name.encode("utf-8")
        if N.zip_add(self._h, n, len(n), blob, len(blob), stamp) == GONE:
            raise MemoryError("the package is too large")

    def close(self):
        if self._zip is not None:
            self._zip.close()
            return
        if not self._h:
            return
        h, self._h = self._h, 0
        try:
            self._file.write(N.zip_end(A, h))
            self._file.flush()
        finally:
            if self._own:
                self._file.close()

    def __del__(self):
        # Saving stopped half way.
        if self._h:
            N.zip_end(A, self._h)
            if self._own:
                self._file.close()
