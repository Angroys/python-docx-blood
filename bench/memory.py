"""Peak memory of one process that reads a file: python bench/memory.py docx|docx_blood FILE [import]"""

import importlib
import os
import resource
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m = importlib.import_module(sys.argv[1])
if len(sys.argv) < 4:
    d = m.Document(sys.argv[2])
    text = [p.text for p in d.paragraphs], [[[c.text for c in r.cells] for r in t.rows] for t in d.tables]
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print("%.1f MB" % (peak / (1 << 20 if sys.platform == "darwin" else 1 << 10)))
