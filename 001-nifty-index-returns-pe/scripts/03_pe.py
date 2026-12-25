"""PE vs forward TRI returns. Usage: python 03_pe.py <study_dir>
Signal at month-end t, forward return from t to t+h months. Earnings yield (EY=1/PE) is used in regressions:
it stays well behaved when index earnings go near zero (Smallcap 250 PE hits 44,711); blank PE = index loss."""
import sys, numpy as np, pandas as pd
from scipy import stats as ss
S = sys.argv[1]; K = ["n50", "n100", "mid150", "small250", "micro250"]; H = [1, 3, 6, 12, 24, 36, 60]
rng = np.random.default_rng(7); pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 300)
END = "2026-11-30"  # last complete month
def rd(k, w): return pd.read_csv(f"{S}/data/{k}_{w}.csv", parse_dates=["date"]).set_index("date")
D, M = {}, {}
for k in K:
    d = pd.DataFrame({"tri": rd(k, "tri").totalreturnsindex, "px": rd(k, "price").close}).join(rd(k, "pe")[["pe", "pb"]], how="outer")
    d.loc[d.pe > 200, "pe_plot"] = np.nan
    D[k] = d; m = d.resample("ME").last(); m["pe"] = d.pe.groupby(pd.Grouper(freq="ME")).apply(lambda x: x.iloc[-1] if len(x) else np.nan)
    m = m[:END]; first = d.pe.first_valid_index()
    m["ey"] = 1 / m.pe; m.loc[m.pe.isna() & (m.index >= first), "ey"] = 0.0  # loss-making index: yield floored at 0 = most expensive
    m["ey_adj"] = m.ey  # splice standalone history to consolidated level using the 31-Mar-2021 one-day jump net of price move
    if k in ("n50", "n100"):
        j = d.pe["2021-03-31"] / d.pe["2021-03-30"] / (d.px["2021-03-31"] / d.px["2021-03-30"]); m.loc[:"2021-03-30", "ey_adj"] = m.ey / j; print(k, "31-Mar-2021 PE factor", round(j, 4))
    m["by"] = 1 / m.pb
    for h in H: m[f"f{h}"] = m.tri.shift(-h) / m.tri - 1
    M[k] = m
def ols(x, y): X = x - x.mean(); return (X * y).sum() / (X * X).sum()
def boot_p(sig, r, h, B=3000):
    """Null: returns unpredictable, signal AR(1), shocks drawn jointly (handles overlap, persistence and Stambaugh bias).
    Returns one-sided p for corr >= observed (cheap -> higher return)."""
    x = sig.values; lr = r.values; n = len(x)  # lr[t] = log return over month t (t-1 -> t)
    a, b = x[:-1], x[1:]; rho = ols(a, b); rho = min(rho + (1 + 3 * rho) / n, .995); v = b - rho * a; v = v - v.mean(); u = lr[1:] - lr[1:].mean()
    def corr(x, lr):
        c = np.concatenate([np.zeros((x.shape[0], 1)), lr[:, 1:].cumsum(1)], 1); f = c[:, h:] - c[:, :-h]; g = x[:, :n - h]
        f = f - f.mean(1, keepdims=True); g = g - g.mean(1, keepdims=True); return (f * g).sum(1) / np.sqrt((f * f).sum(1) * (g * g).sum(1))
    obs = corr(x[None], lr[None])[0]; i = rng.integers(0, n - 1, (B, n + 60)); V = v[i]; U = u[i]; X = np.zeros((B, n + 60))
    for t in range(1, n + 60): X[:, t] = rho * X[:, t - 1] + V[:, t]
    s = corr(X[:, 60:], U[:, 60:]); return obs, (s >= obs).mean(), np.quantile(s, [.025, .975])
rows = []
SPEC = {"PE (as published)": ("ey", None, None), "PE spliced for 2021 change": ("ey_adj", None, None), "PE pre-Mar-2021 only": ("ey", None, "2021-02-28"),
        "PE spliced, 2010 onward": ("ey_adj", "2010-01-31", None), "PB": ("by", None, None)}
for k in K:
    for nm, (c, a, b) in SPEC.items():
        if nm == "PE spliced for 2021 change" and k not in ("n50", "n100") or (nm != "PE (as published)" and nm != "PB" and k in ("mid150", "small250", "micro250")): continue
        s = M[k].loc[a:b, [c, "tri"]].dropna(); lr = np.log(s.tri).diff().fillna(0)
        for h in H:
            if len(s) < h + 30: continue
            y = (s.tri.shift(-h) / s.tri - 1).dropna(); x = s[c].reindex(y.index)
            o, p, q = boot_p(s[c], lr, h); sp = ss.spearmanr(-x, y)[0]
            rows.append(dict(index=k, signal=nm, h=h, n=len(y), indep=round(len(s) / h, 1), corr_yield=o, spearman_PE_vs_return=sp, r2=o * o, null_lo=q[0], null_hi=q[1], p_one_sided=p))
C = pd.DataFrame(rows); C.to_csv(f"{S}/results/pe_forward_correlation.csv", index=False); print(C.round(3).to_string())
# contemporaneous (mechanical) link
for k in K:
    a = M[k][["pe", "px"]].dropna(); a = a[a.pe < 200]; z = np.log(a).diff().dropna(); print(k, "same-month corr of PE change and price change", round(z.corr().iloc[0, 1], 2))
