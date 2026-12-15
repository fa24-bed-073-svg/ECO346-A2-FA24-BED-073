from common import *
P = panel(); L = np.log(P)
assert all(c in P.columns for c in COUNTRIES)

# 4a
fig, ax = plt.subplots(figsize=(9, 6.5))
for c in P.columns:
    if c not in COUNTRIES: ax.plot(P.index, P[c], color="#cfcfcf", lw=.5)
ends = {}
for c in COUNTRIES:
    ax.plot(P.index, P[c], color=COLORS[c], lw=2.2 if c == FOCUS else 1.6, zorder=3)
    ends[c] = P.loc[2022, c]
# de-overlap right-end labels in log space
ordered = sorted(ends, key=ends.get); pos = {}; last = -9
for c in ordered:
    p = max(np.log(ends[c]), last + 0.14); pos[c] = p; last = p
for c in COUNTRIES:
    ax.text(2023, np.exp(pos[c]), NAMES[c], color=COLORS[c], va="center", fontsize=9, fontweight="bold")
ax.set_yscale("log"); ax.set_xlim(1950, 2035); ax.set_xticks(range(1950, 2030, 10)); ax.set_ylabel("GDP per capita (log axis)")
ax.set_title("Figure 4a. 141 countries (grey) and the six countries, 1950-2022")
save(fig, "fig4a_trajectories.svg")

# 4b event time
doubling = {}
fig, ax = plt.subplots(figsize=(9, 6))
for c in COUNTRIES:
    yy = P[c]; hit = yy[yy >= 2 * yy.loc[1950]]
    doubling[c] = int(hit.index[0])
    t = np.arange(-10, 26); yrs = doubling[c] + t
    ok = (yrs >= 1950) & (yrs <= 2022)
    ax.plot(t[ok], 100 * yy.loc[yrs[ok]].values / yy.loc[doubling[c]], color=COLORS[c], lw=2.2 if c == FOCUS else 1.6,
            label=f"{NAMES[c]} (t=0: {doubling[c]})")
ax.axvline(0, color="grey", lw=.6, ls=":"); ax.axhline(100, color="grey", lw=.6, ls=":")
ax.set_xlabel("Years from doubling year (t = 0)"); ax.set_ylabel("GDP per capita index (100 at t = 0)")
ax.set_title("Figure 4b. Event time around each country's doubling year"); ax.legend(frameon=False, fontsize=8)
save(fig, "fig4b_event_time.svg")
print(doubling)

# 4c sigma convergence (population SD, ddof=0; sample SD in README as a check)
s6 = L[COUNTRIES].std(axis=1, ddof=0); sW = L.std(axis=1, ddof=0)
s6s = L[COUNTRIES].std(axis=1, ddof=1)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(P.index, s6, color=COLORS[FOCUS], lw=2.2, label="Six countries")
ax.plot(P.index, sW, color="#444", lw=2.2, ls="--", label="All 141 countries")
ax.set_ylabel("Std. dev. of log GDP per capita"); ax.set_ylim(bottom=0); ax.legend(frameon=False)
ax.set_title("Figure 4c. Sigma convergence, 1950-2022")
save(fig, "fig4c_sigma.svg")
r = {"doubling_years": doubling, "doubling_focus": doubling[FOCUS],
     "sd6_1950": round(float(s6[1950]), 2), "sd6_2022": round(float(s6[2022]), 2),
     "sd6_1950_sample": round(float(s6s[1950]), 2), "sd6_2022_sample": round(float(s6s[2022]), 2),
     "sd141_1950": round(float(sW[1950]), 2), "sd141_2022": round(float(sW[2022]), 2),
     "sd6_min_year": int(s6.idxmin()), "sd6_max_year": int(s6.idxmax()),
     "sd6_1980": round(float(s6[1980]),2), "sd6_2000": round(float(s6[2000]),2),
     "gdppc_1950": {c: round(float(P.loc[1950, c])) for c in COUNTRIES},
     "gdppc_2022": {c: round(float(P.loc[2022, c])) for c in COUNTRIES}}
update_results({"q4": r}); print(json.dumps(r, indent=1))
