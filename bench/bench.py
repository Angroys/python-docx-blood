"""Times python-docx-blood and python-docx in the same process: python bench/bench.py CASE [folder with the files]

Both do the same calls on the same file, in turns; the numbers are medians, of the time on the clock and of
the processor time, which other programs on the computer disturb less. `reading` opens the file and takes the
text of every paragraph and every table cell.
"""

import gc
import io
import os
import statistics
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
warnings.simplefilter("ignore")


def reading(m, path):
    d = m.Document(path)
    return [p.text for p in d.paragraphs], [[[c.text for c in r.cells] for r in t.rows] for t in d.tables]


def opening(m, path):
    return m.Document(path).element.tag


def runs(m, path):
    return [[(r.text, r.bold, r.italic, r.font.size) for r in p.runs] for p in m.Document(path).paragraphs]


def saving(m, path):
    d = m.Document(path)
    d.add_paragraph("one more")
    f = io.BytesIO()
    d.save(f)
    return len(m.Document(io.BytesIO(f.getvalue())).paragraphs)


def writing(m, path):
    d = m.Document()
    for i in range(300):
        p = d.add_paragraph("Paragraph %d " % i, style="List Bullet" if i % 3 else None)
        p.add_run("bold").bold = True
    t = d.add_table(20, 5)
    for i, row in enumerate(t.rows):
        for j, c in enumerate(row.cells):
            c.text = "%d,%d" % (i, j)
    f = io.BytesIO()
    d.save(f)
    return len(m.Document(io.BytesIO(f.getvalue())).paragraphs)


CASES = {
    "read small": (reading, "small.docx", 41, 10),
    "read medium": (reading, "medium.docx", 21, 1),
    "read large": (reading, "large.docx", 7, 1),
    "open large": (opening, "large.docx", 7, 1),
    "runs large": (runs, "large.docx", 7, 1),
    "save large": (saving, "large.docx", 7, 1),
    "write new": (writing, "small.docx", 7, 1),
}


def main():
    import docx

    import docx_blood

    name = sys.argv[1]
    f, file, times, inner = CASES[name]
    path = os.path.join(sys.argv[2] if len(sys.argv) > 2 else HERE, file)
    assert f(docx, path) == f(docx_blood, path), "the results differ"
    took = {docx: [], docx_blood: []}
    cpu = {docx: [], docx_blood: []}
    end = time.perf_counter() + 22
    for _ in range(times):
        for m in took:
            gc.collect()
            t, u = time.perf_counter(), time.process_time()
            for _ in range(inner):
                f(m, path)
            t, u = time.perf_counter() - t, time.process_time() - u
            took[m].append(t / inner)
            cpu[m].append(u / inner)
        if time.perf_counter() > end and len(took[docx]) >= 7:
            break
    a, b = (statistics.median(took[m]) * 1000 for m in (docx, docx_blood))
    c, d = (statistics.median(cpu[m]) * 1000 for m in (docx, docx_blood))
    print(
        "%-12s original %9.2f ms   blood %9.2f ms   %.2fx   (medians of %d runs; processor %.2f and %.2f, %.2fx)"
        % (name, a, b, a / b, len(took[docx]), c, d, c / d),
        flush=True,
    )


if __name__ == "__main__":
    main()