# quintiles: full-sample (hindsight) and real-time expanding percentile (needs 60m history)
def rank_live(s, mn=60): return s.expanding(mn).apply(lambda x: (x < x.iloc[-1]).mean() + .5 * (x == x.iloc[-1]).mean() , raw=False)
B = []
for k in K:
    m = M[k]; c = "ey_adj"; full = (-m[c].dropna()).rank(pct=True); live = rank_live(-m[c].dropna(), 60 if k != "micro250" else 36)
    for nm, pct in (("full-sample", full), ("real-time", live)):
        q = pd.cut(pct, [-.01, .2, .4, .6, .8, 1.01], labels=["1 cheapest", "2", "3", "4", "5 dearest"])
        for b in list(q.cat.categories) + ["all"]:
            i = q.index[q.notna()] if b == "all" else q.index[q == b]
            r = dict(index=k, ranking=nm, bucket=b, months=len(i), pe_lo=1 / m[c][i].max() if len(i) else np.nan, pe_hi=1 / m[c][i].min() if len(i) and m[c][i].min() > 0 else np.nan)
            for h in (1, 3, 12, 36, 60):
                z = m.loc[i, f"f{h}"].dropna(); r[f"n{h}"] = len(z); r[f"mean{h}"] = z.mean(); r[f"med{h}"] = z.median(); r[f"up{h}"] = (z > 0).mean() if len(z) else np.nan
            B.append(r)
B = pd.DataFrame(B); B.to_csv(f"{S}/results/pe_buckets.csv", index=False)
print(B[["index", "ranking", "bucket", "months", "pe_lo", "pe_hi", "mean1", "med1", "up1", "mean3", "mean12", "up12", "n12", "mean36", "up36", "n36"]].round(3).to_string())
# absolute PE bands
A = []
for k in K:
    m = M[k]; pe = 1 / m.ey_adj.replace(0, 1e-9)
    e = [0, 15, 18, 21, 24, 1e12] if k in ("n50", "n100") else [0, 25, 30, 35, 45, 1e12]
    q = pd.cut(pe, e)
    for b in q.cat.categories:
        i = q.index[q == b]; r = dict(index=k, band=str(b), months=len(i), spells=int(((q == b) & (q.shift() != b)).sum()))
        for h in (1, 12, 36): z = m.loc[i, f"f{h}"].dropna(); r[f"n{h}"] = len(z); r[f"mean{h}"] = z.mean(); r[f"up{h}"] = (z > 0).mean() if len(z) else np.nan; r[f"worst{h}"] = z.min()
        A.append(r)
A = pd.DataFrame(A); A.to_csv(f"{S}/results/pe_bands.csv", index=False); print(A.round(3).to_string())
# out-of-sample R2 against expanding mean (Goyal-Welch)
O = []
for k in ("n50", "n100"):
    for c in ("ey_adj", "by"):
        for h in (1, 12, 36):
            s = M[k][[c, f"f{h}"]].dropna(); e1 = e0 = 0; N = 0
            for t in range(60 + h, len(s)):
                tr = s.iloc[:t - h + 1]; x, y = tr[c].values, tr[f"f{h}"].values; b = max(ols(x, y), 0); f = y.mean() + b * (s[c].iloc[t] - x.mean()); a = s[f"f{h}"].iloc[t]
                e1 += (a - f) ** 2; e0 += (a - y.mean()) ** 2; N += 1
            O.append(dict(index=k, signal=c, h=h, n=N, oos_r2=1 - e1 / e0))
O = pd.DataFrame(O); O.to_csv(f"{S}/results/oos_r2.csv", index=False); print(O.round(3))
# timing rules, Nifty 50 / 100, monthly, signal at month-end t applied to month t+1; 0.1% cost per switch; no tax
cash = rd("cash1d", "price").close.resample("ME").last().pct_change(); G = []
for k in ("n50", "n100"):
    m = M[k]; pct = rank_live(-m.ey_adj.dropna()); r = m.tri.pct_change(); cs = cash.reindex(m.index).fillna(1.06 ** (1 / 12) - 1)
    i = pct.dropna().index[0]; w0 = {"Buy and hold": pct * 0 + 1, "Hold only when PE in cheaper half": (pct <= .5) * 1., "Exit only in dearest fifth": (pct <= .8) * 1., "Hold only in cheapest fifth": (pct <= .2) * 1.}
    for nm, w in w0.items():
        w = w[i:]; wl = w.shift(1).dropna(); g = wl * r.reindex(wl.index) + (1 - wl) * cs.reindex(wl.index) - .001 * w.diff().abs().shift(1).reindex(wl.index).fillna(0)
        base = wl.mean() * r.reindex(wl.index) + (1 - wl.mean()) * cs.reindex(wl.index)
        for tag, x in ((nm, g), (nm + " | static mix, same equity", base)):
            if nm == "Buy and hold" and "static" in tag: continue
            c = (1 + x).cumprod(); G.append(dict(index=k, rule=tag, start=wl.index[0].date(), equity=wl.mean(), cagr=c.iloc[-1] ** (12 / len(x)) - 1, vol=x.std() * 12 ** .5, sharpe=(x - cs.reindex(x.index)).mean() * 12 / (x.std() * 12 ** .5), maxdd=(c / c.cummax().clip(lower=1) - 1).min(), switches=int(w.diff().abs().sum())))
G = pd.DataFrame(G); G.to_csv(f"{S}/results/timing_rules.csv", index=False); print(G.round(3).to_string())
# where are we now
for k in K:
    d = D[k]; p = d.pe.dropna(); a = p.copy(); a[:"2021-03-30"] *= .8321 if k == "n50" else .8646 if k == "n100" else 1
    print(k, "PE now", p.index[-1].date(), p.iloc[-1], "pct of history (spliced)", round((a <= a.iloc[-1]).mean(), 2), "since Apr-2021", round((p["2021-04-01":] <= p.iloc[-1]).mean(), 2), "median since Apr21", round(p["2021-04-01":].median(), 1))
