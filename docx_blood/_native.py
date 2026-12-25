"""Loads the Blood library with ctypes and names its functions."""

import ctypes as C
import os
import sys

_NAME = {"darwin": "libdx.dylib", "win32": "dx.dll"}.get(sys.platform, "libdx.so")
_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), _NAME)
if not os.path.exists(_PATH):
    raise ImportError("%s is missing: run build.sh first" % _PATH)

# PyDLL keeps the GIL: the library makes Python strings itself.
_lib = C.PyDLL(_PATH)


class _Api(C.Structure):
    _fields_ = [(n, C.c_uint64) for n in ("str_new", "bytes_new", "incref", "none")]


def _address(name):
    return C.cast(getattr(C.pythonapi, name), C.c_void_p).value


_api = _Api(_address("PyUnicode_FromStringAndSize"), _address("PyBytes_FromStringAndSize"), _address("Py_IncRef"), id(None))
A = C.byref(_api)

_P, _S, _H, _I, _N = C.c_void_p, C.c_char_p, C.c_uint64, C.c_uint32, C.c_size_t
_O = C.py_object


def _fn(name, result, *args):
    f = getattr(_lib, "dx_" + name)
    f.restype = result
    f.argtypes = args
    return f


new = _fn("new", _H)
free = _fn("free", _I, _H)
parse = _fn("parse", _H, _H, _S, _N, _I)
error = _fn("error", _O, _P, _H)
write = _fn("write", _O, _P, _H, _I, _I, _I, _I)
xpath = _fn("xpath", _O, _P, _H, _I, _S, _N, _S, _N)
rel = _fn("rel", _H, _H, _I, _I)
kids = _fn("kids", _O, _P, _H, _I, _S, _N)
all_nodes = _fn("all", _O, _P, _H, _I)
first = _fn("first", _H, _H, _I, _S, _N)
loose = _fn("loose", _H, _H, _S, _N, _S, _N)
make = _fn("make", _H, _H, _I, _S, _N)
put = _fn("put", _H, _H, _I, _I, _I)
unlink = _fn("unlink", _H, _H, _I)
drop = _fn("drop", _H, _H, _I, _S, _N)
clear = _fn("clear", _H, _H, _I, _S, _N)
take = _fn("take", _O, _P, _H, _H, _I)
text = _fn("text", _O, _P, _H, _I, _I)
set_text = _fn("set_text", _H, _H, _I, _I, _S, _N, _I)
get = _fn("get", _O, _P, _H, _I, _S, _N, _S, _N)
set = _fn("set", _H, _H, _I, _S, _N, _S, _N, _S, _N)
delete = _fn("del", _H, _H, _I, _S, _N, _S, _N)
walk = _fn("walk", _H, _H, _I, _S, _N, _I)
attrs = _fn("attrs", _O, _P, _H, _I)
nsmap = _fn("nsmap", _O, _P, _H, _I)
name = _fn("name", _O, _P, _H, _I)
words = _fn("words", _O, _P, _H, _I, _I)
run_text = _fn("run_text", _H, _H, _I, _S, _N)
listing = _fn("list", _O, _P, _H, _I, _I)
fill_table = _fn("fill_table", _H, _H, _I, _H, _H, _S, _N)
lookup = _fn("lookup", _H, _H, _I, _S, _N, _S, _N, _S, _N, _S, _N)
next_id = _fn("next_id", _H, _H, _I)
sequences = _fn("sequences", _O, _P)
zip_list = _fn("zip_list", _O, _P, _S, _N)
zip_read = _fn("zip_read", _O, _P, _S, _N, _H, _H, _H, _I, _I)
zip_new = _fn("zip_new", _H)
zip_add = _fn("zip_add", _H, _H, _S, _N, _S, _N, _H)
zip_end = _fn("zip_end", _O, _P, _H)
image = _fn("image", _I, _S, _N, C.POINTER(C.c_uint64), _N)

GONE = 0xFFFFFFFFFFFFFFFF


def refs(data):
    """The node references in a result."""
    return memoryview(data).cast("Q").tolist()
