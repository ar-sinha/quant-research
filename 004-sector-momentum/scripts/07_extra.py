"""Follow-ups: how often luck gives four 'consistent' rules, yearly re-tuning, the hindsight candidate, Media added, live readings for the tracker."""
import importlib, json; from common import *; from concurrent.futures import ProcessPoolExecutor
H = importlib.import_module("04_holdout"); R5 = importlib.import_module("05_robustness"); H0, END = H.H0, H.END
CAND = dict(kind="rank", J=9, N=4, buf=2, filt=0)
def mret(r): return monthly(H.run(r)[0])
def consistent(B=1000, seed=11):
    W, F, n, c = R5.tensors(); ok = ~np.isnan(F).all(1) & ~np.isnan(W).any((0, 2)); W, F, n, c = W[:, ok], F[ok], n[ok], c[ok]; d = H.ME[ok]; S = F.shape[1]; live = ~np.isnan(F); F0 = np.where(live, F, 0)
    ew = np.nanmean(F, 1); fx = W[:, :, S] * n + W[:, :, S + 1] * c - np.abs(np.diff(W, axis=1, prepend=W[:, :1])).sum(2) * .0025; ms = [d <= SPLIT, d > SPLIT]
    def cnt(Fx):
        x = np.einsum("rms,ms->rm", W[:, :, :S], Fx) + fx; return np.all([(x[:, m] - q[m]).mean(1) > 0 for m in ms for q in (ew, n)], 0).sum()
    a = cnt(F0); rng = np.random.default_rng(seed); o = []
    for _ in range(B):
        ix = np.argsort(np.where(live, rng.random(F.shape), 2.0), 1); Fx = np.zeros_like(F0)
        for m in range(len(F)): L = np.flatnonzero(live[m]); Fx[m, L] = F0[m, ix[m, :len(L)]]
        o.append(cnt(Fx))
    o = np.array(o); return dict(actual=int(a), luck_mean=o.mean(), luck_median=float(np.median(o)), p_at_least_actual=(o >= a).mean())
if __name__ == "__main__":
    with ProcessPoolExecutor() as ex: f = ex.submit(consistent); M = pd.concat(dict(zip([name(r) for r in rules()], ex.map(mret, rules(), chunksize=8))), axis=1); C = f.result()
    print("consistent rules", C); out = {"consistent": C}
    ew, n5 = monthly(H.G_EW), monthly(H.n5); X = M.sub(ew, axis=0); w = []
    for y in range(2011, 2027):
        t = X[X.index < f"{y}-01-01"]; k = (t.mean() / t.std()).idxmax(); w.append(M.loc[str(y), k]); print(y, k) if y > 2020 else None
    w = pd.concat(w); print("re-tuned yearly 2011 on vs EW", boot(w - ew.reindex(w.index)), "vs N500", boot(w - n5.reindex(w.index))); print(" CAGR", [(1 + q.reindex(w.index)).prod() ** (12 / len(w)) - 1 for q in (w, ew, n5)])
    out["retuned"] = {"vs_ew": boot(w - ew.reindex(w.index)), "vs_n500": boot(w - n5.reindex(w.index))}
    s, to = H.run(CAND)
    for a, z, nme in ((START, SPLIT, "design"), (H0, END, "held-out"), (START, END, "full")): print("candidate", nme, {k: round(float(v), 3) for k, v in perf(s.loc[a:z], H.cash, to.loc[a:z]).items()}, "EW", [round(float(v), 3) for v in boot((monthly(s) - ew).loc[a:z])], "N500", [round(float(v), 3) for v in boot((monthly(s) - n5).loc[a:z])])
    D = pd.read_pickle(os.environ["WORK"] + "/day.pkl"); med = D["cnx media"].combine_first(D["nifty media"]).reindex(H.px.index).ffill(limit=6); p2 = H.px.assign(Media=med); print("Media missing", med.loc["2013":"2026-08-17"].isna().sum())
    cut = slice("2017-01-01", "2026-08-17")
    for r in (H.RULE, CAND, dict(kind="rank", J=3, N=3, buf=0, filt=0)):
        q = monthly(H.run(r, px=p2)[0].loc[cut]); e = monthly(H.run(H.EWR, px=p2)[0].loc[cut]); n = monthly(H.n5.loc[cut]); print("with Media", name(r), "vs EW", round((q - e).mean() * 12, 4), "vs N500", round((q - n).mean() * 12, 4))
    json.dump(out, open(RES + "/extra.json", "w"), default=float, indent=1)
    # tracker readings
    P = H.px; last = P.index[-1]; d = lambda m: P.index[P.index <= last - pd.DateOffset(months=m)][-1]; T = pd.DataFrame(index=P.columns); N = H.b["Nifty 500"]
    for m in (1, 3, 6, 9, 12): T[f"r{m}"] = P.loc[last] / P.loc[d(m)] - 1; T[f"x{m}"] = T[f"r{m}"] - (N[last] / N[d(m)] - 1)
    T["rank9"] = T.r9.rank(ascending=False).astype(int); T["rank3"] = T.r3.rank(ascending=False).astype(int); T["vs200"] = P.loc[last] / P.rolling(200).mean().loc[last] - 1; T["from_high"] = P.loc[last] / P.iloc[-248:].max() - 1
    ws, wc = targets(P, H.b, H.RULE), targets(P, H.b, CAND); print("last signal", ws.index[-1]); T["trigger_on"] = ws.iloc[-1][P.columns] > 0; T["cand_held"] = wc.iloc[-1][P.columns] > 0
    on = ws[P.columns] > 0; T["on_since"] = [str((on[c][::-1].cumprod()[::-1].astype(bool)).pipe(lambda z: z[z].index[0]).date()) if on[c].iloc[-1] else "" for c in P]
    T = T.sort_values("rank9"); T.to_csv(RES + "/tracker.csv"); print(T.round(3).to_string()); print("N500", {m: round(float(N[last] / N[d(m)] - 1), 3) for m in (1, 3, 6, 9, 12)})
    rk = past(P.loc[month_ends(P.index)], 9).rank(axis=1, ascending=False); rk.to_csv(RES + "/rank_history.csv")
