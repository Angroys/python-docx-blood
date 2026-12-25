"""Does the same random things with python-docx-blood and with the original, and compares everything that comes back.

    python tests/compare.py [rounds] [seed]

Needs python-docx (and the folder of this package on the path). Each round opens a document, then reads, assigns and
calls whatever the objects offer, with ordinary and odd values, and compares results, errors and the saved files.

Settings from the environment: DOCX_FILES (files to open, a pattern), SHOW (how many differences to print), TRAIL (how
many steps before a difference to print), EACH=1 (compare the XML after every step), XML=1 (print the XML).
"""

import datetime
import enum
import glob
import inspect
import io
import os
import random
import re
import sys
import types
import warnings
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
warnings.simplefilter("ignore")

import docx  # noqa: E402
import docx.oxml.xmlchemy  # noqa: E402

import docx_blood  # noqa: E402
import docx_blood.oxml.xmlchemy  # noqa: E402

A, B = docx, docx_blood
ELEMENT = (docx.oxml.xmlchemy.BaseOxmlElement, docx_blood.oxml.xmlchemy.BaseOxmlElement)


def twin(name):
    """The same thing of both packages."""
    module, _, item = name.rpartition(".")
    return tuple(getattr(__import__(p + module, fromlist=["x"]), item) for p in ("docx.", "docx_blood."))


def png(w, h, dpm=0):
    import struct
    import zlib

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    phys = chunk(b"pHYs", struct.pack(">IIB", dpm, dpm, 1)) if dpm else b""
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + phys + chunk(b"IEND", b"")


def both(v):
    return v, v


enums = [twin("enum." + n) for n in (
    "text.WD_ALIGN_PARAGRAPH text.WD_BREAK text.WD_COLOR_INDEX text.WD_LINE_SPACING text.WD_TAB_ALIGNMENT"
    " text.WD_TAB_LEADER text.WD_UNDERLINE section.WD_ORIENTATION section.WD_SECTION section.WD_HEADER_FOOTER"
    " table.WD_CELL_VERTICAL_ALIGNMENT table.WD_ROW_HEIGHT_RULE table.WD_TABLE_ALIGNMENT table.WD_TABLE_DIRECTION"
    " style.WD_STYLE_TYPE dml.MSO_THEME_COLOR"
).split()]
lengths = [twin("shared." + n) for n in ("Pt", "Inches", "Cm", "Emu", "Twips", "Mm")]
RGB = twin("shared.RGBColor")

STRINGS = [
    "", "a", "Heading 1", "heading 1", "Normal", "Table Grid", "List Bullet", "tab\there", "line\nbreak\r\n", " lead", "trail ",
    "\u00e9\u4e2d\U0001f600", "x\x00y", "x\x0by", "\ud800", "a" * 300, "<&>\"'", "w:p", "w:nope", "//w:p", "{x}y", "a b", "rId1",
    "]]>", "\ufffe", "\u2028", "0", "-1", "12pt", "auto", "FF0000", "Emphasis", "Quote", "1.5", "\xa0", "/word/x.xml",
]
NUMBERS = [0, 1, 2, 3, 5, -1, -3, 7, 100, 12700, 914400, 2**31 - 1, 2**31, -(2**31), 2**63, 1.5, 0.0, -0.5, 1e30, float("nan")]


def value(r, pairs):
    """A random argument for both sides."""
    k = r.randrange(14)
    if k < 3:
        return both(r.choice(STRINGS))
    if k < 5:
        return both(r.choice(NUMBERS))
    if k == 5:
        return both(r.choice([True, False]))
    if k == 6:
        return both(None)
    if k < 9:
        a, b = r.choice(enums)
        name = r.choice(list(a.__members__))
        return a[name], b[name]
    if k == 9:
        a, b = r.choice(lengths)
        n = r.choice([0, 1, 12, 1.5, -3, 100, 0.1])
        return a(n), b(n)
    if k == 10:
        c = [r.randrange(256) for _ in range(3)]
        return RGB[0](*c), RGB[1](*c)
    if k == 11:
        return both(datetime.datetime(2020, 2, 29, 12, 30, 5, r.choice([0, 5]), r.choice([None, datetime.timezone.utc])))
    if k == 12:
        blob = r.choice([png(10, 20), png(300, 5, 5000), b"junk", b"", b"GIF89a\x05\x00\x07\x00"])
        return io.BytesIO(blob), io.BytesIO(blob)
    return r.choice(pairs)


def clean(s):
    """Without the addresses that `str` puts in the text of objects."""
    return re.sub(r"0x[0-9a-f]+|id: \d+", "ADDRESS", str(s).replace("docx_blood", "docx"))


def near(x, y):
    """Both texts around the first difference."""
    i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
    return x[max(0, i - 150) : i + 200], y[max(0, i - 150) : i + 200]


def text_of(e):
    s = "%s: %s" % (type(e).__name__, e)
    s = s.replace("docx_blood", "docx").replace("lxml.etree._Element", "ELEMENT").replace("an element of docx", "ELEMENT")
    return re.sub(r"0x[0-9a-f]+|id: \d+|id='\d+'", "ADDRESS", s)


