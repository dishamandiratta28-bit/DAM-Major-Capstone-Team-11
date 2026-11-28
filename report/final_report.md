# What Drives Success on a Dating App? An Evidence-Based Analysis of User Behaviour

**Major Capstone of Data Analytics using Python** | Team 11
**Team members:** Disha Mandiratta, Tamanna Joshi, Karan Siwas, Mahak Sahu, Divyansh Gupta
**Domain:** Marketing / Product analytics (consumer dating app)

---

## 1. Executive summary

We asked which user attributes and behaviours are associated with a good outcome on a dating app (a date or a relationship) and which with a bad one (ghosting, ignored chats, blocking, catfishing), and whether any of them is strong enough to justify product investment.

- About **19.6%** of the 50,000 users reach Success and about **40.1%** end in Friction.
- We tested profile quality, activity, timing, demographics and interests with correlation, 115 hypothesis tests, regression, PCA and cross-validated machine-learning models.
- **No variable is meaningfully associated with Success or Friction.** Of 115 tests, 5 were significant at p < 0.05 (about 5.8 are expected by chance alone) and none survived multiple-testing correction. Predictive models score an AUC of about 0.50, which is random guessing.
- Because 50,000 users can detect differences of about 1 to 2 percentage points, this is a meaningful result: effects of managerial size are not present in this data.
- Statistical audits show the dataset is **synthetic** (nearly every field is uniformly random), so the findings describe this dataset and not real users.

**Recommendation:** do not build product features on these signals. Run randomised experiments, track friction as a core KPI, and collect richer conversation-level data.

---

## 2. Background and why we chose this case

Dating apps earn retention and revenue only when users reach real-world outcomes. Product and marketing teams constantly decide where to spend effort: nudging users to improve profiles, pushing engagement, timing notifications, or running safety campaigns. These decisions are costly, and the outcome is measurable, which makes the case a natural fit for data analytics.

We chose this case for four reasons:

1. **A clear, measurable outcome.** Every user ends in one of ten recorded outcomes, from "Date Happened" to "Blocked", so success and failure are defined in the data.
2. **Relevant managerial decisions.** The variables map directly to levers a product team controls (photos, bio, activity, timing) and to segments it targets (age, gender, location, intent).
3. **A good fit for the required methods.** The data has many numeric variables for correlation, regression and PCA, categorical variables for hypothesis tests, and a structure that can be modelled in related SQL tables.
4. **Relatable domain.** Dating-app behaviour is easy to reason about, so each finding can be checked against common sense.

---

## 3. How we arrived at the problem

We started from the domain (Marketing / Product) and the dataset, and asked what a manager could decide with it. The data supports three possible framings:

| Framing | Question | Why we did or did not choose it |
|---|---|---|
| Engagement to matches | What drives the number of matches? | Narrow; matches are only an intermediate step |
| Outcome analysis | What separates users who reach a date or relationship from those who do not? | **Chosen**: closest to the business goal and uses all variables |
| Safety and friction | What is associated with ghosting, blocking and catfishing? | **Included** as the second target, since friction is the largest outcome group |

We therefore framed one problem with two targets, Success and Friction, and carried both through the whole analysis. To make the ten raw outcomes usable for management, we grouped them into four business categories:

| Group | Raw outcomes |
|---|---|
| Success | Date Happened, Relationship Formed |
| Connection | Mutual Match, Instant Match |
| No Connection | No Action, One-sided Like |
| Friction | Ghosted, Chat Ignored, Blocked, Catfished |

---

## 4. Problem statement

> **Which user attributes and behaviours are associated with Success versus Friction on a dating app, and are they strong enough to justify product investment?**

**Objectives**

1. Describe the outcome funnel and validate the quality of the data.
2. Test whether profile, activity, timing, demographic and interest variables are associated with Success or Friction.
3. Build and cross-validate predictive models to check whether outcomes can be predicted.
4. Translate the evidence into managerial recommendations.

