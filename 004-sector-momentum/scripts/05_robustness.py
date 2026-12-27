"""Luck test, costs, tax, delay, universe changes, alternative rules. Everything here is after the held-out result was seen."""
import importlib, sys; from common import *; from concurrent.futures import ProcessPoolExecutor
H = importlib.import_module("04_holdout"); H0, END = H.H0, H.END; per = {"design": (START, SPLIT), "held-out": (H0, END)}
CAND = [H.RULE, dict(kind="rank", J=3, N=3, buf=0, filt=0), dict(kind="rank", J=3, N=4, buf=0, filt=0), dict(kind="rank", J=9, N=4, buf=2, filt=0), dict(kind="rank", J=12, N=1, buf=0, filt=0), dict(kind="rank", J=6, N=3, buf=2, filt=0)]
def ex(s, e):
    return {f"{n}_vs_{k}": (monthly(s.loc[a:z]) - monthly(y.reindex(s.index).loc[a:z])).mean() * 12 for n, (a, z) in per.items() for k, y in (("EW", e), ("N500", H.n5))}
def variants(r):
    o = [];
    for t, k in (("base", {}), ("cost 0.10%", dict(cost=.001)), ("cost 0.50%", dict(cost=.005)), ("no cost", dict(cost=0)), ("one-week delay", dict(lag=5))):
        o.append((t, ex(H.run(r, **k)[0], H.run(H.EWR, **k)[0])))
    pw = load({**SECT, **EXTRA})[0]; o.append(("13 sectors", ex(H.run(r, px=pw)[0], H.run(H.EWR, px=pw)[0])))
    for c in H.px:
        q = H.px.drop(columns=c); o.append((f"without {c}", ex(H.run(r, px=q)[0], H.run(H.EWR, px=q)[0])))
    return [{"rule": name(r), "variant": a, **b} for a, b in o]
def tensors():
    P = H.px.loc[H.ME.union(month_ends(H.px.index))]; F = P.shift(-1) / P - 1; X = {}
    n = (H.b["Nifty 500"].loc[P.index].shift(-1) / H.b["Nifty 500"].loc[P.index] - 1); c = (1 + H.cash).cumprod().loc[P.index]; c = c.shift(-1) / c - 1
    W = [targets(H.px, H.b, r).reindex(H.ME) for r in rules()]; return np.stack([w.values for w in W]), F.reindex(H.ME).values, n.reindex(H.ME).values, c.reindex(H.ME).values
def luck(B=2000, seed=7):
    """Shuffle next-month sector returns across sectors, same shuffle for every rule, and see how good the best of 116 looks by chance."""
    W, F, n, c = tensors(); ok = ~np.isnan(F).all(1) & ~np.isnan(W).any((0, 2)); W, F, n, c = W[:, ok], F[ok], n[ok], c[ok]; d = H.ME[ok]; S = F.shape[1]
    live = ~np.isnan(F); ew = np.nanmean(F, 1); to = np.abs(np.diff(W, axis=1, prepend=W[:, :1])).sum(2) * .0025; F0 = np.where(live, F, 0); fix = W[:, :, S] * n + W[:, :, S + 1] * c - to
    def ir(Fx, m): x = np.einsum("rms,ms->rm", W[:, m, :S], Fx[m]) + fix[:, m] - ew[m]; return x.mean(1) / x.std(1) * 12 ** .5
    rng = np.random.default_rng(seed); masks = {"design": d <= SPLIT, "held-out": d > SPLIT, "full": d > pd.Timestamp("1900-01-01")}; act = {k: ir(F0, np.flatnonzero(m)) for k, m in masks.items()}; sim = {k: [] for k in masks}
    for _ in range(B):
        key = np.where(live, rng.random(F.shape), 2.0); o = np.argsort(key, 1); Fx = np.zeros_like(F0)
        for m in range(len(F)): L = np.flatnonzero(live[m]); Fx[m, L] = F0[m, o[m, :len(L)]]
        for k, m in masks.items(): z = ir(Fx, np.flatnonzero(m)); sim[k].append((z.max(), np.mean(z), z))
    R = []; i0 = [name(r) for r in rules()].index(name(H.RULE))
    for k in masks:
        mx = np.array([s[0] for s in sim[k]]); mu = np.array([s[1] for s in sim[k]]); ch = np.array([s[2][i0] for s in sim[k]])
        R.append(dict(period=k, best_actual_IR=act[k].max(), best_rule=name(rules()[act[k].argmax()]), best_by_luck_median=np.median(mx), p_best=(mx >= act[k].max()).mean(), average_rule_IR=act[k].mean(), p_average=(mu >= act[k].mean()).mean(), chosen_IR=act[k][i0], p_chosen=(ch >= act[k][i0]).mean()))
    return pd.DataFrame(R)