def plain(v, depth=0):
    """A value in a form that can be compared."""
    if v is None or isinstance(v, (bool, bytes)):
        return v
    if isinstance(v, enum.Enum):
        return "%s.%s" % (type(v).__name__, v.name)
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, (int, str)):
        return re.sub(r"0x[0-9a-f]+|id: \d+", "ADDRESS", (type(v).__name__ if not v.__class__.__name__.startswith("_Elem") else "str") + ":" + str(v).replace("docx_blood", "docx"))
    if isinstance(v, ELEMENT):
        return "ELEMENT " + str(v.xml)
    if isinstance(v, (list, tuple)) and depth < 3:
        return [plain(x, depth + 1) for x in v]
    if isinstance(v, dict) and depth < 3:
        return [(plain(k, 3), plain(x, 3)) for k, x in v.items()]
    if isinstance(v, datetime.datetime):
        return str(v)
    return type(v).__name__


def show(v):
    try:
        return repr(v)[:60]
    except Exception:
        return type(v).__name__


def attempt(f):
    try:
        v = f()
        if isinstance(v, (types.GeneratorType, type(iter([])))) or type(v).__name__ in ("ElementChildIterator", "ElementDepthFirstIterator"):
            v = [x for x, _ in zip(v, range(2000))]
        return v, None
    except (Exception, RecursionError) as e:
        return None, text_of(e)


# Words of lxml or Python that say the same thing in another way.
SAME = [
    (re.compile(r"ELEMENT, got (_?\w+)\)"), r"ELEMENT)"),
]

SKIP = set(
    "save part package open load unmarshal after_unmarshal before_marshal new_pic_inline default new element sha1 blob "
    "xml parts iter_parts register nsmap image_parts _package".split()
)


def names_of(a, inner):
    out = []
    for n in dir(type(a)):
        if n in SKIP or n.startswith("__"):
            continue
        if n.startswith("_") and not (inner and n.startswith("_add_")):
            continue
        if isinstance(a, ELEMENT) and not any(n in vars(c) for c in type(a).__mro__ if c.__module__.startswith("docx")):
            continue
        out.append(n)
    return out


def dumped(doc):
    f = io.BytesIO()
    doc.save(f)
    z = zipfile.ZipFile(f)
    assert z.testzip() is None
    out = {}
    for n in z.namelist():
        s = z.read(n)
        s = re.sub(rb'w:date="[^"]*"|(<dcterms:modified[^>]*>)[^<]*', rb"\1", s)
        out[n] = re.sub(rb"0x[0-9a-f]+|id: \d+", b"ADDRESS", s.replace(b"docx_blood", b"docx"))
    return out, z.namelist(), f.getvalue()


