"""Charts. Usage: python 05_charts.py <study_dir>"""
import sys, io, contextlib, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "03_pe.py")).read())
N = dict(zip(K, ["Nifty 50", "Nifty 100", "Midcap 150", "Smallcap 250", "Microcap 250"]))
C5 = dict(zip(K, ["#2a78d6", "#1baf7a", "#eda100", "#008300", "#4a3aa7"]))
INK, MUT, GRID = "#0b0b0b", "#52514e", "#e1e0d9"; BLUE, RED, GREY = "#2a78d6", "#e34948", "#a9a8a2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.edgecolor": "#c3c2b7", "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": .7, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb"})
def save(f, n): f.savefig(f"{S}/results/{n}.png", dpi=150, bbox_inches="tight"); plt.close(f)
def spread(vals, gap):
    o = np.argsort(vals); y = np.array(vals, float)
    for a, b in zip(o[:-1], o[1:]): y[b] = max(y[b], y[a] + gap)
    return y
# 1 growth
f, a = plt.subplots(figsize=(10, 5)); G = pd.concat({k: D[k].tri for k in K}, axis=1).loc["2005-04-01":].dropna(); G = G / G.iloc[0] * 100
for k in K: a.plot(G.index, G[k], color=C5[k], lw=1.6)
a.set_yscale("log"); a.set_yticks([50, 100, 200, 500, 1000, 2000, 3000]); a.set_yticklabels(["₹50", "₹100", "₹200", "₹500", "₹1,000", "₹2,000", "₹3,000"]); a.minorticks_off()
y = np.exp(spread(np.log(G.iloc[-1].values), .17))
for k, v in zip(K, y): a.annotate(f"{N[k]}  ₹{G[k].iloc[-1]:,.0f}", (G.index[-1], v), xytext=(10, 0), textcoords="offset points", va="center", fontsize=9.5); a.plot([G.index[-1] + pd.Timedelta(days=60)], [v], "o", color=C5[k], ms=5, clip_on=False)
a.set_xlim(G.index[0], G.index[-1] + pd.Timedelta(days=60)); a.set_title("₹100 invested on 1 Apr 2005, dividends reinvested (log scale)", loc="left", fontweight="bold"); save(f, "chart1_growth")
# 2 rolling medians
Q = pd.read_csv(f"{S}/results/rolling_summary.csv"); Q = Q[Q.window == "common_2005"]
f, ax = plt.subplots(1, 5, figsize=(12, 3.6), sharey=True)
for a, n in zip(ax, (1, 3, 5, 7, 10)):
    q = Q[Q.years == n].set_index("index")
    for i, k in enumerate(K):
        r = q.loc[k] * 100; best = r["median"] == (q["median"] * 100).max(); c = BLUE if best else GREY; j = 4 - i
        a.plot([r.p10, r.p90], [j, j], color=c, lw=2.5, alpha=.55, solid_capstyle="round"); a.plot(r["median"], j, "o", color=c, ms=9, mec="#fcfcfb", mew=1.5); a.annotate(f"{r['median']:.1f}", (r["median"], j), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, fontweight="bold" if best else "normal")
    a.axvline(0, color="#898781", lw=.8); a.set_title(f"{n}-year", loc="left", fontsize=10.5); a.set_yticks(range(5)); a.set_yticklabels([N[k] for k in K[::-1]]); a.set_ylim(-.5, 4.7); a.grid(axis="y", visible=False); a.set_xlabel("% a year")
