"""Charts for the report and data files for the tracker page. Usage: 08_outputs.py <folder for page data>"""
import importlib, json, sys, matplotlib; matplotlib.use("Agg"); import matplotlib.dates; import matplotlib.pyplot as plt; from common import *
H = importlib.import_module("04_holdout"); OUT = sys.argv[1]; me = str(H.px.index[-1].date())
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8a8a85", "figure.facecolor": "white", "font.size": 11})
C = {"Tested rule": "#d6127e", "Equal-weight sectors": "#a8551b", "Nifty 500": "#13242e"}
S = {"Tested rule": H.G, "Equal-weight sectors": H.G_EW.reindex(H.G.index), "Nifty 500": H.n5.reindex(H.G.index)}
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
for a, (lo, hi), t in zip(ax, ((START, SPLIT), (H.H0, H.END)), ("2006 to 2016, used to pick the rule: it won", "2017 to Dec 2026, held out: it lagged")):
    ends = []
    for k, s in S.items(): v = (1 + s.loc[lo:hi]).cumprod(); a.plot(v.index, v, color=C[k], lw=2 if k == "Tested rule" else 1.5); ends.append([np.log(v.iloc[-1]), v.iloc[-1], k])
    a.set_yscale("log"); a.set_title(t, loc="left", fontsize=12, weight="bold"); a.grid(axis="y", color="#e6e6e0", lw=.8); a.set_yticks([.5, 1, 2, 3, 4]); a.set_yticklabels(["₹0.5", "₹1", "₹2", "₹3", "₹4"]); a.minorticks_off(); a.set_ylim(.4, 5.2); a.xaxis.set_major_locator(matplotlib.dates.YearLocator(2)); a.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    ends.sort(); y = None
    for e in ends: y = e[0] if y is None else max(e[0], y + .11); a.annotate(f"{e[2]} ₹{e[1]:.2f}", (1.01, np.exp(y)), xycoords=("axes fraction", "data"), va="center", color=C[e[2]], fontsize=10)
fig.text(.01, .01, "Growth of ₹1 with dividends, after 0.25% trading cost per side, before tax. Log scale.", fontsize=9, color="#555"); fig.tight_layout(rect=(0, .03, 1, 1), w_pad=2); fig.savefig(RES + "/chart1_growth.png", dpi=130)
G = pd.read_csv(RES + "/grid_both_periods.csv"); fig, a = plt.subplots(figsize=(8, 6)); x, y = G.design_ex_ew * 100, G.heldout_ex_ew * 100; r = G.rule == name(H.RULE)
a.axhline(0, color="#8a8a85", lw=1); a.axvline(0, color="#8a8a85", lw=1); a.scatter(x[~r], y[~r], s=34, color="#5b7886", alpha=.7, lw=0); a.scatter(x[r], y[r], s=110, color="#d6127e", edgecolor="white"); a.annotate("Rule picked in 2016", (x[r].iloc[0], y[r].iloc[0]), xytext=(4.3, -3.2), textcoords="data", ha="left", color="#d6127e", weight="bold")
a.set_xlabel("2006 to 2016: excess over equal-weight sectors, % a year"); a.set_ylabel("2017 to 2026: excess over equal-weight sectors, % a year"); a.set_title("Good settings before 2017 were not good settings after", loc="left", weight="bold", fontsize=12); a.grid(color="#eeeeea"); a.set_axisbelow(True); fig.tight_layout(); fig.savefig(RES + "/chart2_settings.png", dpi=130)
def dump(n, rows): json.dump({"rows": rows, "meta": [{"label": "Made by", "value": "scripts/ in study 004, github.com/ar-sinha/quant-research", "type": "text"}, {"label": "Data to", "value": me, "type": "text"}]}, open(f"{OUT}/{n}.json", "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
T = pd.read_csv(RES + "/tracker.csv", index_col=0); T.index.name = "sector"; T = T.reset_index()
rows = [{"sector": t.sector, **{f"x{m}": round(t[f"x{m}"] * 100, 1) for m in (1, 3, 6, 9, 12)}, **{f"r{m}": round(t[f"r{m}"] * 100, 1) for m in (1, 3, 6, 9, 12)}, "rank9": t.rank9, "vs200": round(t.vs200 * 100, 1), "status": "On" if t.trigger_on else "Off", "since": t.on_since if isinstance(t.on_since, str) else "", "as_of": me} for _, t in T.iterrows()]; dump("sectors", rows)
g = []
for p, lo, hi in (("design", START, SPLIT), ("heldout", H.H0, H.END)):
    v = pd.DataFrame({k: (1 + s.loc[lo:hi]).cumprod().resample("ME").last() for k, s in S.items()}); base = lo - pd.Timedelta(days=1)
    g.append({"period": p, "month": str(base.date()), "rule": 1, "equal": 1, "n500": 1}); g += [{"period": p, "month": str(min(d, H.END).date()), "rule": round(q.iloc[0], 4), "equal": round(q.iloc[1], 4), "n500": round(q.iloc[2], 4)} for d, q in v.iterrows()]
dump("growth", g)
P = pd.read_csv(RES + "/performance.csv"); nm = {"Rule": "Tested rule"}; pick = P[P.strategy != "Nifty 50"]
dump("results", [{"strategy": nm.get(s, s), **{f"{a}_{k}": round(q[c].iloc[0] * 100, 1) for a, pn in (("d", "design 2006-2016"), ("h", "held-out 2017-2026")) for k, c in (("cagr", "CAGR"), ("dd", "maxDD")) for q in [P[(P.strategy == s) & (P.period == pn)]]}} for s in pick.strategy.unique()])
dump("settings", [{"rule": q.rule, "design": round(q.design_ex_ew * 100, 2), "heldout": round(q.heldout_ex_ew * 100, 2), "picked": int(q.rule == name(H.RULE))} for q in G.itertuples()])
