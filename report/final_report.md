# Which levers drive dating-app success? An evidence-based analysis
**Major Capstone of Data Analytics using Python** | Domain: Marketing / Product | Team: _add names_

## 1. Business problem
The product team wants more users to reach Success (Date Happened or Relationship Formed) and fewer to hit Friction (Ghosted, Chat Ignored, Blocked, Catfished). We test which profile, behaviour and demographic variables are associated with those outcomes. (Faculty waived the industry-professional consultation; see `stage1_problem_idea.md`.)

## 2. Data and SQL design
50,000 users, 25 variables (Kaggle, synthetic). Normalised in SQLite into `users`, `profile`, `activity`, `interests` (150,000 rows, tags split with a recursive CTE) and `outcomes`, with a `v_user_360` view. The 10 raw outcomes are grouped: Success (Date Happened, Relationship Formed), Connection (Mutual/Instant Match), No Connection (No Action, One-sided Like), Friction (the four negative outcomes). Scripts: `sql/`.

## 3. Findings
**Funnel.** Success 19.6%, Connection 20.1%, No Connection 20.2%, Friction 40.1% (each raw outcome about 10%). No nulls, duplicates or matches exceeding likes.

**Data audit.** Demographic categoricals and almost all integer behaviour variables are statistically uniform (all p>0.05, only `mutual_matches` fails, because it is capped by `likes_received`). This is characteristic of synthetic data; conclusions describe this dataset, not real users.

**Correlation.** Only two real relationships: height-weight (r=0.78) and likes_received-mutual_matches (r=0.21, mechanical cap). No predictor correlates with Success or Friction (|r|<0.02).

**Hypothesis tests.** 115 tests (chi-square, ANOVA, Welch t, interest z-tests). 5 raw p<0.05 versus about 5.8 expected by chance; 0 after Benjamini-Hochberg; p-values are consistent with uniform (KS p=0.99). Largest Cramer's V 0.017; largest |Cohen d| 0.017. Examples: Pets users succeed 21.8% (+2.3 pp, raw p=0.002, adjusted p=0.08); Male 20.6% vs Non-binary 18.7% (raw p=0.013, adjusted p=0.28).

**Power.** With 50,000 users we could detect success-rate differences of about 1.0 pp (two halves) to 2.2 pp (ten segments). Absence of effects is therefore informative: effects of managerial size are not present.

**Regression.** OLS on mutual_matches: R2=0.043, only likes_received significant. Logistic regression for Success: all odds ratios 0.98-1.02, none significant.

**Models and PCA.** Cross-validated AUC 0.50 (logistic and gradient boosting) for both Success and Friction. PCA: PC1 height/weight (14.9%), PC2 likes/matches (10.1%), PC3-PC10 about 8% each; 9 of 12 components for 80% variance. No dimensionality reduction possible.

## 4. Managerial recommendations
1. **Do not launch profile-quality or engagement nudges justified by this data.** Photo count, bio length, activity, messaging, timing, demographics and interests show no association with Success or Friction.
2. **Test, do not infer.** Run randomised A/B experiments (e.g. photo-prompt nudge, ghosting-reduction prompt), sized using the power table: about 12,500 users per arm detects a 1.4 pp change in success.
3. **Treat 40% friction as the baseline KPI** and track it by cohort over time; set a target (for example 35%) and measure against experiments.
4. **Fix instrumentation before modelling.** Collect conversation-level data (response time, message reciprocity, report reasons, time-to-first-message) that real friction depends on.
5. **Validate on production data.** Re-run notebooks 02-04 unchanged on real logs; the pipeline is reusable.
6. **Likes drive matches** (mechanically): features that raise likes received for low-like users are the only lever with measurable linkage to matches, and matches still show no link to Success here.

## 5. Limitations
Synthetic, uniform data; cross-sectional (no time or causality); outcome is a single label per user; user-level only (no pair-level data). Findings answer "what does this dataset show", and the recommendations are decision rules under that evidence.

## 6. Reproducibility and AI use
All numbers come from executed notebooks in `notebooks/` and tables in `evidence/tables/`. AI use is disclosed in `ai_use_notes/AI_USE_LOG.md`.

## 7. Questions to prepare for viva
- Why group outcomes as you did, and does a different grouping change results? (Chi-square on all 10 raw outcomes was also run.)
- Why Benjamini-Hochberg? (115 tests; about 5.8 false positives expected at p<0.05.)
- Why is a null result still a valid managerial finding? (Power table.)
- What does uniformity tell you about data origin?
