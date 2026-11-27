# %% [markdown]
# # 01 - Data load and SQL database build
# **Capstone:** Major Capstone of Data Analytics using Python | **Stage:** 2-3 (data + SQL)
#
# **Purpose:** load the Kaggle dating-app dataset (synthetic, allowed), normalise the flat file into related tables in SQLite, and run the SQL analysis queries.
#
# **AI-use disclosure:** the schema, load script and queries were drafted by Claude (Anthropic) and executed here; every number below comes from the SQL/Python run in this notebook, not from the AI's memory. See `ai_use_notes/AI_USE_LOG.md`.

# %%
import sys; sys.path.insert(0, ".")
from utils import *

base = pd.read_csv("../data/raw/dating_app_behavior_dataset.csv")
ext = pd.read_csv("../data/raw/dating_app_behavior_dataset_extended1.csv")
print("base:", base.shape, "| extended:", ext.shape)
# Is the extended file simply the base file plus 6 demographic columns?
print("shared columns identical:", ext[base.columns].equals(base))
print("extra columns:", [c for c in ext.columns if c not in base.columns])

# %%
# Use the extended file (superset). Add a surrogate key and load to a staging table.
ext = ext.copy()
ext.insert(0, "user_id", range(1, len(ext) + 1))
if os.path.exists(DB): os.remove(DB)
con = conn()
ext.to_sql("stg_raw", con, index=False)
for f in ["01_schema.sql", "02_load_transform.sql"]:
    con.executescript(open(os.path.join(SQLDIR, f), encoding="utf-8").read())
con.commit()
print("tables built")

# %%
# Row counts per table (referential integrity check: every child table should have 50,000 users)
counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ["users", "profile", "activity", "outcomes", "interests"]}
print(counts)
orphans = con.execute("SELECT COUNT(*) FROM interests i LEFT JOIN users u ON u.user_id=i.user_id WHERE u.user_id IS NULL").fetchone()[0]
print("orphan interest rows:", orphans)

# %%
# Run every analysis query from sql/03_analysis_queries.sql and save the results as evidence
results = run_sql_file("03_analysis_queries.sql", con)
for name, df in results.items():
    save_table(df, "sql_" + name)
    print("\n=== " + name + " ===")
    print(df.to_string(index=False))

# %% [markdown]
# **Reading the SQL output (verified against the tables above):**
# - `q1_funnel` gives the business funnel: share of users ending in Success / Connection / Friction / No Connection.
# - `q2`-`q7` slice success and friction rates by segment, profile quality, match-rate decile, interest, location-within-intent and time of day.
# - `q9_data_quality` confirms no nulls and whether any logical impossibilities exist (matches > likes).
# - Interpretation of whether differences are *real* is done properly in notebooks 03-04 with statistical tests; raw SQL percentages alone can mislead.
