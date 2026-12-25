"""Tests that need nothing but python-docx-blood itself: python tests/test_docx_blood.py"""

import datetime
import gc
import io
import os
import random
import sys
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from docx_blood import Document  # noqa: E402
from docx_blood.enum.section import WD_ORIENT  # noqa: E402
from docx_blood.enum.style import WD_STYLE_TYPE  # noqa: E402
from docx_blood.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_UNDERLINE  # noqa: E402
from docx_blood.image.exceptions import UnrecognizedImageError  # noqa: E402
from docx_blood.opc.exceptions import PackageNotFoundError  # noqa: E402
from docx_blood.oxml.parser import parse_xml  # noqa: E402
from docx_blood.shared import Inches, Pt, RGBColor  # noqa: E402

GIF = b"GIF89a" + bytes([20, 0, 10, 0]) + bytes(9) + b";"
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def again(d):
    f = io.BytesIO()
    d.save(f)
    return Document(io.BytesIO(f.getvalue()))


def with_part(name, data):
    """A new document's file with one part replaced."""
    f, g = io.BytesIO(), io.BytesIO()
    Document().save(f)
    with zipfile.ZipFile(f) as z, zipfile.ZipFile(g, "w") as out:
        for n in z.namelist():
            out.writestr(n, data if n == name else z.read(n))
    return g


class Reading(unittest.TestCase):
    def test_text(self):
        d = Document()
        for s in ("plain", "", "tab\tnew\nline", "Z\u00fcrich \u6771\u4eac \U0001f600", "<&>\"'", "x" * 100000, "  spaces  "):
            d.add_paragraph(s)
        self.assertEqual([p.text for p in again(d).paragraphs], [p.text for p in d.paragraphs])
        self.assertEqual(d.paragraphs[2].text, "tab\tnew\nline")
        self.assertEqual(d.paragraphs[3].text, "Z\u00fcrich \u6771\u4eac \U0001f600")

    def test_table(self):
        d = Document()
        t = d.add_table(3, 3)
        for i, r in enumerate(t.rows):
            for j, c in enumerate(r.cells):
                c.text = "%d%d" % (i, j)
        t.cell(0, 0).merge(t.cell(1, 1))
        t = again(d).tables[0]
        self.assertEqual([[c.text for c in r.cells] for r in t.rows], [["00\n01\n10\n11"] * 2 + ["02"], ["00\n01\n10\n11"] * 2 + ["12"], ["20", "21", "22"]])
        self.assertIs(t.cell(0, 0)._tc, t.cell(1, 1)._tc)

    def test_order(self):
        d = Document()
        d.add_paragraph("a")
        d.add_table(1, 1)
        d.add_paragraph("b")
        self.assertEqual([type(x).__name__ for x in d.iter_inner_content()], ["Paragraph", "Table", "Paragraph"])