def aftertax(r, st=.20, lt=.125, cost=.0025, start=H0):
    """FIFO lots, held-out period, today's rates on every year's net realised gain, everything sold at the end. No exemption, losses carried forward."""
    px, b = H.px, H.b; Q = px.copy(); Q["N500"] = b["Nifty 500"]; Q["CASH"] = (1 + H.cash).cumprod(); idx = px.index
    if r == "N500": W = pd.DataFrame(0.0, index=[H.ME[H.ME < start][-1]], columns=Q.columns); W["N500"] = 1.0
    else: W = targets(px, b, r); W = W[W.index >= H.ME[H.ME < start][-1]]
    lots = {k: [] for k in Q}; cashv = 1.0; g = [0.0, 0.0]; cf = 0.0; fy = None
    def sell(k, units, d, p):
        nonlocal cashv
        while units > 1e-12 and lots[k]:
            u, bp, bd = lots[k][0]; q = min(u, units); g[0 if (d - bd).days <= 365 else 1] += q * (p * (1 - cost * (k != "CASH")) - bp); cashv += q * p * (1 - cost * (k != "CASH")); units -= q
            if q >= u - 1e-15: lots[k].pop(0)
            else: lots[k][0] = (u - q, bp, bd)
    def tax():
        nonlocal cashv, cf, g
        s, l = g; s, l = (s + min(l, 0), max(l, 0)) if s > 0 else (s, l)
        if s < 0: l += s; s = 0.0
        if l < 0: cf += -l; l = 0.0
        u = min(cf, s); s -= u; cf -= u; u = min(cf, l); l -= u; cf -= u; cashv -= s * st + l * lt; g = [0.0, 0.0]
    for d in W.index:
        i = idx.get_loc(d) + 1
        if i >= len(idx): break
        t = idx[i]; f = t.year - (t.month < 4)
        if fy is not None and f != fy: tax()
        fy = f; p = Q.iloc[i]; hv = {k: sum(x[0] for x in lots[k]) * p[k] for k in Q if lots[k]}; tot = cashv + sum(hv.values()); w = W.loc[d]
        for k in list(hv):
            if hv[k] > w[k] * tot: sell(k, (hv[k] - w[k] * tot) / p[k], t, p[k])
        buy = {k: w[k] * tot - hv.get(k, 0) for k in Q if w[k] * tot > hv.get(k, 0) + 1e-12}; sc = min(1, cashv / sum(buy.values())) if buy else 1
        for k, v in buy.items(): v *= sc; bp = p[k] * (1 + cost * (k != "CASH")); lots[k].append((v / bp, bp, t)); cashv -= v
    p = Q.iloc[-1]
    for k in Q: sell(k, 1e9, idx[-1], p[k])
    pre = cashv; tax(); n = (idx[-1] - start).days / 365.25; return cashv ** (1 / n) - 1
if __name__ == "__main__":
    with ProcessPoolExecutor() as exr:
        fl = exr.submit(luck); V = pd.DataFrame([x for v in exr.map(variants, CAND) for x in v]); L = fl.result()
    V.to_csv(RES + "/robustness.csv", index=False); print((V.set_index(["rule", "variant"]) * 100).round(1).to_string())
    L.to_csv(RES + "/luck_test.csv", index=False); print(L.round(3).to_string())
    T = pd.DataFrame([(n, aftertax(r), aftertax(r, 0, 0)) for n, r in [*((name(c), c) for c in CAND), ("Equal-weight sectors", H.EWR), ("Nifty 500 buy and hold", "N500")]], columns=["strategy", "heldout_CAGR_after_tax", "heldout_CAGR_before_tax"]); T.to_csv(RES + "/after_tax.csv", index=False); print(T.round(4).to_string())
    G = pd.read_csv(RES + "/grid_both_periods.csv"); w = G[(G.design_ex_ew > 0) & (G.heldout_ex_ew > 0) & (G.design_ex_n500 > 0) & (G.heldout_ex_n500 > 0)]; print("beat both in both periods", len(w)); print(w.iloc[:, [0, 2, 4, 7, 9]].round(3).to_string())
    m = H.b["Momentum 30"].pct_change()
    for t, a in (("Aug 2020 launch on", "2020-09-01"), ("2017 on", "2017-01-01")): print("Momentum 30 minus N500", t, boot(monthly(m.loc[a:]) - monthly(H.n5.loc[a:])))
