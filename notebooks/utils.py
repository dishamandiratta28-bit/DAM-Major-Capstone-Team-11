"""Shared helpers for the capstone notebooks."""
import os, re, sqlite3
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(ROOT, "data", "dating_app.db")
FIG = os.path.join(ROOT, "evidence", "figures")
TAB = os.path.join(ROOT, "evidence", "tables")
SQLDIR = os.path.join(ROOT, "sql")
os.makedirs(FIG, exist_ok=True); os.makedirs(TAB, exist_ok=True)
sns.set_theme(style="whitegrid")

def conn():
    return sqlite3.connect(DB)

def run_sql_file(name, con):
    """Run a sql file split into '-- name: id' blocks; return {id: DataFrame}."""
    txt = open(os.path.join(SQLDIR, name), encoding="utf-8").read()
    blocks = re.split(r"^-- name:\s*(\w+)\s*$", txt, flags=re.M)
    return {blocks[i]: pd.read_sql(blocks[i + 1].strip().rstrip(";"), con) for i in range(1, len(blocks), 2)}

def save_fig(name):
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, name + ".png"), dpi=130, bbox_inches="tight")

def save_table(df, name, index=False):
    df.to_csv(os.path.join(TAB, name + ".csv"), index=index)

def cramers_v(ct):
    chi2 = stats.chi2_contingency(ct)[0]
    n = ct.values.sum(); r, k = ct.shape
    return float(np.sqrt(chi2 / (n * (min(r, k) - 1))))

def bh_adjust(p):
    """Benjamini-Hochberg adjusted p-values."""
    p = np.asarray(p, float); n = len(p); order = np.argsort(p)
    adj = np.empty(n); prev = 1.0
    for rank, idx in zip(range(n, 0, -1), order[::-1]):
        prev = min(prev, p[idx] * n / rank); adj[idx] = prev
    return adj

def mde_two_proportions(p, n_per_group, alpha=0.05, power=0.8):
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return (za + zb) * np.sqrt(2 * p * (1 - p) / n_per_group)
