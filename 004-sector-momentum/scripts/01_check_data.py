"""Cross-check the copied index history against two other copies: study 001 TRI files and NSE daily index files."""
import sys, os, glob, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from common import *
S1, DAY = sys.argv[1:3]
rows = []
for a, b in (("nifty_50","n50"),("nifty_100","n100"),("nifty_midcap_150","mid150"),("nifty_smallcap_250","small250")):
    x = rd(a); y = pd.read_csv(f"{S1}/{b}_tri.csv", parse_dates=["date"]).drop_duplicates("date").set_index("date")["totalreturnsindex"]
    j = pd.concat([x, y], axis=1, join="inner"); d = (j.iloc[:, 0] / j.iloc[:, 1] - 1).abs(); rows.append((a, "study 001 TRI", len(j), j.index[0].date(), j.index[-1].date(), d.max(), (d > 1e-3).sum()))
def one(f):
    try:
        d = pd.read_csv(f, usecols=[0, 1, 5], header=0, names=["n", "d", "c"], dtype=str); d["n"] = d.n.str.strip().str.lower(); return d
    except Exception: return None
with ThreadPoolExecutor(4) as ex: D = pd.concat([x for x in ex.map(one, sorted(glob.glob(DAY + "/*.csv"))) if x is not None])
D["d"] = pd.to_datetime(D.d, format="mixed", dayfirst=True, errors="coerce"); D["c"] = pd.to_numeric(D.c, errors="coerce")
D = D.dropna().drop_duplicates(["n", "d"]).set_index(["d", "n"]).c.unstack(); D.to_pickle(os.environ["WORK"] + "/day.pkl")
alias = {"nifty_private_bank": ["nifty private bank", "nifty pvt bank"], "nifty_healthcare": ["nifty healthcare index", "nifty healthcare"], "nifty_infrastructure": ["nifty infrastructure", "cnx infrastructure"]}
for k, slug in {**SECT, **EXTRA, "N500": "nifty_500"}.items():
    base = slug.replace("nifty_", "").replace("_", " "); c = [x for x in D if x in alias.get(slug, []) or x in ("nifty " + base, "cnx " + base, "nifty " + base.replace("oil gas", "oil & gas"), "nifty " + base + " index","cnx finance" if "financial" in base else "")]
    if not c: rows.append((slug, "NSE daily files", 0)); continue
    y = D[c].bfill(axis=1).iloc[:, 0].dropna(); x = rd(slug, "pri"); j = pd.concat([x, y], axis=1, join="inner"); d = (j.iloc[:, 0] / j.iloc[:, 1] - 1).abs()
    rows.append((slug, "NSE daily files", len(j), j.index[0].date(), j.index[-1].date(), d.max(), (d > 1e-3).sum()))
o = pd.DataFrame(rows, columns=["index", "against", "days", "from", "to", "max_diff", "days_off_by_0.1%"]); o.to_csv(RES + "/data_check.csv", index=False); print(o.to_string())
t, p = rd("nifty_auto"), rd("nifty_auto", "pri"); print([c for c in D if any(k in c for k in ("media", "pharma", "durable"))])
g = []
for k, slug in {**SECT, **EXTRA, **BENCH}.items():
    r = rd(slug) / rd(slug, "pri"); d = r.pct_change().dropna(); g.append((k, r.index[0].date(), (r.iloc[-1] / r.iloc[0]) ** (365.25 / (r.index[-1] - r.index[0]).days) - 1, d.min(), d.max()))
g = pd.DataFrame(g, columns=["index", "from", "implied_dividend_yield", "min_daily_gap", "max_daily_gap"]); g.to_csv(RES + "/dividend_check.csv", index=False); print(g.to_string())
