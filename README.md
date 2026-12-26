# python-docx-blood: a python-docx alternative in Blood for reading and writing docx files

python-docx-blood is an independent rewrite of [python-docx](https://github.com/python-openxml/python-docx) 1.2.0 in [Blood](https://github.com/anomalyco/blood) that reads and writes docx files with the same modules, names, arguments, results, and errors under the import name `docx_blood`. It is for Python users who want python-docx without depending on lxml or python-docx, with XML, XPath, zip, and image header work handled in Blood via ctypes. Installing the wheel also lets existing `import docx` code use this version on macOS 15 with Apple silicon, while `BLOOD_OFF=docx` switches back to the original if installed.

```python
from docx_blood import Document

d = Document("report.docx")
print([p.text for p in d.paragraphs])
print([[c.text for c in r.cells] for t in d.tables for r in t.rows])
```

Blood does the XML (parsing, tree, XPath, writing), the text of paragraphs and tables, reading and writing the zip file,
and image headers. The Python part holds the classes and calls it through ctypes.

Part of [Mac on Blood](https://github.com/Angroys/mac-on-blood), a collection of open source tools and Python libraries rebuilt in Blood.

## Install

Needs a Mac with Apple silicon, macOS 15 or later. No compiler, no Blood and no setup. Download the `.whl` file from the
[latest release](../../releases/latest), then:

```sh
pip install python_docx_blood-1.2.0-py3-none-macosx_15_0_arm64.whl
```

Your code stays the same: `import docx` now uses this version, whether or not the original is installed.

- `BLOOD_OFF=docx` in the environment uses the original for one run, if it is installed.
- `pip uninstall python-docx-blood` brings the original back.

The original's own tests, run on the installed package with `import docx` unchanged: 1,506 of the 1,510 that pass with the original also pass here; the other 4 want real lxml objects. Three test files on private image parsers cannot be loaded.
In one mixed task with equal results it took 35 ms, the original 90.6 ms, with a peak memory of 64 MB against 101 MB
(fastest runs, Python 3.13, M4 Mac). More cases, also slower ones, are under the measurements below.

## Build and test

Needs the Blood compiler 0.0.23 and Python 3.9 or later (tested with 3.12 on macOS, arm64).

    BLOOD=blood ./build.sh                  # makes docx_blood/libdx.dylib (.so elsewhere)
    python tests/test_docx_blood.py         # needs nothing else

With `python-docx` installed the two can be compared:

    DOCX_FILES='files/*.docx' python tests/compare.py 200      # random calls on both
    DOCX_FILES='files/*.docx' python tests/hostile.py 1000     # damaged files
    python tests/images.py 20000 folder_with_images            # damaged images

## What works

Everything the documentation of python-docx describes: documents, paragraphs, runs, fonts, tables, sections, headers and
footers, styles, comments, pictures, hyperlinks, tab stops, settings, core properties, the enumerations, and the `oxml`,
`opc`, `parts` and `image` modules beneath.

The tests of python-docx itself, run on this package: 1515 of 1609 unit tests pass and all 650 behaviour scenarios.
4 unit tests want real lxml objects; 90 import private helpers of the image readers that are not here.

## What is missing or different

- Elements (`paragraph._p` and so on) are not lxml elements but a class with the same methods. lxml functions do not take
  them. There is no `cssselect`, `sourceline` is None, a tag cannot be renamed, and comments, processing instructions and
  entities cannot be made (those in a file are kept).
- XPath has no variables, extension functions, EXSLT or `namespace::` axis; using one raises an error.
- Private image parsers (`_PngParser`, `_JfifMarkers`, `_TiffParser` and others) and `_ZipPkgWriter._zipf`.
- An entity from a DTD inside an attribute value raises an error. Some malformed DOCTYPE declarations that lxml refuses
  are accepted. The wording of rare XML errors differs.
- A TIFF whose size is stored in an unusual way raises `TypeError`; the original gives a message in place of the size.

## Measurements

Same process, same calls, medians in ms (clock time; other programs were busy, so processor time is given too).
"Read" opens the file and takes the text of all paragraphs and table cells.

| Case | python-docx | blood | processor time |
| --- | --- | --- | --- |
| read, 10 paragraphs, 1 table | 31.59 | 14.52 | 5.95 / 2.81 |
| read, 500 paragraphs, 5 tables | 185.75 | 10.55 | 45.81 / 5.91 |
| read, 10,000 paragraphs, 60 tables | 2197.36 | 134.24 | 700.22 / 50.40 |
| open the large file only | 63.52 | 37.08 | 32.06 / 14.59 |
| runs and their formatting, large file | 2209.59 | 936.28 | 738.87 / 311.71 |
| open, add a paragraph, save, open again, large file | 465.11 | 180.70 | 157.85 / 66.47 |
| write 300 paragraphs and a table | 812.38 | 473.00 | 182.72 / 108.27 |

Peak memory of a process that reads the file: small 42.1 and 31.0 MB, medium 44.7 and 32.0 MB, large 83.9 and 76.6 MB.

`bench/bench.py` and `bench/memory.py` repeat this; `bench/make_files.py` writes the files.

## Questions

### Can python-docx-blood replace python-docx in existing Python code?

It can replace python-docx for most public API usage, passing 1,506 of 1,510 original tests under unchanged import docx and all 650 behaviour scenarios. However, elements are not real lxml objects, so code using lxml functions, cssselect, sourceline, tag renaming, XPath variables or extension functions, or private image parsers will not work. It is an independent project and is not affiliated with python-docx.

### How fast is python-docx-blood compared to python-docx?

In benchmarks measured by this project on an M4 Mac with Python 3.13, one mixed task took 35 ms with 64 MB peak memory compared to 90.6 ms and 101 MB for python-docx. Reading 10,000 paragraphs and 60 tables took a median of 134.24 ms versus 2197.36 ms, and writing 300 paragraphs and a table took 473.00 ms versus 812.38 ms.

### Does python-docx-blood require lxml, python-docx, or the Blood compiler to install?

No, it needs neither lxml nor python-docx. On macOS 15 or later with Apple silicon, you can install the prebuilt wheel from the latest release with pip and no compiler or Blood setup. Building from source requires Blood 0.0.23 and Python 3.9 or later.

## Licence

MIT, as the original by Steve Canny. The files in `docx_blood/templates` are his, unchanged. See LICENSE.