**Managerial decisions this informs**

1. Whether to push users to add photos or longer bios.
2. Whether time-of-day or engagement nudges would reduce ghosting.
3. Whether any user segment needs targeted safety or onboarding work.

---

## 5. Data

- **Source:** Kaggle synthetic dating-app behaviour dataset, 50,000 users. We used the extended file, which contains all 19 columns of the base file (verified identical) plus age, height, weight, zodiac sign, body type and relationship intent.
- **Relational design (SQLite):** the flat file was normalised into related tables so that analysis uses SQL joins.

| Table | Content |
|---|---|
| `users` | gender, orientation, age, height, weight, body type, zodiac, location, income, education, relationship intent |
| `profile` | profile pictures count, bio length |
| `activity` | usage time, swipe-right ratio, likes received, mutual matches, messages sent, emoji rate, last active hour, swipe time of day |
| `interests` | one row per user and interest (150,000 rows, created by splitting the tag list with a recursive SQL query) |
| `outcomes` | raw outcome and business group |
| `v_user_360` | analysis view joining all tables and adding derived fields (match rate, age and bio bands) |

- **Data quality:** zero missing values, zero duplicate rows, and no user with more matches than likes received.

---

## 6. What we did (method)

| Step | Work | Notebook / script |
|---|---|---|
| 1 | Loaded the data, built the SQL schema, populated tables, ran analysis queries (joins, CTEs, window functions) | `notebooks/01_data_load_and_sql.ipynb`, `sql/` |
| 2 | Audited the data and explored distributions, funnel and consistency | `notebooks/02_eda_and_data_audit.ipynb` |
| 3 | Correlation, chi-square, ANOVA, t-tests, interest-tag tests, multiple-testing correction and a power analysis | `notebooks/03_hypothesis_tests_and_correlation.ipynb` |
| 4 | OLS and logistic regression, PCA, cross-validated models | `notebooks/04_regression_pca_models.ipynb` |
| 5 | Synthesised findings into recommendations | this report |

Because we ran 115 tests, some would look significant by chance. We therefore applied the Benjamini-Hochberg false-discovery correction and reported effect sizes (Cramer's V, Cohen's d), not only p-values.

---

## 7. Findings

### 7.1 Outcome funnel

| Group | Users | Share |
|---|---|---|
| Success | 9,782 | 19.6% |
| Connection | 10,068 | 20.1% |
| No Connection | 10,098 | 20.2% |
| Friction | 20,052 | 40.1% |

Each of the ten raw outcomes holds about 10% of users. Friction is the largest group, twice the size of Success.

![Outcome distribution](../evidence/figures/fig01_outcome_distribution.png)

### 7.2 Data audit: the data is synthetic

Chi-square goodness-of-fit tests show that every demographic categorical (gender, orientation, location, income, education, intent, body type, zodiac, time of day) and every integer behaviour variable except `mutual_matches` is statistically indistinguishable from a uniform distribution (all p > 0.05). Real user bases are never this flat. `mutual_matches` differs only because it can never exceed `likes_received`. The usage and swipe labels are derived from their numeric columns, so we left them out of models.

![Categorical composition](../evidence/figures/fig03_categorical_composition.png)

### 7.3 Correlation

The only strong relationships are height with weight (r = 0.78) and likes received with mutual matches (r = 0.21, driven by the cap above). No profile, activity or demographic variable correlates with Success or Friction (all |r| < 0.02).

![Correlation heatmap](../evidence/figures/fig04_correlation_heatmap.png)

### 7.4 Hypothesis tests

| Measure | Result |
|---|---|
| Tests run (chi-square, ANOVA, Welch t, interest tests) | 115 |
| Significant at raw p < 0.05 | 5 |
| Expected by chance alone | about 5.8 |
| Significant after Benjamini-Hochberg correction | 0 |
| Largest effect size | Cramer's V 0.017, Cohen's d 0.017 |
| Distribution of p-values vs uniform (KS test) | p = 0.99 (consistent with no real effects) |

