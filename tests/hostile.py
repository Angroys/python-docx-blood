"""Opens damaged and hostile files with python-docx-blood and with the original.

    python tests/hostile.py [count] [seed]

Bytes are changed in the zip file itself or in the XML of its parts. Both have to give the same text, tables, styles
and saved parts, or both an error. A crash of the library would end this program.
"""

import collections
import glob
import io
import os
import random
import re
import sys
import warnings
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
warnings.simplefilter("ignore")

import docx  # noqa: E402

import docx_blood  # noqa: E402

BITS = [
    b"<", b">", b"/", b'"', b"'", b"&", b"&amp;", b"&#0;", b"&#x110000;", b"&lt;", b"&nope;", b"\0", b"\xff", b"\xc3", b"\xed\xa0\x80",
    b"<!--", b"-->", b"<![CDATA[", b"]]>", b"<?x", b"?>", b"<w:p>", b"</w:p>", b"<w:tbl>", b"<w:tc/>", b"<w:tr/>", b"<w:r><w:t>new</w:t></w:r>",
    b' w:val="x"', b' w:val=""', b' xmlns:w="urn:x"', b"<!DOCTYPE a [<!ENTITY b 'c'>]>", b"xml:space='preserve'", b"  ", b"\r\n", b"-1", b"99999999999999999999",
    b"<w:gridSpan w:val='3'/>", b"<w:vMerge/>", b"<w:gridSpan w:val='0'/>", b"<w:gridSpan w:val='99999'/>", b"w:body", b"\xef\xbb\xbf", "\u4e2d\U0001f600".encode(),
]


def damaged(r, data):
    s = bytearray(data)
    for _ in range(r.choice([1, 1, 1, 2, 5])):
        if not s:
            break
        at = r.randrange(len(s))
        k = r.randrange(6)
        if k == 0:
            s[at] = r.randrange(256)
        elif k == 1:
            del s[at : at + r.choice([1, 3, 50])]
        elif k == 2:
            s[at:at] = r.choice(BITS)
        elif k == 3:
            s[at:at] = s[at : at + r.choice([5, 60, 400])]
        elif k == 4:
            m = [x.start() for x in re.finditer(rb"[<>]", s)]
            if m:
                at = r.choice(m)
                s[at:at] = r.choice(BITS)
        elif r.random() < 0.2:
            del s[at:]
    return bytes(s)


def make(r, path):
    data = open(path, "rb").read()
    if r.random() < 0.35:
        return damaged(r, data)
    z = zipfile.ZipFile(io.BytesIO(data))
    names = z.namelist()
    f = io.BytesIO()
    likely = [n for n in names if n.endswith((".xml", ".rels")) and "theme" not in n]
    hit = r.choice(["word/document.xml"] * 4 + likely)
    with zipfile.ZipFile(f, "w", r.choice([zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED])) as out:
        for n in names:
            s = z.read(n)
            if n == hit:
                if r.random() < 0.05:
                    continue
                s = damaged(r, s)
            out.writestr(n, s)
    return f.getvalue()


def plain(e):
    return type(e).__name__, str(e).replace("docx_blood", "docx")


def look(m, data):
    """Everything there is to see in a file."""
    out = []

    def step(name, f):
        try:
            v = f()
        except RecursionError:
            v = "RecursionError"
        except Exception as e:
            v = plain(e)
        out.append((name, v))

    try:
        d = m.Document(io.BytesIO(data))
    except Exception as e:
        return [("open", plain(e))], True
    step("text", lambda: [p.text for p in d.paragraphs])
    step("runs", lambda: [[(r.text, r.bold, str(r.underline)) for r in p.runs] for p in d.paragraphs])
    step("styles", lambda: [p.style.name for p in d.paragraphs])
    step("format", lambda: [(str(p.alignment), p.paragraph_format.space_after) for p in d.paragraphs])
    step("cells", lambda: [[[c.text for c in w.cells] for w in t.rows] for t in d.tables])
    step("grid", lambda: [[[c.text for c in t.row_cells(i)] for i in range(len(t.rows))] for t in d.tables])
    step("order", lambda: [type(x).__name__ for x in d.iter_inner_content()])
    step("sections", lambda: [(s.page_width, s.left_margin, str(s.orientation), [type(x).__name__ for x in s.iter_inner_content()]) for s in d.sections])
    step("properties", lambda: [d.core_properties.author, str(d.core_properties.created), d.core_properties.revision])
    step("list of styles", lambda: [(s.name, str(s.type)) for s in d.styles])
    step("settings", lambda: d.settings.odd_and_even_pages_header_footer)

    def save():
        f = io.BytesIO()
        d.save(f)
        z = zipfile.ZipFile(f)
        return [(n, re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\1", z.read(n))) for n in z.namelist()]

    step("save", save)
    return out, False


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    paths = sorted(glob.glob(os.environ.get("DOCX_FILES", "") or os.path.join(HERE, "*.docx")))
    tally = collections.Counter()
    shown = collections.Counter()
    for n in range(seed, seed + count):
        r = random.Random(n)
        path = r.choice(paths)
        data = make(r, path)
        (a, bad_a), (b, bad_b) = look(docx, data), look(docx_blood, data)
        if a == b:
            tally["both refuse with the same error" if bad_a else "same"] += 1
            continue
        if bad_a and bad_b:
            tally["both refuse, other words" if a[0][1][0] == b[0][1][0] else "both refuse, other type"] += 1
            key = "type" if a[0][1][0] != b[0][1][0] else None
        elif bad_a or bad_b:
            key = "only the original refuses" if bad_a else "only blood refuses"
            tally[key] += 1
        else:
            key = next(x[0] for x, y in zip(a, b) if x != y)
            tally["differs in " + key] += 1
        if key and shown[key] < int(os.environ.get("SHOW", "3")):
            shown[key] += 1
            x, y = next((x, y) for x, y in zip(a, b) if x != y)
            print(n, os.path.basename(path), key)
            if key == "save" and isinstance(x[1], list) and isinstance(y[1], list):
                x, y = next(((p, q) for p, q in zip(x[1], y[1]) if p != q), (x, y))
                i = next((i for i, (p, q) in enumerate(zip(x[1], y[1])) if p != q), 0)
                x, y = (x[0], x[1][max(0, i - 60) : i + 100]), (y[0], y[1][max(0, i - 60) : i + 100])
            print("   original:", str(x)[:500])
            print("   blood:   ", str(y)[:500])
    print(dict(tally))


if __name__ == "__main__":
    main()