f.suptitle("Median rolling return (dot) and 10th to 90th percentile (bar). Blue = best median", x=.01, ha="left", fontweight="bold"); f.tight_layout(); save(f, "chart2_rolling")
# 3 PE over price
def pe_over_price(keys, name, cap):
    f, ax = plt.subplots(2 * len(keys), 1, figsize=(11, 5 * len(keys)), gridspec_kw=dict(height_ratios=[1.7, 1] * len(keys), hspace=.42))
    for i, k in enumerate(keys):
        a, b = ax[2 * i], ax[2 * i + 1]; d = D[k]; d = d[d.pe.first_valid_index():]; pe = d.pe.copy(); adj = pe.copy()
        if k in ("n50", "n100"): adj[:"2021-03-30"] *= d.pe["2021-03-31"] / d.pe["2021-03-30"] / (d.px["2021-03-31"] / d.px["2021-03-30"])
        pc = adj.fillna(1e9).rank(pct=True); col = np.where(pc <= .2, BLUE, np.where(pc > .8, RED, GREY)); x = md.date2num(d.index)
        for z, yv in ((a, d.px.values), (b, pe.clip(upper=cap).values)):
            z.add_collection(LineCollection([[(x[t], yv[t]), (x[t + 1], yv[t + 1])] for t in range(len(x) - 1)], colors=col[:-1], linewidths=2)); z.set_xlim(x[0], x[-1]); z.xaxis_date()
        a.set_yscale("log"); a.set_ylim(np.nanmin(d.px) * .9, np.nanmax(d.px) * 1.12)
        import matplotlib.ticker as mt
        a.yaxis.set_major_locator(mt.LogLocator(base=10, subs=(1, 2, 3, 5, 7) if len(d) < 3000 else (1, 2, 5))); a.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: f"{v:,.0f}")); a.yaxis.set_minor_formatter(mt.NullFormatter())
        b.set_ylim(np.nanmin(pe) * .9, min(cap, np.nanmax(pe)) * 1.05)
        lo, hi = adj[pc <= .2].max(), adj[pc > .8].min(); a.set_title(f"{N[k]}: index level (log), coloured by PE", loc="left", fontweight="bold")
        b.set_title(f"{N[k]}: PE, now {pe.dropna().iloc[-1]:.1f}. Cheapest fifth is below {lo:.1f}, dearest fifth above {hi:.1f}" + (" (in today's consolidated terms)" if k in ("n50", "n100") else "") + (f". Capped at {cap}" if np.nanmax(pe) > cap else ""), loc="left", fontsize=9.5, color=MUT)
        if k != "micro250":
            v = pd.Timestamp("2021-03-31"); b.axvline(v, color=INK, lw=.8, ls=":"); b.annotate("PE switches to\nconsolidated earnings", (v, b.get_ylim()[1]), xytext=(4, -2), textcoords="offset points", va="top", fontsize=8, color=MUT)
    f.legend(handles=[Line2D([], [], color=c, lw=3, label=l) for c, l in ((BLUE, "PE in its cheapest fifth"), (GREY, "middle"), (RED, "PE in its dearest fifth (or index loss-making)"))], loc="upper left", borderaxespad=0, bbox_to_anchor=(.12, .935 if len(keys) < 3 else .925), ncol=3, frameon=False)
    save(f, name)
pe_over_price(["n50", "n100"], "chart3_pe_price_large", 60); pe_over_price(["mid150", "small250", "micro250"], "chart4_pe_price_smid", 120)
# 5 scatter
f, ax = plt.subplots(1, 2, figsize=(11, 4.4)); m = M["n50"]; x = 1 / m.ey_adj
for a, h, t in zip(ax, (1, 12), ("next 1 month", "next 12 months")):
    z = pd.DataFrame({"x": x, "y": m[f"f{h}"] * 100}).dropna(); e = z.index < "2010"
    a.scatter(z.x[e], z.y[e], s=20, color=BLUE, alpha=.65, lw=0, label="1999 to 2009"); a.scatter(z.x[~e], z.y[~e], s=20, color="#eda100", alpha=.75, lw=0, label="2010 onward")
    a.axhline(0, color="#898781", lw=.8); a.set_xlabel("PE at month-end (consolidated-equivalent)"); a.set_ylabel(f"% return, {t}")
    r1, r2 = (ss.spearmanr(z.x[q], z.y[q])[0] for q in (e, ~e)); a.set_title(f"{t.capitalize()}: rank corr. {r1:.2f} before 2010, {r2:.2f} since", loc="left", fontsize=10.5, fontweight="bold")
ax[0].legend(frameon=False, loc="upper right"); f.suptitle("Nifty 50: starting PE against what happened next", x=.01, ha="left", fontweight="bold"); f.tight_layout(); save(f, "chart5_scatter")
