"""Reads damaged images with python-docx-blood and with the original: python tests/images.py [count] [folder]"""

import collections
import glob
import io
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docx.image.image as a  # noqa: E402

import docx_blood.image.image as b  # noqa: E402


def exif(order, tags):
    """A JPEG with a small TIFF file in it."""
    n = struct.pack(order + "H", len(tags))
    body, extra, at = b"", b"", 8 + 2 + 12 * len(tags) + 4
    for tag, kind, count, v in tags:
        if kind == 5:
            body += struct.pack(order + "HHLL", tag, 5, count, at + len(extra))
            extra += struct.pack(order + "LL", *v)
        elif kind == 3:
            body += struct.pack(order + "HHLHH", tag, 3, count, v, 0)
        else:
            body += struct.pack(order + "HHLL", tag, kind, count, v)
    t = (b"II*\0" if order == "<" else b"MM\0*") + struct.pack(order + "L", 8) + n + body + b"\0\0\0\0" + extra
    seg = b"Exif\0\0" + t
    return b"\xff\xd8\xff\xe1" + struct.pack(">H", len(seg) + 2) + seg + b"\xff\xc0\0\x11\x08\0\x40\0\x30\x03" + b"\0" * 9 + b"\xff\xda", t


def files(folder):
    out = [open(p, "rb").read() for p in sorted(glob.glob(os.path.join(folder, "*"))) if p.rsplit(".")[-1].lower() in ("png", "jpg", "jpeg", "gif", "tif", "tiff", "bmp")]
    for order in "<>":
        j, t = exif(order, [(256, 3, 1, 48), (257, 4, 1, 64), (282, 5, 1, (300, 1)), (283, 5, 1, (72, 1)), (296, 3, 1, 2)])
        out += [j, t]
        j, t = exif(order, [(256, 3, 1, 48), (257, 4, 1, 64), (282, 5, 1, (118, 1)), (283, 5, 1, (0, 1)), (296, 3, 1, 3)])
        out += [j, t]
    out.append(b"BM" + bytes(16) + struct.pack("<LL", 20, 30) + bytes(12) + struct.pack("<LL", 2835, 0) + bytes(20))
    out.append(b"GIF89a" + struct.pack("<HH", 5, 9) + bytes(9))
    out.append(b"\xff\xd8\xff\xe0\0\x10JFIF\0\x01\x02\x01\0\x48\0\x60\0\0\xff\xc2\0\x11\x08\0\x40\0\x30\x03" + bytes(9))
    return out


def look(m, s):
    try:
        i = m.Image.from_blob(s)
        return [i.px_width, i.px_height, i.horz_dpi, i.vert_dpi, i.content_type, i.ext, i.filename, i.sha1]
    except Exception as e:
        # The words of a few errors that Python itself raises differ.
        return type(e).__name__, str(e) if type(e).__name__ in ("KeyError", "InvalidImageStreamError", "Exception") else ""


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    base = files(sys.argv[2] if len(sys.argv) > 2 else HERE)
    r = random.Random(3)
    tally = collections.Counter()
    for n in range(count):
        s = bytearray(r.choice(base)[:60000])
        if n >= len(base):
            for _ in range(r.choice([1, 1, 2, 6])):
                at = r.randrange(min(len(s), r.choice([40, 120, 100000]))) if s else 0
                k = r.randrange(4)
                if not s:
                    break
                if k == 0:
                    s[at] = r.choice([0, 255, r.randrange(256)])
                elif k == 1:
                    del s[at : at + r.choice([1, 2, 9])]
                elif k == 2:
                    s[at:at] = bytes(r.randrange(256) for _ in range(r.choice([1, 2, 4])))
                elif r.random() < 0.4:
                    del s[at:]
        else:
            s = bytearray(base[n])
        x, y = look(a, bytes(s)), look(b, bytes(s))
        if isinstance(x, list) and any(isinstance(v, str) for v in x[:4]):
            # The original puts a message in place of a size it cannot read; this package refuses the image.
            x = "TypeError", ""
        tally["same" if x == y else "different"] += 1
        tally["read" if isinstance(x, list) else x[0]] += 1
        if x != y and tally["different"] < 12:
            print(x, y, bytes(s[:60]))
    print(dict(tally))
    return 1 if tally["different"] else 0


if __name__ == "__main__":
    sys.exit(main())
