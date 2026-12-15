from common import *
from statsmodels.tsa.filters.hp_filter import hpfilter

P = panel()
y = P[FOCUS]; yrs = y.index.values
BASE_YEAR = 1950                      # chosen base year (first year of the sample)
idx = 100 * y / y.loc[BASE_YEAR]
ly = np.log(y)
ma = ly.rolling(5, center=True).mean()   # centered 5-yr MA: undefined for 1950-51 and 2021-22
cycle, trend = hpfilter(ly, lamb=100)
g = 100 * (ly.loc[2022] - ly.loc[1950]) / 72
print("avg annual growth:", round(g, 2))
print(pd.DataFrame({"MA": ma, "HP": trend, "log y": ly}).loc[2015:2022].round(4))

fig, ax = plt.subplots(2, 2, figsize=(11, 8))
c = COLORS[FOCUS]
ax[0, 0].plot(yrs, y, color=c); ax[0, 0].set_title("(a) Level, linear axis"); ax[0, 0].set_ylabel("GDP per capita (2011 int. $)")
ax[0, 1].semilogy(yrs, y, color=c); ax[0, 1].set_title("(b) Level, log axis")
ax[1, 0].plot(yrs, idx, color=c); ax[1, 0].axhline(100, color="grey", lw=.6, ls=":")
ax[1, 0].set_title(f"(c) Index, {BASE_YEAR} = 100")
ax[1, 1].plot(yrs, ly, color="lightgrey", lw=3, label="log GDP per capita")
ax[1, 1].plot(yrs, ma, color="#1f77b4", label="Centered 5-yr moving average")
ax[1, 1].plot(yrs, trend, color=c, ls="--", label="HP trend ($\\lambda$=100)")
ax[1, 1].set_title("(d) Log level with smoothers"); ax[1, 1].legend(frameon=False, fontsize=8)
for a in ax.ravel(): a.set_xlabel("Year")
fig.suptitle("Figure 3. Austria, GDP per capita, 1950-2022")
fig.tight_layout(); save(fig, "fig3_austria_four_views.svg")

update_results({"q3": {"base_year": BASE_YEAR, "avg_growth_pct": round(float(g), 2),
                       "y1950": float(y[1950]), "y2022": float(y[2022]),
                       "ma_2020": float(ma[2020]), "hp_2022_minus_logy_2022": float(trend[2022] - ly[2022]),
                       "hp_2020_minus_logy_2020": float(trend[2020] - ly[2020])}})
