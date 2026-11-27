# %% [markdown]
# # 02 - Data audit and exploratory data analysis (EDA)
# **Stage:** 3 (data understanding). **AI-use:** code drafted by Claude; all findings below are read from the executed outputs.
#
# **Business question carried through the project:** which user behaviours and segments are associated with *Success* (a date happened or a relationship formed) versus *Friction* (ghosted, ignored, blocked, catfished)?

# %%
import sys; sys.path.insert(0, ".")
from utils import *
con = conn()
df = pd.read_sql("SELECT * FROM v_user_360", con)
print(df.shape)
print("nulls:", int(df.isna().sum().sum()), "| duplicate rows (excl. user_id):", int(df.drop(columns="user_id").duplicated().sum()))
df.head(3)

# %%
# Numeric summary
num = ["age","height_cm","weight_kg","app_usage_time_min","swipe_right_ratio","likes_received","mutual_matches",
       "profile_pics_count","bio_length","message_sent_count","emoji_usage_rate","last_active_hour"]
summ = df[num].describe().T[["mean","std","min","50%","max"]].round(3)
save_table(summ.reset_index(), "eda_numeric_summary")
summ

# %%
# Outcome funnel
grp_order = ["Success","Connection","No Connection","Friction"]
g = df.outcome_group.value_counts(normalize=True).reindex(grp_order) * 100
print(g.round(2))
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
g.plot.bar(ax=ax[0], color=["#2a9d8f","#8ab17d","#bdbdbd","#e76f51"]); ax[0].set_title("Share of users by outcome group (%)"); ax[0].set_ylabel("%"); ax[0].tick_params(axis="x", rotation=0)
(df.match_outcome.value_counts(normalize=True) * 100).sort_values().plot.barh(ax=ax[1], color="#457b9d"); ax[1].set_title("Share of users by raw outcome (%)")
save_fig("fig01_outcome_distribution")

# %%
# Distributions of numeric variables
fig, axes = plt.subplots(3, 4, figsize=(15, 9))
for a, c in zip(axes.ravel(), num):
    sns.histplot(df[c], bins=30, ax=a, color="#457b9d"); a.set_title(c)
save_fig("fig02_numeric_distributions")

# %%
# Categorical composition
cats = ["gender","sexual_orientation","location_type","income_bracket","education_level","relationship_intent","body_type","swipe_time_of_day"]
fig, axes = plt.subplots(2, 4, figsize=(18, 8))
for a, c in zip(axes.ravel(), cats):
    (df[c].value_counts(normalize=True) * 100).sort_values().plot.barh(ax=a, color="#8ab17d"); a.set_title(c); a.set_xlabel("%")
save_fig("fig03_categorical_composition")

# %%
# DATA AUDIT 1: goodness-of-fit to a UNIFORM distribution.
# Real user data is almost never uniform; synthetic generators often are.
rows = []
for c in cats + ["zodiac_sign","app_usage_time_label","swipe_right_label"]:
    obs = df[c].value_counts().values
    p = stats.chisquare(obs).pvalue
    rows.append((c, "categorical", len(obs), round(obs.min()/obs.max(), 3), p))
for c in ["age","height_cm","likes_received","mutual_matches","profile_pics_count","bio_length","message_sent_count","last_active_hour","app_usage_time_min"]:
    full = pd.Series(0, index=range(int(df[c].min()), int(df[c].max()) + 1)); full.update(df[c].value_counts())
    obs = full.values   # one cell per integer value (no binning artefacts)
    p = stats.chisquare(obs).pvalue
    rows.append((c, "integer (per value)", len(obs), round(obs.min()/obs.max(), 3), p))
audit = pd.DataFrame(rows, columns=["variable","type","levels","min/max_count_ratio","uniform_gof_p"])
audit["looks_uniform(p>0.05)"] = audit.uniform_gof_p > 0.05
save_table(audit, "audit_uniformity")
audit.round(4)

# %%
# DATA AUDIT 2: internal consistency of engineered labels vs the raw numbers they summarise
print(df.groupby("app_usage_time_label").app_usage_time_min.agg(["min","max","count"]).sort_values("min"))
print()
print(df.groupby("swipe_right_label").swipe_right_ratio.agg(["min","max","count"]).sort_values("min"))

# %%
# DATA AUDIT 3: logical checks and the only strong structure in the data
print(df.shape[1], "columns in analysis view")
print(pd.read_sql(open("../sql/03_analysis_queries.sql").read().split("-- name: q9_data_quality")[1].strip().rstrip(";"), con).T)
print("corr(height, weight) =", round(df.height_cm.corr(df.weight_kg), 3))
print("corr(likes_received, mutual_matches) =", round(df.likes_received.corr(df.mutual_matches), 3))

# %%
# Mechanical link: mutual_matches can never exceed likes_received, which caps matches for low-like users
print(df.groupby(pd.cut(df.likes_received, [-1, 0, 5, 10, 20, 30, 200]), observed=True).mutual_matches.mean().round(2))

# %% [markdown]
# ## EDA findings (all read from the outputs above)
# 1. **Clean table:** zero nulls, zero duplicate rows, no row where matches exceed likes; 150,000 interest rows after exploding tags (3 per user).
# 2. **Outcome mix:** each of the 10 raw outcomes holds about 10% of users, so Success is about 19.6%, Connection about 20.1%, No Connection about 20.2% and Friction about 40.1%. Friction is the largest group.
# 3. **Uniformity audit:** all demographic categoricals (gender, orientation, location, income, education, intent, body type, zodiac, time of day) and all integer behaviour variables except `mutual_matches` are statistically indistinguishable from uniform (p > 0.05). Real user bases are never this flat, so the data is synthetic and findings describe the generator, not real users. `mutual_matches` departs from uniform only because it is capped by `likes_received`.
# 4. **Label columns:** the usage and swipe-right labels are derived from their numeric columns (see the min/max tables), so they are redundant with them and are left out of models.
# 5. **Only real structure:** height and weight (r about 0.78), and likes_received with mutual_matches (r about 0.21, a mechanical cap).
