"""Outside check: 49 US industries, value weighted, monthly. Usage: 06_us_check.py 49_Industry_Portfolios.csv"""
import sys; from common import *; import importlib; E = importlib.import_module("02_existence")
r = pd.read_csv(sys.argv[1], skiprows=1, dtype=str); r = r[r.iloc[:, 0].str.strip().str.fullmatch(r"\d{6}", na=False)]; d = pd.PeriodIndex(r.iloc[:, 0].str.strip(), freq="M").to_timestamp("M"); print("duplicate months", d.duplicated().sum(), len(d))
R = r.iloc[:, 1:].apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all").set_axis(d); R = R.where(R > -99) / 100; R = R[~R.index.duplicated()]
P = (1 + R.fillna(0)).cumprod().where(R.notna()); ew = R.mean(axis=1); out = []
per = {"1927-1999": ("1927-07-31", "1999-12-31"), "2000-2016": ("2000-01-01", "2016-12-31"), "2017-2026": ("2017-01-01", "2026-12-31")}; per = {k: tuple(map(pd.Timestamp, v)) for k, v in per.items()}
for J in (1, 3, 6, 9, 12, "12-1"):
    s = past(P, J).shift(1); q = s.rank(axis=1, pct=True, ascending=False); top = q <= .3
    w = top.div(top.sum(axis=1), axis=0); to = w.diff().abs().sum(axis=1); x = (w * R.fillna(0)).sum(axis=1) - to * .0025 - ew
    for n, (a, z) in per.items(): m, lo, hi, p = boot(x.loc[a:z].dropna()); out.append((J, n, m, lo, hi, p))
o = pd.DataFrame(out, columns=["J", "period", "excess_vs_equal_weight", "lo", "hi", "p"]); o.to_csv(RES + "/us_check.csv", index=False); print(o.pivot(index="J", columns="period", values=["excess_vs_equal_weight", "lo", "p"]).round(3).to_string())
