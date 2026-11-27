# AI use log
Tool: Claude (Anthropic) 
All outputs were checked against executed Python/SQL results.

| Stage | What AI did | How it was verified | Corrections made |
|-------|-------------|---------------------|------------------|
| 1 Problem framing | Drafted working problem idea and decisions list | Team review (consultation waived by faculty) | - |
| 2 Data and SQL | Designed schema, load script, queries; built notebook 01 | Row counts per table, orphan check, base vs extended file comparison | - |
| 3 EDA and audit | Wrote notebook 02 | Read from printed outputs | Draft claimed "almost all numeric fields uniform" based on a flawed binned test; redone per-integer, corrected text |
| 4 Tests | Wrote notebook 03 | Compared raw vs expected false positives, BH correction, power table | - |
| 
