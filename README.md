# DAM-Major-Capstone-Team 11
**Major Capstone of Data Analytics using Python**

## Team members
| Name | GitHub | Role |
|------|--------|------|
| Disha Mandiratta | dishamandiratta28-bit|Analysis Owner : problem framing, SQL database, Python analysis, report | |
| Tamanna Joshi | tamannajoshi55 |Checked file organisation in the repository|
| Karan Siwas | 28-karansiwas-ui | Reviewed the final report|
| Mahak Sahu | maheksahu24-beep | Reviewed the hypothesis test results  |
| Divyansh Gupta | 28-divyanshgupta-glitch| Reviewed the recommendations |


## Domain
Marketing / Product analytics (consumer dating app).

## Problem statement
A dating app's product team wants more users to reach real-world outcomes (a date or a relationship) and fewer to end in friction (ghosted, chat ignored, blocked, catfished). **Which profile, behaviour or segment variables are associated with Success and Friction, and where should the team invest?**

## Key result (verified in notebooks 03-04)
Across 115 hypothesis tests, 5 were significant at p<0.05 raw (about 5.8 expected by chance) and **none after Benjamini-Hochberg correction**. Cross-validated AUC is about 0.50 for every model. The data is also statistically uniform (synthetic). Recommendation: do not build features on these signals; run randomised experiments and collect real data. Full details in `report/final_report.md`.

## Repository layout
```
data/raw/            original Kaggle CSVs (base + extended)
data/dating_app.db   SQLite database built by notebook 01 (git-ignored, reproducible)
sql/                 01_schema, 02_load_transform, 03_analysis_queries
notebooks/           01 load+SQL, 02 EDA+audit, 03 tests, 04 regression/PCA/models (executed)
report/              stage1_problem_idea.md, final_report.md
evidence/            figures/ and tables/ produced by the notebooks
ai_use_notes/        AI_USE_LOG.md (disclosure at each stage)
build_tools/         scripts used to regenerate/execute notebooks
```

## Reproduce
```
pip install -r requirements.txt
cd notebooks && jupyter nbconvert --execute --to notebook --inplace 0*.ipynb   # run in order 01 to 04
```
Notebook 01 must run first (it creates the SQLite database).

## Data
Kaggle synthetic dating-app behaviour dataset (50,000 rows). `*_extended1.csv` contains the base file's 19 columns (verified identical) plus age, height, weight, zodiac, body type and relationship intent. Synthetic data is permitted for this assignment; see the audit in notebook 02.