def round_(seed, path, steps, log):
    r = random.Random(seed)
    pairs = [(A.Document(path), B.Document(path))]
    root = pairs[0]
    checks = 0
    trail = []
    for _ in range(steps):
        a, b = r.choice(pairs[-60:]) if r.random() < 0.8 else r.choice(pairs)
        if a is None or type(a).__name__ != type(b).__name__:
            continue
        names = names_of(a, True)
        extra = [n for n in ("__len__", "__getitem__", "__iter__", "__contains__", "__delitem__") if hasattr(type(a), n)]
        if isinstance(a, ELEMENT):
            extra = []
            if r.random() < 0.15:
                # Moving elements about.
                extra = names = ["remove", "append", "insert", "addnext", "addprevious", "getparent", "getnext", "index", "get", "find", "text", "tail", "tag", "attrib"]
        if not names and not extra:
            continue
        n = r.choice(names + extra * 3)
        what = getattr(type(a), n, None)
        is_method = callable(what) and not isinstance(what, property)
        if n not in ("tag", "attrib", "text", "tail") and is_method:
            args = []
            try:
                params = list(inspect.signature(what).parameters.values())[1:]
                if isinstance(inspect.getattr_static(type(a), n), (classmethod, staticmethod)):
                    params = list(inspect.signature(what).parameters.values())
                low = sum(p.default is p.empty and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD) for p in params)
                high = sum(p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD) for p in params)
                count = r.randint(low, high)
            except (ValueError, TypeError):
                count = 1
            if n in ("get", "find", "index", "append", "remove", "addnext", "addprevious"):
                count = 1
            elif n in ("getparent", "getnext"):
                count = 0
            elif n == "insert":
                count = 2
            elif n == "xpath":
                count = 1
            for i in range(count):
                v = value(r, pairs)
                if n in ("append", "remove", "addnext", "addprevious") or (n == "insert" and i == 1):
                    els = [p for p in pairs if isinstance(p[0], ELEMENT)]
                    v = r.choice(els)
                if n == "insert" and i == 0:
                    v = both(r.randint(-3, 5))
                args.append(v)
            if n in ("add_table", "new_tbl"):
                args = [both(r.choice([0, 1, 2, 3, -1, "x", 2.5])) for _ in args[:2]] + args[2:]
            if n in ("next_partname",) or (n == "xpath" and not isinstance(args[0][0], str)):
                continue
            if any(isinstance(x[0], (int, float)) and abs(x[0]) > 10**6 for x in args) and n == "lxml":
                continue
            va, ea = attempt(lambda: getattr(a, n)(*[x[0] for x in args]))
            vb, eb = attempt(lambda: getattr(b, n)(*[x[1] for x in args]))
            did = "%s.%s(%s)" % (type(a).__name__, n, ", ".join(show(x[0]) for x in args))
        elif r.random() < 0.45 and not isinstance(inspect.getattr_static(type(a), n, None), types.FunctionType) and n not in ("tag", "attrib"):
            v = value(r, pairs)
            did = "%s.%s = %s" % (type(a).__name__, n, show(v[0]))
            va, ea = attempt(lambda: setattr(a, n, v[0]))
            vb, eb = attempt(lambda: setattr(b, n, v[1]))
        else:
            did = "%s.%s" % (type(a).__name__, n)
            va, ea = attempt(lambda: getattr(a, n))
            vb, eb = attempt(lambda: getattr(b, n))
        checks += 1
        trail.append(did)
        if os.environ.get("EACH"):
            # Finds the step after which something differs that no result shows yet.
            for x, y in pairs:
                x, y = getattr(x, "_element", x), getattr(y, "_element", y)
                if isinstance(x, ELEMENT) and clean(x.xml) != clean(y.xml):
                    log.append((did, *near(clean(x.xml), clean(y.xml)), (seed, path), trail[-6:]))
                    return checks
        pa, pb = plain(va), plain(vb)
        if pa != pb or ea != eb:
            if os.environ.get("XML"):
                for x in (a, b):
                    x = getattr(x, "_element", x)
                    print(did, getattr(x, "getparent", lambda: None)(), getattr(x, "xml", None))
            log.append((did, ea or str(pa)[:400], eb or str(pb)[:400], (seed, path), trail[-int(os.environ.get("TRAIL") or 6):]))
            if (ea is None) != (eb is None) or ea is None:
                return checks
        if va is None or isinstance(va, (str, bytes, int, float)):
            pass
        elif isinstance(va, (list, tuple)):
            for x, y in list(zip(va, vb))[:4] + list(zip(va, vb))[-2:]:
                if type(x).__module__.startswith("docx") and not isinstance(x, (int, str)):
                    pairs.append((x, y))
        elif type(va).__module__.startswith("docx"):
            pairs.append((va, vb))
        if os.environ.get("EACH"):
            for x, y in pairs:
                x, y = getattr(x, "_element", x), getattr(y, "_element", y)
                if isinstance(x, ELEMENT) and clean(x.xml) != clean(y.xml):
                    log.append((did + " result", *near(clean(x.xml), clean(y.xml)), (seed, path), trail[-6:]))
                    return checks
        if len(pairs) > 400:
            del pairs[1:200]
        if isinstance(a, ELEMENT) and ea is None and r.random() < 0.3:
            xa, xb = attempt(lambda: str(a.xml)), attempt(lambda: str(b.xml))
            checks += 1
            if xa != xb:
                log.append((did + " -> xml", str(xa)[:600], str(xb)[:600], (seed, path), trail[-int(os.environ.get("TRAIL") or 6):]))
                return checks
    da, ea = attempt(lambda: dumped(root[0]))
    db, eb = attempt(lambda: dumped(root[1]))
    checks += 1
    if ea != eb:
        log.append(("save", ea, eb, (seed, path), trail[-int(os.environ.get("TRAIL") or 6):]))
    elif ea is None:
        if da[1] != db[1]:
            log.append(("names", da[1], db[1], (seed, path), trail[-int(os.environ.get("TRAIL") or 6):]))
        for n in da[0]:
            checks += 1
            if da[0][n] != db[0].get(n):
                x, y = da[0][n], db[0].get(n) or b""
                i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
                log.append(("part " + n, x[max(0, i - 80) : i + 120], y[max(0, i - 80) : i + 120], (seed, path), trail[-int(os.environ.get("TRAIL") or 6):]))
    return checks


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    paths = sorted(glob.glob(os.environ.get("DOCX_FILES", "") or os.path.join(HERE, "*.docx"))) + [None]
    log, checks = [], 0
    for seed in range(first, first + rounds):
        checks += round_(seed, paths[seed % len(paths)], 300, log)
    kinds = {}
    for item in log:
        kinds.setdefault((re.sub(r"\(.*|=.*", "", item[0]), str(item[1])[:40], str(item[2])[:40]), []).append(item)
    for key, items in sorted(kinds.items(), key=lambda x: -len(x[1]))[: int(os.environ.get("SHOW", "25"))]:
        did, x, y, where, trail = items[0]
        print("%d x %s   %s\n    original: %s\n    blood:    %s" % (len(items), did, where, x, y))
        if os.environ.get("TRAIL"):
            print("    after", *trail, sep="\n      ")
    print("%d checks in %d rounds, %d differences" % (checks, rounds, len(log)))
    return 1 if log else 0


if __name__ == "__main__":
    sys.exit(main())