class Writing(unittest.TestCase):
    def test_format(self):
        d = Document()
        p = d.add_paragraph("x", style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.left_indent = Inches(0.5)
        r = p.add_run("y")
        r.bold, r.underline, r.font.size, r.font.name = True, WD_UNDERLINE.WAVY, Pt(14), "Arial"
        r.font.color.rgb = RGBColor(1, 2, 255)
        r.add_break(WD_BREAK.PAGE)
        p = again(d).paragraphs[0]
        r = p.runs[1]
        self.assertEqual((p.style.name, p.alignment, p.paragraph_format.left_indent), ("List Bullet", 1, Inches(0.5)))
        self.assertEqual((r.bold, r.italic, r.underline, r.font.size.pt, r.font.name, str(r.font.color.rgb)), (True, None, 11, 14, "Arial", "0102FF"))
        self.assertTrue(r.contains_page_break is False)

    def test_section(self):
        d = Document()
        s = d.sections[0]
        s.orientation = WD_ORIENT.LANDSCAPE
        s.header.paragraphs[0].text = "top"
        s = d.add_section()
        s.footer.is_linked_to_previous = False
        s.footer.paragraphs[0].text = "below"
        d = again(d)
        self.assertEqual([(s.orientation, s.header.paragraphs[0].text, s.footer.paragraphs[0].text) for s in d.sections], [(1, "top", ""), (1, "top", "below")])

    def test_picture(self):
        d = Document()
        d.add_picture(io.BytesIO(GIF), width=Inches(2))
        s = again(d).inline_shapes[0]
        self.assertEqual((s.width, s.height), (Inches(2), Inches(1)))

    def test_styles_comments_properties(self):
        d = Document()
        d.styles.add_style("Mine", WD_STYLE_TYPE.PARAGRAPH).base_style = d.styles["Normal"]
        r = d.add_paragraph("x", "Mine").runs[0]
        d.add_comment(r, "look", "Ann", "A")
        d.core_properties.title = "T"
        d.core_properties.created = datetime.datetime(2020, 1, 2, 3, 4, 5)
        d = again(d)
        self.assertEqual(d.paragraphs[0].style.base_style.name, "Normal")
        self.assertEqual([(c.author, c.text) for c in d.comments], [("Ann", "look")])
        self.assertEqual((d.core_properties.title, d.core_properties.created.year), ("T", 2020))


class Errors(unittest.TestCase):
    def test_not_a_file(self):
        with self.assertRaises(PackageNotFoundError):
            Document("no such file.docx")
        for s in (b"", b"PK", b"x" * 100):
            with self.assertRaises(zipfile.BadZipFile):
                Document(io.BytesIO(s))

    def test_values(self):
        d = Document()
        with self.assertRaises(ValueError):
            d.add_heading("x", 10)
        with self.assertRaises(ValueError):
            d.add_paragraph("a\0b")
        with self.assertRaises(KeyError):
            d.styles["none"]
        with self.assertRaises(UnrecognizedImageError):
            d.add_picture(io.BytesIO(b"no image at all, only some words"))

    def test_xml(self):
        for s in (b"", b"<", b"<a>", b"<a></b>", b"<a b=1/>", b"<w:p/>", b"<a>&x;</a>", b"\xff\xfe<", b"<a>\0</a>", b"<a " * 5000, b"<a>" * 100000):
            with self.assertRaises(SyntaxError):
                parse_xml(s)


class Hostile(unittest.TestCase):
    def test_deep_and_wide(self):
        n = 80
        body = "<w:tbl><w:tblGrid><w:gridCol/></w:tblGrid><w:tr><w:tc>" * n + "<w:p/>" + "</w:tc></w:tr></w:tbl>" * n
        d = Document(with_part("word/document.xml", "<w:document %s><w:body>%s</w:body></w:document>" % (W, body)))
        t, k = d.tables[0], 1
        while t.cell(0, 0).tables:
            t, k = t.cell(0, 0).tables[0], k + 1
        self.assertEqual(k, n)
        d = Document(with_part("word/document.xml", "<w:document %s><w:body>%s</w:body></w:document>" % (W, "<w:p/>" * 100000)))
        self.assertEqual(len(d.paragraphs), 100000)

    def test_damaged(self):
        r = random.Random(1)
        d = Document()
        d.add_paragraph("some text").add_run("more")
        d.add_table(2, 2)
        f = io.BytesIO()
        d.save(f)
        xml = d.element.xml.encode()
        for i in range(600):
            s = bytearray(xml if i % 2 else f.getvalue())
            for _ in range(r.choice((1, 3))):
                at = r.randrange(len(s))
                if r.random() < 0.5:
                    s[at] = r.randrange(256)
                else:
                    del s[at : at + r.randrange(40)]
            try:
                d = Document(with_part("word/document.xml", bytes(s)) if i % 2 else io.BytesIO(s))
                [p.text for p in d.paragraphs], [c.text for t in d.tables for x in t.rows for c in x.cells]
                d.save(io.BytesIO())
            except Exception:
                pass

    def test_objects_outlive_the_document(self):
        def make():
            d = Document()
            t = d.add_table(2, 2)
            t.cell(0, 0).text = "still here"
            return t.cell(0, 0).paragraphs[0].runs[0]

        r = [make() for _ in range(20)]
        gc.collect()
        self.assertEqual({x.text for x in r}, {"still here"})
        e = r[0]._r.getparent()
        e.remove(r[0]._r)
        del e
        gc.collect()
        self.assertEqual(r[0].text, "still here")


if __name__ == "__main__":
    unittest.main()
