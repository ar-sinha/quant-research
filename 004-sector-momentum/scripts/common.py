"""Shared loading and back-test engine. HIST = folder of <index>__tri.csv files; CASH = cash1d_price.csv."""
import os, numpy as np, pandas as pd
HIST = os.environ["HIST"]; CASH = os.environ["CASH"]; RES = os.environ["RES"]
SECT = {"Auto":"nifty_auto","Private Bank":"nifty_private_bank","PSU Bank":"nifty_psu_bank","FMCG":"nifty_fmcg","IT":"nifty_it",
        "Metal":"nifty_metal","Realty":"nifty_realty","Energy":"nifty_energy","Healthcare":"nifty_healthcare","Infrastructure":"nifty_infrastructure"}
EXTRA = {"Financial Services":"nifty_financial_services","Oil & Gas":"nifty_oil_gas","Commodities":"nifty_commodities"}
BENCH = {"Nifty 500":"nifty_500","Nifty 50":"nifty_50","Momentum 30":"nifty_200_momentum_30"}
SPLIT = pd.Timestamp("2016-12-31"); START = pd.Timestamp("2006-04-01")
def rd(slug, kind="tri"):
    return pd.read_csv(f"{HIST}/{slug}__{kind}.csv", comment="#", parse_dates=["date"]).set_index("date")["value"].sort_index()
def load(names=SECT, kind="tri"):
    bench = pd.DataFrame({k: rd(v, kind) for k, v in BENCH.items()})
    idx = bench["Nifty 500"].dropna().index
    px = pd.DataFrame({k: rd(v, kind) for k, v in names.items()}).reindex(idx).ffill(limit=3)
    c = pd.read_csv(CASH, parse_dates=["date"]).drop_duplicates("date").set_index("date")["close"].sort_index()
    cr = c.reindex(idx.union(c.index)).ffill().reindex(idx).pct_change()
    days = pd.Series(idx, idx).diff().dt.days
    cr = cr.where(cr.notna() & (idx > c.index[0]), 1.06 ** (days / 365.25) - 1).fillna(0)
    b = bench.reindex(idx).ffill(limit=3)
    keep = idx >= "2005-04-01"
    return px[keep], b[keep], cr[keep]
def month_ends(idx):
    s = pd.Series(idx, idx); m = s.groupby(idx.to_period("M")).max()
    if (idx[-1] + pd.offsets.BDay(3)).month == idx[-1].month: m = m[:-1]   # drop an unfinished month
    return pd.DatetimeIndex(m.values)
def past(P, J):
    """P: month-end prices. J months, or '12-1' for 12 months skipping the latest."""
    return P.shift(1) / P.shift(12) - 1 if J == "12-1" else P / P.shift(J) - 1
def targets(px, bench, rule, me=None):
    """Target weights at each month end. Columns: sectors + 'N500' + 'CASH'."""
    me = month_ends(px.index) if me is None else me
    P = px.loc[me]; kind = rule["kind"]; sig = past(P, rule["J"]); W = pd.DataFrame(0.0, index=me, columns=[*px.columns, "N500", "CASH"])
    held = []
    if kind == "rank":
        above = (px > px.rolling(200).mean()).loc[me]
        for d in me:
            s = sig.loc[d].dropna().sort_values(ascending=False)
            if len(s) < 5: W.loc[d] = np.nan; continue
            rk = {k: i + 1 for i, k in enumerate(s.index)}; N = rule["N"]
            held = [h for h in held if rk.get(h, 99) <= N + rule["buf"]]
            for k in s.index:
                if len(held) >= N: break
                if k not in held: held.append(k)
            for h in held: W.loc[d, "CASH" if rule["filt"] and not above.loc[d, h] else h] += 1 / N
    elif kind == "trigger":
        ex = sig.sub(past(bench["Nifty 500"].loc[me].to_frame("b"), rule["J"])["b"], axis=0)
        for d in me:
            e = ex.loc[d].dropna()
            if len(e) < 5: W.loc[d] = np.nan; continue
            held = [k for k in e.index if e[k] > rule["X"] or (k in held and e[k] > 0)]
            if held: W.loc[d, held] = 1 / len(held)
            else: W.loc[d, "N500"] = 1.0
    elif kind == "ew":
        for d in me:
            a = sig.columns[P.loc[d].notna()] ; W.loc[d, a] = 1 / len(a)
    return W.dropna()
def simulate(px, bench, cash, W, cost=0.0025, lag=1, start=None, end=None):
    """Daily returns of a strategy that trades to W `lag` trading days after each signal date. Returns (daily returns, one-way turnover per rebalance)."""
    idx = px.index; R = px.pct_change().fillna(0.0); R["N500"] = bench["Nifty 500"].pct_change().fillna(0); R["CASH"] = cash
    R = R[W.columns].values; pos = {min(idx.get_loc(d) + lag, len(idx) - 1): i for i, d in enumerate(W.index) if idx.get_loc(d) + lag < len(idx)}
    w = np.zeros(R.shape[1]); out = np.zeros(len(idx)); to = {}; Wv = W.values; first = None
    for t in range(len(idx)):
        g = w * (1 + R[t]); tot = g.sum() if first is not None else 1.0; r = tot - 1
        if first is not None: w = g / tot
        if t in pos:
            new = Wv[pos[t]]; trade = np.abs(new - w)[:-1].sum() if first is not None else 0.0   # cash leg is free
            r = (1 + r) * (1 - trade * cost) - 1; to[idx[t]] = trade / 2; w = new.copy(); first = t if first is None else first
        out[t] = r
    s = pd.Series(out, idx); s = s.iloc[first + 1:]; return s.loc[start:end], pd.Series(to).loc[start:end]
def monthly(s): return (1 + s).resample("ME").prod() - 1
def rules():
    L = []
    for J in (1, 3, 6, 9, 12, "12-1"):
        for N in (1, 2, 3, 4):
            for buf in (0, 2):
                for f in (0, 1): L.append(dict(kind="rank", J=J, N=N, buf=buf, filt=f))
    for J in (1, 3, 6, 9, 12):
        for X in (0, .05, .10, .15): L.append(dict(kind="trigger", J=J, X=X))
    return L
def name(r):
    return f"rank J={r['J']} N={r['N']} buffer={r['buf']} filter={r['filt']}" if r["kind"] == "rank" else f"trigger J={r['J']} X={r['X']:.2f}"
def perf(s, rf=None, to=None):
    n = len(s) / 247.5; v = (1 + s).cumprod(); dd = v / v.cummax() - 1; x = s - (rf.reindex(s.index) if rf is not None else 0)
    peak = v.cummax(); under = v < peak; grp = (~under).cumsum(); rec = under.groupby(grp).sum().max() / 247.5
    o = dict(CAGR=v.iloc[-1] ** (1 / n) - 1, vol=s.std() * 247.5 ** .5, sharpe=x.mean() / s.std() * 247.5 ** .5, maxDD=dd.min(), longest_underwater_y=rec)
    if to is not None: o["turnover_pa"] = to.iloc[1:].sum() / n
    return o
def boot(x, B=10000, block=6, seed=1):
    """Circular block bootstrap of the annualised mean of monthly differences x."""
    x = np.asarray(x); rng = np.random.default_rng(seed); n = len(x); k = int(np.ceil(n / block))
    st = rng.integers(0, n, (B, k)); ix = ((st[:, :, None] + np.arange(block)) % n).reshape(B, -1)[:, :n]
    m = x[ix].mean(1) * 12; return x.mean() * 12, *np.percentile(m, [2.5, 97.5]), (m <= 0).mean()
