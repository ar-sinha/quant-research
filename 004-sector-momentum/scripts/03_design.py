"""DESIGN PERIOD ONLY (signals Apr 2006 to Dec 2016). Runs the 116 rules and fixes one."""
import json; from common import *; from concurrent.futures import ProcessPoolExecutor
px, b, cash = load(); D0 = START; cut = px.index <= SPLIT; px, b, cash = px[cut], b[cut], cash[cut]
me = month_ends(px.index); me = me[me >= D0 - pd.Timedelta(days=3)]
def tg(r):
    W = targets(px, b, r); return W[W.index >= me[0]]
ew = simulate(px, b, cash, tg(dict(kind="ew", J=1)))[0]; n5 = b["Nifty 500"].pct_change()
def run(r):
    s, to = simulate(px, b, cash, tg(r)); p = perf(s, cash, to); m = monthly(s)
    for k, x in (("ew", ew), ("n500", n5)):
        d = (m - monthly(x.reindex(s.index))).dropna(); p[f"excess_{k}"] = d.mean() * 12; p[f"IR_{k}"] = d.mean() / d.std() * 12 ** .5
    return {**r, "rule": name(r), "from": s.index[0].date(), **p}
if __name__ == "__main__":
    with ProcessPoolExecutor() as ex: o = pd.DataFrame(list(ex.map(run, rules(), chunksize=8)))
    ax = {"J": [1, 3, 6, 9, 12], "N": [1, 2, 3, 4], "X": [0, .05, .10, .15]}
    def nb(i, j):
        a, c = o.loc[i], o.loc[j]
        if a.kind != c.kind: return False
        dif = 0
        for k in ("J", "N", "X", "buf", "filt"):
            if pd.isna(a[k]) and pd.isna(c[k]) or a[k] == c[k]: continue
            if k == "J":
                if "12-1" in (a.J, c.J): ok = {a.J, c.J} == {"12-1", 12}
                else: ok = abs(ax["J"].index(a.J) - ax["J"].index(c.J)) == 1
            elif k in ("N", "X"): ok = abs(ax[k].index(a[k]) - ax[k].index(c[k])) == 1
            else: ok = True
            if not ok: return False
            dif += 1
        return dif <= 1
    o["smoothed_IR"] = [np.mean([o.IR_ew[j] for j in o.index if nb(i, j)]) for i in o.index]
    o = o.sort_values("smoothed_IR", ascending=False); o.to_csv(RES + "/design_grid.csv", index=False)
    c = ["rule", "CAGR", "vol", "sharpe", "maxDD", "turnover_pa", "excess_ew", "IR_ew", "excess_n500", "IR_n500", "smoothed_IR"]
    print(o[c].head(15).round(3).to_string()); print(o[c].tail(5).round(3).to_string()); print("share beating EW", (o.excess_ew > 0).mean(), "N500", (o.excess_n500 > 0).mean())
    print("EW", perf(ew, cash)); print("N500", perf(n5.reindex(ew.index), cash))
    w = o.iloc[0]; r = {k: (v.item() if hasattr(v, "item") else v) for k, v in w[["kind", "J", "N", "buf", "filt", "X"]].items() if pd.notna(v)}
    for k in ("N", "buf", "filt"): r[k] = int(r[k]) if k in r else None
    json.dump({k: v for k, v in r.items() if v is not None}, open(RES + "/chosen_rule.json", "w")); print("CHOSEN", r)
