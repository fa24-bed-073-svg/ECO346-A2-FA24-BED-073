from common import *
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
import seaborn as sns

cs = cross_section()

# ---------------- Question 1: three indices ----------------
def clip01(s): return s.clip(0, 1)
S = pd.DataFrame(index=cs.index)
S["gdppc"] = clip01((np.log(cs.gdppc_ppp) - np.log(100)) / (np.log(75000) - np.log(100)))
S["life_exp"] = clip01((cs.life_exp - 20) / (85 - 20))
S["u5mr"] = clip01((cs.u5mr - 200) / (0 - 200))          # reversed: 200 -> 0, 0 -> 1
S["tertiary"] = clip01(cs.ter_gross / 100)
S["internet"] = clip01(cs.internet / 100)
S["lfp_female"] = clip01(cs.lfp_female / 100)
five = ["gdppc", "life_exp", "u5mr", "tertiary", "internet"]
I = pd.DataFrame({"I1": S[five].mean(axis=1),
                  "I2": np.exp(np.log(S[five].where(S[five] > 0)).mean(axis=1)).fillna(0),
                  "I3": S.mean(axis=1)})
R = I.rank(ascending=False, method="min").astype(int)
mine = R.loc[COUNTRIES]
print(mine)
print("mean abs rank change I1->I2:", (mine.I2 - mine.I1).abs().mean(), " I1->I3:", (mine.I3 - mine.I1).abs().mean())
print("Spearman corr of scores:\n", S.corr(method="spearman").round(2))

# Figure 1: slopegraph, labels on both ends
fig, ax = plt.subplots(figsize=(8, 7))
xs = [0, 1, 2]
def spread(vals, gap=4.5):
    """Nudge label positions apart (rank axis) so direct labels do not overlap."""
    order = sorted(vals, key=vals.get); out = {}; last = -1e9
    for k in order:
        out[k] = max(vals[k], last + gap); last = out[k]
    return out
L0 = spread({c: mine.loc[c, "I1"] for c in COUNTRIES}); L2 = spread({c: mine.loc[c, "I3"] for c in COUNTRIES})
for c in COUNTRIES:
    y = mine.loc[c, ["I1", "I2", "I3"]].values
    ax.plot(xs, y, "-o", color=COLORS[c], lw=2.2 if c == FOCUS else 1.4, ms=5)
    ax.text(-0.06, L0[c], f"{NAMES[c]} {y[0]}", ha="right", va="center", color=COLORS[c], fontsize=9)
    ax.text(2.06, L2[c], f"{y[2]} {NAMES[c]}", ha="left", va="center", color=COLORS[c], fontsize=9)
    ax.text(1, y[1] - 2.5 if c not in ("JOR",) else y[1] + 6, str(y[1]), ha="center", va="bottom", color=COLORS[c], fontsize=8)
ax.set_xticks(xs); ax.set_xticklabels(["I1\narithmetic, 5 indicators", "I2\ngeometric, 5 indicators", "I3\narithmetic, 6 indicators"])
ax.set_xlim(-0.9, 2.9); ax.invert_yaxis(); ax.set_ylabel("World rank (1 = best, of 137)")
ax.set_title("Figure 1. World ranks of the six countries under three indices")
ax.spines["left"].set_visible(True)
save(fig, "fig1_slopegraph.svg")

# ---------------- Question 2: heatmap + profiles ----------------
H = cs.copy(); H["gdppc_ppp"] = np.log(H.gdppc_ppp); H = H.rename(columns={"gdppc_ppp": "ln_gdppc_ppp"})
rho = H.corr(method="spearman")
order = leaves_list(linkage(squareform(1 - rho.values, checks=False), "average"))
rho_o = rho.iloc[order, order]
fig, ax = plt.subplots(figsize=(7.5, 6.3))
sns.heatmap(rho_o, cmap="RdBu_r", center=0, vmin=-1, vmax=1, annot=True, fmt=".2f", annot_kws={"size": 8},
            square=True, linewidths=.5, cbar_kws={"label": "Spearman rank correlation", "shrink": .8}, ax=ax)
ax.set_title("Figure 2a. Rank correlations among eight indicators (137 countries)\nordered by hierarchical clustering")
save(fig, "fig2a_heatmap.svg")
off = rho.abs().where(~np.eye(len(rho), dtype=bool)).mean().sort_values()
print("mean |rho| with others:\n", off.round(3)); print(rho_o.round(2))

labels = {"gdppc": "GDP pc (log)", "life_exp": "Life exp.", "u5mr": "U5 mortality\n(reversed)",
          "tertiary": "Tertiary", "internet": "Internet", "lfp_female": "Women LFP"}
fig, axes = plt.subplots(2, 3, figsize=(11, 6.5), sharex=True, sharey=True)
for ax, c in zip(axes.ravel(), COUNTRIES):
    v = S.loc[c].values
    ax.barh(range(6), v, color=COLORS[c]); ax.set_yticks(range(6)); ax.set_yticklabels(labels.values(), fontsize=8)
    ax.invert_yaxis(); ax.set_xlim(0, 1); ax.set_title(NAMES[c], color=COLORS[c], fontweight="bold")
    for i, x in enumerate(v): ax.text(x + .02, i, f"{x:.2f}", va="center", fontsize=8)
fig.suptitle("Figure 2b. Goalpost scores (0-1) of the six countries, small multiples")
fig.tight_layout()
save(fig, "fig2b_profiles.svg")
print(S.loc[COUNTRIES].round(2))

update_results({"q1": {"ranks_focus": {k: int(mine.loc[FOCUS, k]) for k in ["I1", "I2", "I3"]},
                       "ranks_all": mine.to_dict("index"),
                       "n": len(cs)},
                "q2": {"least_correlated_mean_abs_rho": off.round(3).to_dict()}})
cs.assign(**I).to_csv(os.path.join(HERE, "cross_section_indices.csv"))
S.loc[COUNTRIES].round(3).to_csv(os.path.join(HERE, "scores_six_countries.csv"))
