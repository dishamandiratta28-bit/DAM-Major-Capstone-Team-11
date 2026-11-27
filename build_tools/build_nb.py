"""Turn '# %%' percent-format scripts into executed .ipynb files (no jupyter needed)."""
import sys, os, io, ast, json, base64, contextlib, traceback, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def parse(src):
    cells, cur, kind = [], [], None
    for line in src.splitlines():
        m = re.match(r"^# %%\s*(\[markdown\])?\s*$", line)
        if m:
            if kind: cells.append((kind, "\n".join(cur).strip("\n")))
            kind = "markdown" if m.group(1) else "code"; cur = []
        else:
            cur.append(line)
    if kind: cells.append((kind, "\n".join(cur).strip("\n")))
    return cells

def md_clean(t):
    return "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") if l.startswith("#") and False else (l[1:] if l.startswith("#") else l) for l in t.splitlines())

def run_cell(code, ns):
    out = io.StringIO(); outputs = []
    tree = ast.parse(code)
    last = None
    if tree.body and isinstance(tree.body[-1], ast.Expr):
        last = ast.Expression(tree.body.pop().value)
    with contextlib.redirect_stdout(out):
        exec(compile(tree, "<cell>", "exec"), ns)
        if last is not None:
            v = eval(compile(last, "<cell>", "eval"), ns)
            if v is not None:
                print(v.to_string() if hasattr(v, "to_string") else repr(v))
    if out.getvalue():
        outputs.append({"output_type": "stream", "name": "stdout", "text": out.getvalue().splitlines(True)})
    for n in plt.get_fignums():
        buf = io.BytesIO(); plt.figure(n).savefig(buf, format="png", dpi=100, bbox_inches="tight")
        outputs.append({"output_type": "display_data", "metadata": {}, "data": {"image/png": base64.b64encode(buf.getvalue()).decode(), "text/plain": ["<Figure>"]}})
    plt.close("all")
    return outputs

def build(src_path, out_path):
    os.chdir(os.path.dirname(out_path)); sys.path.insert(0, os.getcwd())
    ns = {"__name__": "__main__"}
    nb_cells, n = [], 0
    for kind, text in parse(open(src_path, encoding="utf-8").read()):
        if kind == "markdown":
            lines = [l[2:] if l.startswith("# ") else l.lstrip("#") for l in text.splitlines()]
            nb_cells.append({"cell_type": "markdown", "metadata": {}, "source": "\n".join(lines).splitlines(True)})
        else:
            n += 1
            try: outs = run_cell(text, ns)
            except Exception:
                traceback.print_exc(); raise
            nb_cells.append({"cell_type": "code", "metadata": {}, "execution_count": n, "outputs": outs, "source": text.splitlines(True)})
    nb = {"cells": nb_cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    json.dump(nb, open(out_path, "w", encoding="utf-8"), indent=1)
    print("built", out_path, len(nb_cells), "cells")

if __name__ == "__main__":
    build(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]))
