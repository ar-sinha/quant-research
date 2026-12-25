"""Follow-up checks. Usage: python 04_checks.py <study_dir>  (re-runs 03_pe.py quietly for its tables)"""
import sys, io, contextlib, os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "03_pe.py")).read())
print("## biggest next-month jumps: where was PE (hindsight percentile, 0=cheapest) at the start?")
out = []
for k in K:
    m = M[k]; pct = (-m.ey_adj.dropna()).rank(pct=True); f = m.f1.reindex(pct.index).dropna(); top = f.nlargest(max(10, len(f) // 10)); p = pct[top.index]
    big = f >= .08
    out.append(dict(index=k, months=len(f), top_decile_n=len(top), top_started_cheapest_fifth=(p <= .2).mean(), top_started_dearest_two_fifths=(p > .6).mean(),
        jumps_8pct=int(big.sum()), p_jump_if_cheap=big[pct[f.index] <= .2].mean(), p_jump_otherwise=big[pct[f.index] > .2].mean(),
        p_drop5_if_cheap=(f[pct[f.index] <= .2] <= -.05).mean(), p_drop5_otherwise=(f[pct[f.index] > .2] <= -.05).mean()))
    if k == "n50": print(pd.DataFrame({"next_month_ret": top.head(10), "pe_spliced": 1 / m.ey_adj[top.index[:10]], "pct": p.head(10)}).round(2))
o = pd.DataFrame(out); o.to_csv(f"{S}/results/jump_analysis.csv", index=False); print(o.round(2).to_string())
print("## cheapest-fifth episodes, Nifty 50 (hindsight)")
m = M["n50"]; pct = (-m.ey_adj.dropna()).rank(pct=True); c = pct <= .2; g = (c != c.shift()).cumsum()[c]
print([(str(x.index[0].date())[:7], str(x.index[-1].date())[:7], len(x)) for _, x in c[c].groupby(g)])
print("by calendar year:", c[c].groupby(c[c].index.year).size().to_dict())
for a, b in ((None, "2009-12-31"), ("2010-01-31", None)):
    z = m.loc[pct.index].loc[a:b]; pz = pct[z.index]
    for h in (1, 12): print(a, b, "h", h, "cheapest fifth", round(z.loc[pz <= .2, f"f{h}"].mean(), 3), int((pz <= .2).sum()), "rest", round(z.loc[pz > .2, f"f{h}"].mean(), 3))
print("## timing rules by sub-period (0.1% per switch) and after tax on gains at each exit (ASSUMED 20% under 12 months, 12.5% beyond)")
R = []
for k in ("n50", "n100"):
    m = M[k]; pc = rank_live(-m.ey_adj.dropna()); r = m.tri.pct_change(); cs = cash.reindex(m.index).fillna(1.06 ** (1 / 12) - 1); st = pc.dropna().index[0]
    for a, b in ((st, None), (st, "2009-12-31"), (pd.Timestamp("2009-12-31"), None)):
        if k == "n100" and (b or a is not st): continue
        for nm, w in (("Buy and hold", pc * 0 + 1), ("Exit only in dearest fifth", (pc <= .8) * 1.), ("Hold only in cheaper half", (pc <= .5) * 1.)):
            w = w[a:b].dropna(); wl = w.shift(1).dropna(); x = wl * r.reindex(wl.index) + (1 - wl) * cs.reindex(wl.index) - .001 * w.diff().abs().shift(1).reindex(wl.index).fillna(0)
            v, basis, t0 = 1., 1., 0; path = []
            for t in range(len(wl)):
                now, prev = wl.iloc[t], wl.iloc[t - 1] if t else 0
                if now > prev: basis, t0 = v, t
                if now < prev: v -= (.125 if t - t0 >= 12 else .2) * max(v - basis, 0)
                v *= 1 + x.iloc[t]; path.append(v)
            v -= .125 * max(v - basis, 0) if wl.iloc[-1] else 0
            y = len(x) / 12; q = (1 + x).cumprod(); R.append(dict(index=k, start=wl.index[0].date(), end=wl.index[-1].date(), rule=nm, equity=wl.mean(), cagr=q.iloc[-1] ** (1 / y) - 1, cagr_after_tax=v ** (1 / y) - 1, maxdd=(q / q.cummax() - 1).min()))
R = pd.DataFrame(R); R.to_csv(f"{S}/results/timing_rules_subperiods.csv", index=False); print(R.round(3).to_string())
