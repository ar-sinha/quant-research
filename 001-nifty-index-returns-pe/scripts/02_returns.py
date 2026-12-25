"""Performance and rolling returns. Usage: python 02_returns.py <study_dir>"""
import sys, numpy as np, pandas as pd
S = sys.argv[1]; K = ["n50", "n100", "mid150", "small250", "micro250"]
T = pd.concat({k: pd.read_csv(f"{S}/data/{k}_tri.csv", parse_dates=["date"]).set_index("date").totalreturnsindex for k in K}, axis=1).sort_index()
cash = pd.read_csv(f"{S}/data/cash1d_price.csv", parse_dates=["date"]).set_index("date").close.resample("ME").last().pct_change().dropna()
RF0 = 1.06 ** (1 / 12) - 1  # ASSUMPTION: 6% a year before Feb-2011, where the overnight-rate index has no data
def stats(s, k):
    s = s.dropna(); yrs = (s.index[-1] - s.index[0]).days / 365.25; r = s.pct_change().dropna()
    dd = s / s.cummax() - 1; tr = dd.idxmin(); pk = s[:tr].idxmax(); rec = s[tr:][s[tr:] >= s[pk]]
    m = s.resample("ME").last().pct_change().dropna()
    cagr = (s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1; vol = m.std() * 12 ** .5
    f = cash.reindex(m.index).fillna(RF0).values
    ex = m.values - f
    return dict(index=k, start=s.index[0].date(), end=s.index[-1].date(), years=round(yrs, 1), multiple=s.iloc[-1] / s.iloc[0], cagr=cagr, vol_m=vol,
        sharpe=ex.mean() * 12 / vol, sortino=ex.mean() * 12 / (np.sqrt((np.minimum(ex, 0) ** 2).mean()) * 12 ** .5), maxdd=dd.min(), calmar=cagr / -dd.min(),
        peak=pk.date(), trough=tr.date(), recovered=rec.index[0].date() if len(rec) else None, uw_years=((rec.index[0] if len(rec) else s.index[-1]) - pk).days / 365.25)
W = {"own_longest": None, "common_2005": "2005-04-01", "live_mid_small_2016": "2016-04-01", "live_micro_2021": "2021-05-10",
     "2005-2010": ("2005-04-01", "2010-12-31"), "2011-2015": ("2010-12-31", "2015-12-31"), "2016-2020": ("2015-12-31", "2020-12-31"), "2021-2026": ("2020-12-31", None)}
out = []
for w, a in W.items():
    for k in K:
        s = T[k] if a is None else (T.loc[a:, k] if isinstance(a, str) else T.loc[a[0]:a[1], k])
        out.append(dict(window=w, **stats(s, k)))
P = pd.DataFrame(out); P.to_csv(f"{S}/results/performance.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
print(P.round(3).to_string())
# rolling returns: every trading-day start, end = last observation on/before start + n years
def roll(s, n):
    s = s.dropna(); e = s.index + pd.DateOffset(years=n); ok = e <= s.index[-1]
    return pd.Series((s.asof(e[ok]).values / s[ok].values) ** (1 / n) - 1, index=s.index[ok])
rows = []; RR = {}
for w, a in {"common_2005": "2005-04-01", "own_longest": None, "live_2016": "2016-04-01"}.items():
    for n in (1, 3, 5, 7, 10):
        R = pd.concat({k: roll(T[k] if a is None else T.loc[a:, k], n) for k in K}, axis=1)
        if R.dropna().empty: continue
        if w == "common_2005": RR[n] = R; R.to_csv(f"{S}/results/rolling_{n}y_common.csv")
        for k in K:
            x = R[k].dropna(); b = R[[k, "n50"]].dropna() if k != "n50" else None
            rows.append(dict(window=w, years=n, index=k, n=len(x), median=x.median(), mean=x.mean(), p10=x.quantile(.1), p90=x.quantile(.9), min=x.min(), max=x.max(), pct_neg=(x < 0).mean(),
                 pct_gt12=(x > .12).mean(), pct_beat_n50=(b[k] > b.n50).mean() if b is not None else np.nan))
Q = pd.DataFrame(rows); Q.to_csv(f"{S}/results/rolling_summary.csv", index=False); print(Q.round(3).to_string())
# paired block bootstrap of monthly returns (12-month blocks): CAGR and rolling-median gaps against Nifty 50
M = np.log(T.loc["2005-04-01":].resample("ME").last()).diff().dropna(); M = M[:-1]  # drop part month Dec-2026
rng = np.random.default_rng(1); n = len(M); B = 5000; X = M.values
st = rng.integers(0, n, (B, n // 12 + 1)); ix = ((st[:, :, None] + np.arange(12)) % n).reshape(B, -1)[:, :n]
ann = np.exp(X[ix].mean(1) * 12) - 1
cs = np.concatenate([np.zeros((B, 1, 5)), X[ix].cumsum(1)], 1)
bo = []
for j, k in enumerate(K[1:], 1):
    d = ann[:, j] - ann[:, 0]; bo.append(dict(index=k, stat="CAGR gap", est=np.exp(X[:, j].mean() * 12) - np.exp(X[:, 0].mean() * 12), lo=np.quantile(d, .025), hi=np.quantile(d, .975), p_gt0=(d > 0).mean()))
    for y in (3, 5):
        h = 12 * y; med = lambda c: np.median(np.exp((c[..., h:, :] - c[..., :-h, :]) / y) - 1, axis=-2)
        m = med(cs); d = m[:, j] - m[:, 0]; e = med(np.vstack([np.zeros(5), X.cumsum(0)]))
        bo.append(dict(index=k, stat=f"median {y}y rolling gap", est=e[j] - e[0], lo=np.quantile(d, .025), hi=np.quantile(d, .975), p_gt0=(d > 0).mean()))
bo = pd.DataFrame(bo); bo.to_csv(f"{S}/results/bootstrap_vs_n50.csv", index=False); print(bo.round(3).to_string())
best = pd.DataFrame({y: np.bincount(np.median(np.exp((cs[:, 12*y:] - cs[:, :-12*y]) / y) - 1, axis=1).argmax(1), minlength=5) / B for y in (1, 3, 5)}, index=K); print("P(best median)\n", best)
best.to_csv(f"{S}/results/bootstrap_prob_best_median.csv")
print(M.corr().round(2))
