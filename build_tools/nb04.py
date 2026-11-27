# %% [markdown]
# # 04 - Regression, PCA and predictive modelling
# **Stage:** 4-5 (modelling). **AI-use:** code by Claude; metrics read from the executed outputs.

# %%
import sys; sys.path.insert(0, ".")
from utils import *
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.decomposition import PCA
con = conn()
df = pd.read_sql("SELECT * FROM v_user_360", con)
num = ["age","height_cm","weight_kg","app_usage_time_min","swipe_right_ratio","likes_received","mutual_matches",
       "profile_pics_count","bio_length","message_sent_count","emoji_usage_rate","last_active_hour"]
cats = ["gender","sexual_orientation","location_type","income_bracket","education_level","relationship_intent",
        "body_type","zodiac_sign","swipe_time_of_day"]

# %%
# 1) OLS: what drives mutual_matches? (continuous outcome; numpy implementation with t-tests)
def ols(X, y, names):
    X1 = np.column_stack([np.ones(len(X)), X]); beta = np.linalg.lstsq(X1, y, rcond=None)[0]
    resid = y - X1 @ beta; n, k = X1.shape; s2 = resid @ resid / (n - k)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1))); t = beta / se; p = 2 * (1 - stats.t.cdf(np.abs(t), n - k))
    r2 = 1 - resid @ resid / ((y - y.mean()) @ (y - y.mean())); adj = 1 - (1 - r2) * (n - 1) / (n - k)
    return pd.DataFrame({"coef": beta, "se": se, "t": t, "p": p}, index=["intercept"] + names), r2, adj
preds = [c for c in num if c != "mutual_matches"]
Xz = StandardScaler().fit_transform(df[preds])
tab, r2, adj = ols(Xz, df.mutual_matches.values.astype(float), preds)
tab["p_bh"] = np.r_[np.nan, bh_adjust(tab.p.values[1:])]
save_table(tab.reset_index(), "regression_ols_mutual_matches")
print(f"R2 = {r2:.5f} | adjusted R2 = {adj:.5f}")
tab.round(4)

# %%
# Visual: the 'obvious' relationship (likes -> matches) is absent
plt.figure(figsize=(6, 5)); plt.hexbin(df.likes_received, df.mutual_matches, gridsize=30, cmap="viridis")
plt.colorbar(label="users"); plt.xlabel("likes_received"); plt.ylabel("mutual_matches")
plt.title(f"likes vs matches (r = {df.likes_received.corr(df.mutual_matches):.3f})"); save_fig("fig06_likes_vs_matches")

# %%
# 2) Logistic regression for SUCCESS (numeric predictors, standardised) with Wald p-values
Xs = StandardScaler().fit_transform(df[num]); y = df.is_success.values
lr = LogisticRegression(penalty=None, max_iter=2000).fit(Xs, y)
X1 = np.column_stack([np.ones(len(Xs)), Xs]); beta = np.r_[lr.intercept_, lr.coef_.ravel()]
p_hat = 1 / (1 + np.exp(-X1 @ beta)); W = p_hat * (1 - p_hat)
cov = np.linalg.inv(X1.T @ (X1 * W[:, None])); se = np.sqrt(np.diag(cov)); z = beta / se
lg = pd.DataFrame({"coef": beta, "odds_ratio": np.exp(beta), "se": se, "p": 2 * (1 - stats.norm.cdf(np.abs(z)))}, index=["intercept"] + num)
lg["p_bh"] = np.r_[np.nan, bh_adjust(lg.p.values[1:])]
save_table(lg.reset_index(), "regression_logit_success")
lg.round(4)

# %%
# 3) Cross-validated predictive power for Success: logistic (all features) and gradient boosting
cv = StratifiedKFold(5, shuffle=True, random_state=42)
pre = ColumnTransformer([("n", StandardScaler(), num), ("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cats)])
feat = df[num + cats]
models = {
    "Logistic (all features)": make_pipeline(pre, LogisticRegression(max_iter=2000)),
    "Gradient boosting": make_pipeline(pre, HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, random_state=42)),
}
rows = []
for tgt in ["is_success", "is_friction"]:
    for name, m in models.items():
        auc = cross_val_score(m, feat, df[tgt], cv=cv, scoring="roc_auc")
        rows.append((tgt, name, auc.mean(), auc.std()))
perf = pd.DataFrame(rows, columns=["target","model","cv_auc_mean","cv_auc_std"])
save_table(perf, "model_cv_auc")
print("AUC 0.5 = random guessing")
perf.round(4)

# %%
# 4) PCA on standardised numeric variables
Z = StandardScaler().fit_transform(df[num]); pca = PCA().fit(Z)
ev = pd.DataFrame({"PC": [f"PC{i+1}" for i in range(len(num))], "explained_var_pct": pca.explained_variance_ratio_ * 100,
                   "eigenvalue": pca.explained_variance_})
ev["cumulative_pct"] = ev.explained_var_pct.cumsum()
save_table(ev, "pca_variance")
load = pd.DataFrame(pca.components_[:3].T, index=num, columns=["PC1","PC2","PC3"])
save_table(load.reset_index(), "pca_loadings")
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ax[0].bar(ev.PC, ev.explained_var_pct, color="#457b9d"); ax[0].axhline(100 / len(num), color="red", ls="--", label="equal-share line"); ax[0].legend(); ax[0].set_title("Scree: variance explained (%)")
ax[0].tick_params(axis="x", rotation=45)
sns.heatmap(load, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax[1]); ax[1].set_title("Loadings, first 3 components")
save_fig("fig07_pca")
print("components needed for 80% variance:", int((ev.cumulative_pct < 80).sum() + 1), "of", len(num))
print("components with eigenvalue > 1 (Kaiser):", int((ev.eigenvalue > 1).sum()))
ev.round(2)

# %%
# PC1/PC2 vs outcome: does any component separate successes from the rest?
sc = pca.transform(Z)
pc_df = pd.DataFrame(sc[:, :3], columns=["PC1","PC2","PC3"]); pc_df["is_success"] = df.is_success.values
print(pc_df.groupby("is_success").mean().round(3))
print({c: round(stats.ttest_ind(pc_df.loc[pc_df.is_success==1, c], pc_df.loc[pc_df.is_success==0, c]).pvalue, 3) for c in ["PC1","PC2","PC3"]})

# %% [markdown]
# ## Findings (verified against outputs above)
# - **OLS on mutual_matches:** R-squared is about 0.043. Only `likes_received` is clearly significant (standardised coef about 1.88 matches per SD, t about 47); this reflects the cap that matches cannot exceed likes. No profile or behaviour variable is significant after Benjamini-Hochberg correction.
# - **Logistic regression (success):** every odds ratio is between about 0.98 and 1.02 and none is significant after correction.
# - **Predictive models:** cross-validated AUC is about 0.50 for both targets, for both logistic regression and gradient boosting. That is random guessing, so there is no hidden non-linear signal either.
# - **PCA:** PC1 (about 15%) is height/weight, PC2 (about 10%) is likes/matches, and PC3 to PC10 each explain about 8% (the equal share for 12 variables is 8.3%). Nine of 12 components are needed for 80% of variance, so PCA gives no useful reduction: the behaviour variables are independent.
# - **Conclusion:** this data cannot support a model that predicts which users reach success or friction.
