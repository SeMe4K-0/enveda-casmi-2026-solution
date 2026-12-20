"""Build the portable, data-free educational notebook."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path

root = Path(__file__).parent
cells = []

def md(text, images=()):
    cell = {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}
    if images:
        cell["attachments"] = {name: {"image/png": b64encode((root/"img"/name).read_bytes()).decode()}
                               for name in images}
    cells.append(cell)

def code(text):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": text.splitlines(keepends=True)})

article = (root/"KAGGLE-WRITEUP.md").read_text(encoding='utf-8')
md(article.split("## What we built on", 1)[0].strip() + """
 
**What runs here:** late score fusion, the same-formula Tail3 illustration, and RR@25 on synthetic candidate tables. This is a new, standalone implementation of selected ideas, not a byte-for-byte export of the selected notebooks. It cannot reproduce the competition score: it does not generate candidates from spectra, train models, or include private caches, model weights, or the FIORA/APEXREF lookup stack.
""")
md("## 1. Baseline and two final branches\n\n"+article.split("## What we built on",1)[1].split("## The debugging check",1)[0].strip()+"\n\n![Final notebook branches](attachment:02_finalist_branches.png)",("02_finalist_branches.png",))
md("## 2. Run the clean late-reranker\n\nFirst we define the two small modules. All input rows below are fabricated; labels A and B stand in for same-formula groups.")
core=(root/"src/tail_rerank.py").read_text(encoding='utf-8')
fusion=(root/"src/fusion.py").read_text(encoding='utf-8').replace("from .tail_rerank import zscores\n","")
code(core)
code(fusion)
code("""rows = synthetic_candidates()
reranked = reorder_tail(rows, library_similarity=0.30)
before = [r.identifier for r in rows]
after = [r.identifier for r in reranked]
target = "b"
assert after[:2] == before[:2]
assert after[3] == before[3]
assert [r.formula for r in reranked] == [r.formula for r in rows]
assert reorder_tail(rows, library_similarity=0.90) == rows
assert after[2] == target
print("Original:", before)
print("Tail reranked:", after)
print("Synthetic RR@25:", reciprocal_rank_at_25(before, target),
      "->", reciprocal_rank_at_25(after, target))
entries = [RankedRow("head", (0.0,) * 12), RankedRow("weak", (0.0,) * 12),
           RankedRow("strong", (1.0,) * 12), RankedRow("also-weak", (0.0,) * 12)]
assert [r.identifier for r in fuse_tail(entries)][:2] == ["head", "strong"]
assert fuse_tail(entries, library_similarity=0.80) == entries
print("Shared fusion:", [r.identifier for r in fuse_tail(entries)])
""")
md("## 3. What validation taught us\n\n"+article.split("## The debugging check that mattered most",1)[1].strip()+"\n\n![Validation comparison](attachment:03_validation_reversal.png)",("03_validation_reversal.png",))
for idx, cell in enumerate(cells, start=1):
    cell["id"] = sha256(f"enveda-solution-{idx}".encode()).hexdigest()[:10]
nb={"cells": cells, "metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},
                               "language_info":{"name":"python","version":"3.10"}},
    "nbformat":4,"nbformat_minor":5}
path=root/"solution.ipynb"
path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+"\n", encoding="utf-8")
scope={"__name__":"__main__"}
parsed=json.loads(path.read_text(encoding='utf-8'))
assert len({x["id"] for x in parsed["cells"]}) == len(parsed["cells"])
for cell in parsed["cells"]:
    if cell["cell_type"]=="code":
        exec(compile("".join(cell["source"]), "solution.ipynb", "exec"),scope)
print("All notebook code cells passed in a fresh Python scope.")
