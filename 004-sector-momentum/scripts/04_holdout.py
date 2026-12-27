"""Held-out period (Jan 2017 on) for the rule fixed in chosen_rule.json, then robustness checks."""
import json, sys; from common import *; from concurrent.futures import ProcessPoolExecutor
px, b, cash = load(); ME = month_ends(px.index); ME = ME[ME >= START - pd.Timedelta(days=3)]
RULE = json.load(open(RES + "/chosen_rule.json")); END = px.index[-1]; H0 = pd.Timestamp("2017-01-01")
EWR = dict(kind="ew", J=1); n5 = b["Nifty 500"].pct_change()
def run(rule, px=px, b=b, cash=cash, **k):
    W = targets(px, b, rule); return simulate(px, b, cash, W[W.index >= ME[0]], **k)
def cmp(s, base):
    j = pd.concat([monthly(s), monthly(base)], axis=1, join="inner").dropna(); d = j.iloc[:, 0] - j.iloc[:, 1]; m, lo, hi, p = boot(d)
    return dict(excess=m, lo=lo, hi=hi, p_one_sided=p, IR=d.mean() / d.std() * 12 ** .5, months_ahead=(d > 0).mean())
def allruns(r):
    s, to = run(r); o = dict(rule=name(r))
    for n, a, z in (("design", START, SPLIT), ("heldout", H0, END)):
        x = s.loc[a:z]; o[n + "_CAGR"] = perf(x)["CAGR"]
        for k, y in (("ew", G_EW), ("n500", n5)): d = (monthly(x) - monthly(y.reindex(x.index))); o[f"{n}_ex_{k}"] = d.mean() * 12; o[f"{n}_IR_{k}"] = d.mean() / d.std() * 12 ** .5
    return o
G_EW, TEW = run(EWR); G, TO = run(RULE)
if __name__ == "__main__":
    print("RULE", name(RULE)); S = {"Rule": (G, TO), "Equal-weight sectors": (G_EW, TEW), **{k: (b[k].pct_change(), None) for k in b}}
    rows = []
    for n, a, z in (("design 2006-2016", START, SPLIT), ("held-out 2017-2026", H0, END), ("full", START, END)):
        for k, (s, t) in S.items():
            x = s.reindex(G.index).loc[a:z]; rows.append({"period": n, "strategy": k, **perf(x, cash, t.loc[a:z] if t is not None else None)})
    P = pd.DataFrame(rows); P.to_csv(RES + "/performance.csv", index=False); print(P.round(3).to_string())
    c = [{"period": n, "against": k, **cmp(G.loc[a:z], s.reindex(G.index).loc[a:z])} for n, a, z in (("design", START, SPLIT), ("held-out", H0, END), ("full", START, END)) for k, (s, _) in S.items() if k != "Rule"]
    C = pd.DataFrame(c); C.to_csv(RES + "/excess_returns.csv", index=False); print(C.round(3).to_string())
    with ProcessPoolExecutor() as ex: A = pd.DataFrame(list(ex.map(allruns, rules(), chunksize=8)))
    A.to_csv(RES + "/grid_both_periods.csv", index=False)
    print("held-out: share of rules beating EW", (A.heldout_ex_ew > 0).mean(), "N500", (A.heldout_ex_n500 > 0).mean(), "| rank corr of design vs held-out IR", A.design_IR_ew.corr(A.heldout_IR_ew, method="spearman"))
    print(A.sort_values("heldout_IR_ew", ascending=False).head(10).round(3).to_string()); print(A[A.rule.str.startswith("trigger")].round(3).to_string())
    print("chosen rule's held-out rank:", int(A.heldout_IR_ew.rank(ascending=False)[A.rule == name(RULE)].iloc[0]))
    yr = pd.DataFrame({k: (1 + s.reindex(G.index)).groupby(G.index.year).prod() - 1 for k, (s, _) in S.items()}); yr.to_csv(RES + "/by_year.csv"); print(yr.round(3).to_string())