The closest candidates were the Pets interest (21.8% success, +2.3 points, raw p = 0.002, adjusted p = 0.08) and gender (Male 20.6% vs Non-binary 18.7%, raw p = 0.013, adjusted p = 0.28). Neither survives correction. Profile quality (photos and bio length) and time of day show differences of under 2 points that are well within sampling noise.

![Success rate by interest](../evidence/figures/fig05_interest_success_ci.png)

### 7.5 Statistical power: why "no effect" is informative

| Comparison | Users per segment | Smallest detectable difference in success rate |
|---|---|---|
| 2 equal segments | 25,000 | 1.0 points |
| 4 segments | 12,500 | 1.4 points |
| 6 segments (e.g. gender) | 8,333 | 1.7 points |
| 10 segments | 5,000 | 2.2 points |

Had a real lever existed that moved success by a couple of points, our tests would very likely have found it.

### 7.6 Regression

- **Matches (OLS):** R-squared is 0.043. Only `likes_received` is significant (t = 47); no profile or behaviour variable is significant after correction.
- **Success (logistic):** every odds ratio lies between 0.98 and 1.02 and none is significant after correction.

![Likes vs matches](../evidence/figures/fig06_likes_vs_matches.png)

### 7.7 Prediction models

| Target | Logistic regression (AUC) | Gradient boosting (AUC) |
|---|---|---|
| Success | 0.502 | 0.499 |
| Friction | 0.502 | 0.498 |

An AUC of 0.50 equals random guessing. Neither a linear nor a non-linear model can predict outcomes from these variables.

### 7.8 PCA

The first component (14.9% of variance) is height and weight, and the second (10.1%) is likes and matches. Components 3 to 10 each explain about 8%, which is the equal share expected for 12 independent variables. Nine of 12 components are needed to reach 80% of variance, so PCA gives no useful reduction: the behavioural variables are independent of each other.

![PCA](../evidence/figures/fig07_pca.png)

---

## 8. Managerial recommendations

1. **Do not launch profile-quality or engagement nudges justified by this data.** Photo count, bio length, activity, messaging, timing, demographics and interests show no association with Success or Friction.
2. **Test instead of inferring.** Run randomised A/B experiments, for example a photo-prompt nudge or a ghosting-reduction prompt. About 12,500 users per arm detect a 1.4-point change in success.
3. **Make friction a core KPI.** At 40% it is the largest outcome. Track it by cohort and set a target (for example 35%) to be measured through experiments.
4. **Fix instrumentation before modelling.** Collect conversation-level data (response time, message reciprocity, report reasons, time to first message), which is what real friction depends on.
5. **Validate on production data.** The notebooks run unchanged on real logs, so the same analysis can be repeated quickly.

---

## 9. Limitations

- The data is synthetic and uniformly random, so findings describe this dataset and not real users.
- The data is a single snapshot, so we cannot study change over time or cause and effect.
- Each user has one outcome label, so we cannot observe individual conversations or pairs of users.
- Grouping ten outcomes into four is a business choice; the 10-outcome chi-square tests were also run and give the same conclusion.

---

## 10. Reproducibility and AI use

- All numbers come from the executed notebooks in `notebooks/`; result tables and charts are saved in `evidence/`.
- To reproduce, run notebooks 01 to 04 in order (01 creates the SQLite database).
- **AI use:** AI tools were used as a support tool for implementation and analysis. Details are in `ai_use_notes/AI_USE_LOG.md`.

**Repository map**

| Folder | Content |
|---|---|
| `data/raw/` | original Kaggle files |
| `sql/` | schema, load script, analysis queries |
| `notebooks/` | four executed notebooks and a helper module |
| `evidence/` | figures and result tables |
| `report/` | this report |
| `ai_use_notes/` | AI-use log |
