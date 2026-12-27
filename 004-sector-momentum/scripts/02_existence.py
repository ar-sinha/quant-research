"""Does past sector return predict future sector return? Full sample, split by period. Descriptive; no rule is chosen here."""
from common import *; from scipy.stats import rankdata
px, b, cash = load(); me = month_ends(px.index); P = px.loc[me]; EW = P.pct_change().mean(axis=1)
def nw(x, L):
    x = np.asarray(x); n = len(x); e = x - x.mean(); v = e @ e / n
    for l in range(1, L + 1): v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return x.mean(), x.mean() / np.sqrt(v / n)
def ics(P, J, K, a, z, mn=6):
    s = past(P, J); f = P.shift(-K) / P - 1; o = {}
    for d in P.index:
        if not (a <= d <= z): continue
        q = pd.concat([s.loc[d], f.loc[d]], axis=1).dropna()
        if len(q) >= mn: o[d] = np.corrcoef(rankdata(q.iloc[:, 0]), rankdata(q.iloc[:, 1]))[0, 1]
    return pd.Series(o)
end = px.index[-1]; per = {"all": (START, end), "2006-2016": (START, SPLIT), "2017-2026": (SPLIT, end)}
def fam(P, per, Js, Ks):
    R = []
    for J in Js:
        for K in Ks:
            for n, (a, z) in per.items():
                x = ics(P, J, K, a, z); m, t = nw(x, max(K, 3)); R.append((n, J, K, len(x), m, t))
    return pd.DataFrame(R, columns=["period", "J", "K", "months", "mean_rank_corr", "t"])
if __name__ == "__main__":
    o = fam(P, per, (1, 3, 6, 9, 12, "12-1", 24, 36), (1, 3, 6, 12)); o.to_csv(RES + "/rank_correlation.csv", index=False)
    print(o.pivot(index=["J", "K"], columns="period", values=["mean_rank_corr", "t"]).round(3).to_string())
    # event time: top 3 minus bottom 3 and top 3 minus average, each month after ranking
    R = P.pct_change(); rows = []
    for J in (1, 6, 12):
        s = past(P, J)
        for n, (a, z) in per.items():
            for h in range(1, 37):
                x = []; y = []
                for i, d in enumerate(P.index):
                    if i + h >= len(P) or not (a <= d <= z): continue
                    q = s.loc[d].dropna()
                    if len(q) < 6: continue
                    q = q.sort_values(); r = R.iloc[i + h]; x.append(r[q.index[-3:]].mean() - r[q.index[:3]].mean()); y.append(r[q.index[-3:]].mean() - r[q.index].mean())
                rows.append((J, n, h, np.mean(x), np.mean(x) / np.std(x) * len(x) ** .5, np.mean(y)))
    e = pd.DataFrame(rows, columns=["J", "period", "month_after", "top3_minus_bottom3", "t", "top3_minus_average"]); e.to_csv(RES + "/event_time.csv", index=False)
    g = e.assign(b=pd.cut(e.month_after, [0, 1, 3, 6, 12, 24, 36])).groupby(["J", "period", "b"], observed=True)[["top3_minus_bottom3", "top3_minus_average"]].mean() * 100
    print(g.unstack("b").round(2).to_string())
    # how long does a sector stay in the 6-month top 3?
    s = past(P, 6); T = s.rank(axis=1, ascending=False) <= 3; ok = s.notna().sum(axis=1) >= 6; T = T[ok]
    print("still top 3 after h months:", {h: round(float((T & T.shift(-h, fill_value=False)).iloc[:-h].sum().sum() / T.iloc[:-h].sum().sum()), 2) for h in (1, 3, 6, 12, 24)})
