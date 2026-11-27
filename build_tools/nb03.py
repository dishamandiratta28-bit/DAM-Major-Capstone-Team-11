# %% [markdown]
# # 03 - Correlation and hypothesis testing
# **Stage:** 4 (evidence building). **AI-use:** code by Claude; interpretation checked against printed output.
#
# Tests whether any user attribute or behaviour is associated with outcomes. With ~100 tests, we control the false-discovery rate (Benjamini-Hochberg), otherwise some "significant" results appear by chance alone.

# %%
import sys; sys.path.insert(0, ".")
from utils import *
con = conn()
df = pd.read_sql("SELECT * FROM v_user_360", con)
num = ["age","height_cm","weight_kg","app_usage_time_min","swipe_right_ratio","likes_received","mutual_matches",
       "profile_pics_count","bio_length","message_sent_count","emoji_usage_rate","last_active_hour"]
print("overall success rate:", round(df.is_success.mean()*100, 2), "% | friction rate:", round(df.is_friction.mean()*100, 2), "%")

# %%
# 1) Correlation matrix (Pearson) incl. the two outcome flags
C = df[num + ["is_success","is_friction"]].corr()
plt.figure(figsize=(11, 9)); sns.heatmap(C, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1, annot_kws={"size": 7})
plt.title("Pearson correlation matrix"); save_fig("fig04_correlation_heatmap")
pairs = C.where(np.triu(np.ones(C.shape), 1).astype(bool)).stack().rename("r").reset_index()
pairs["abs_r"] = pairs.r.abs()
top = pairs.sort_values("abs_r", ascending=False).head(8)
save_table(top, "corr_top_pairs")
top.round(3)

# %%
# 2) Chi-square: each categorical vs 10-class outcome AND vs success flag (Cramer's V = effect size)
cats = ["gender","sexual_orientation","location_type","income_bracket","education_level","relationship_intent",
        "body_type","zodiac_sign","swipe_time_of_day","age_band","bio_band","pics_band","app_usage_time_label","swipe_right_label"]
rows = []
for c in cats:
    for tgt in ["match_outcome", "is_success", "is_friction"]:
        ct = pd.crosstab(df[c], df[tgt])
        chi2, p, dof, _ = stats.chi2_contingency(ct)
        rows.append((c, tgt, dof, chi2, p, cramers_v(ct)))
chi = pd.DataFrame(rows, columns=["variable","target","dof","chi2","p_raw","cramers_v"])
chi["p_bh"] = bh_adjust(chi.p_raw)
save_table(chi, "tests_chi_square")
chi.sort_values("p_raw").head(8).round(4)

# %%
# 3) Numeric variables vs outcome: one-way ANOVA + Kruskal across 10 outcomes; t-test success vs rest, with Cohen's d
rows = []
for c in num:
    groups = [g[c].values for _, g in df.groupby("match_outcome")]
    p_anova = stats.f_oneway(*groups).pvalue
    p_kw = stats.kruskal(*groups).pvalue
    a, b = df.loc[df.is_success == 1, c], df.loc[df.is_success == 0, c]
    t, p_t = stats.ttest_ind(a, b, equal_var=False)
    d = (a.mean() - b.mean()) / np.sqrt((a.var() + b.var()) / 2)
    rows.append((c, p_anova, p_kw, p_t, d))
num_t = pd.DataFrame(rows, columns=["variable","p_anova_10_outcomes","p_kruskal","p_ttest_success_vs_rest","cohens_d"])
num_t["p_bh_anova"] = bh_adjust(num_t.p_anova_10_outcomes)
save_table(num_t, "tests_numeric")
num_t.round(4)

# %%
# 4) Interests: success rate per tag vs the rest, two-proportion z-test, BH-adjusted
base = df.is_success.mean()
it = pd.read_sql("SELECT i.interest, o.outcome_group='Success' AS s FROM interests i JOIN outcomes o USING(user_id)", con)
rows = []
for tag, g in it.groupby("interest"):
    n, k = len(g), g.s.sum()
    rest_n = len(it) - n; rest_k = it.s.sum() - k
    p1, p2 = k / n, rest_k / rest_n
    pp = (k + rest_k) / (n + rest_n); se = np.sqrt(pp * (1 - pp) * (1 / n + 1 / rest_n))
    z = (p1 - p2) / se; p = 2 * (1 - stats.norm.cdf(abs(z)))
    rows.append((tag, n, p1 * 100, (p1 - p2) * 100, 1.96 * np.sqrt(p1 * (1 - p1) / n) * 100, p))
itd = pd.DataFrame(rows, columns=["interest","users","success_pct","diff_vs_rest_pp","ci95_halfwidth_pp","p_raw"])
itd["p_bh"] = bh_adjust(itd.p_raw)
save_table(itd.sort_values("p_raw"), "tests_interests")
plt.figure(figsize=(8, 8)); s = itd.sort_values("success_pct")
plt.errorbar(s.success_pct, range(len(s)), xerr=s.ci95_halfwidth_pp, fmt="o", color="#264653")
plt.yticks(range(len(s)), s.interest); plt.axvline(base * 100, color="red", ls="--", label="overall rate"); plt.legend()
plt.xlabel("Success rate % (95% CI)"); plt.title("Success rate by interest tag"); save_fig("fig05_interest_success_ci")
itd.sort_values("p_raw").head(6).round(4)

# %%
# 5) Multiple-testing sanity check: how many tests are "significant" vs what chance alone predicts?
all_p = pd.concat([chi.p_raw, num_t.p_anova_10_outcomes, num_t.p_ttest_success_vs_rest, itd.p_raw])
print("total tests:", len(all_p))
print("raw p<0.05:", int((all_p < 0.05).sum()), "| expected by chance if no effects:", round(0.05 * len(all_p), 1))
print("p<0.05 after BH correction:", int((bh_adjust(all_p) < 0.05).sum()))
print("max Cramer's V across all categorical tests:", round(chi.cramers_v.max(), 4))
print("max |Cohen d| across numeric tests:", round(num_t.cohens_d.abs().max(), 4))
# Are p-values uniform on [0,1]? (true if there is no signal)
print("KS test p-values ~ Uniform(0,1): p =", round(stats.kstest(all_p, "uniform").pvalue, 3))

# %%
# 6) Power / minimum detectable effect: how big would a real effect have to be for us to have found it?
p0 = df.is_success.mean()
rows = []
for label, k in [("2 equal segments", 2), ("4 segments", 4), ("6 segments (e.g. gender)", 6), ("10 segments", 10)]:
    n = len(df) / k
    rows.append((label, int(n), round(mde_two_proportions(p0, n) * 100, 2)))
mde = pd.DataFrame(rows, columns=["comparison","users_per_segment","min_detectable_diff_pp(80%power,a=0.05)"])
save_table(mde, "power_mde")
mde

# %% [markdown]
# ## Findings (verified against outputs above)
# - **Correlation:** the only strong pair is height/weight (r about 0.78). Outcome flags correlate with nothing (|r| near 0).
# - **Chi-square / ANOVA / t-tests / interest tests:** the number of raw p<0.05 results is close to the ~5% expected by chance, and none survive Benjamini-Hochberg correction (see the sanity-check cell). Effect sizes (Cramer's V, Cohen's d) are tiny.
# - **Power:** with 50,000 users we could detect differences of roughly 1-3 percentage points in success rate between segments. So "no effect found" means *no effect of practical size exists in this data*, not that the data was too small.
# - **Managerial meaning:** within this dataset, no profile, behaviour or demographic lever is linked to success or friction.
