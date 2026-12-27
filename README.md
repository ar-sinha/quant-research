# Quant research

Tests of investment ideas on historical Indian market data. Each study takes one question, says exactly how it was tested, and publishes the code, the result tables and a verdict. Ideas that fail are kept too.

## Studies

| # | Question | Verdict | What the data says |
|---|---|---|---|
| [001](001-nifty-index-returns-pe/report.md) | Which Nifty index has the best long-run returns, and does a very cheap PE come before a jump? | **PE timing: partially supported**, Nifty 50 only and mostly before 2010 | Microcap 250 returned 17.1% a year since April 2005, Midcap 150 16.7% with less risk, Nifty 50 13.6%. A cheap PE has been a slow signal, not a one-month trigger |
| [002](002-brokerage-call-accuracy/report.md) | Which brokerages get their stock calls right? | **Partially supported** | Across 12,276 calls, 64% of targets were hit. Similar stocks made the same move 64% of the time. Following the best past strike rate did not help |
| [003](003-fno-call-accuracy/report.md) | Which sources get their futures and options calls right? | **Not supported** | Across 664 calls, direction was right 49% of the time against 49% expected. The typical trade lost a little after costs |
| [004](004-sector-momentum/report.md) | Do Indian sectors show momentum, and is there a rule to trade it? | **Not supported** as a tradable rule | The best of 116 rules on 2006 to 2016 returned 12.5% a year from 2017, against 14.5% for the Nifty 500. Good settings did not stay good |

[INDEX.md](INDEX.md) has the dates and key numbers.

![Target hit rate by brokerage against similar stocks](002-brokerage-call-accuracy/results/chart1_target_hit.png)

*From study 002: how often each brokerage's targets were hit, against the rate for similar stocks on the same dates.*

## What is in each study

```
NNN-short-name/
├── report.md         verdict, results, robustness checks, limitations
├── methodology.md    data, rules, statistics, and what changed along the way
├── run.sh            runs every step in order
├── scripts/          the analysis code, numbered in the order it runs
├── data/README.md    which data you need and where to get it
├── results/          summary tables (CSV) and charts (PNG)
└── requirements.txt
```

Start with `report.md`. Read `methodology.md` before relying on a number.

## Reproduce the results

You need Python 3.13, git and a bash shell (on Windows, WSL or Git Bash).

```bash
git clone https://github.com/ar-sinha/quant-research
cd quant-research/002-brokerage-call-accuracy
python -m venv .venv && source .venv/bin/activate    # Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
```

Then get the inputs listed in the study's `data/README.md` and run its `run.sh`.

| Study | Data you fetch yourself | Then run |
|---|---|---|
| 001 | Index history exported from the NSE Indices website | `./run.sh` |
| 002 | A public price repository, three small NSE files and Nifty 50 closes. Headlines download automatically | `./run.sh PRICE_REPO REF_DIR NIFTY_CSV WORK_DIR` |
| 003 | A public F&O price repository. Headlines download automatically | `./run.sh PRICE_REPO WORK_DIR` |
| 004 | A public copy of sector index history, NSE daily index files, study 001's inputs and US industry returns | `./run.sh HIST S001 DAILY US49` |

**What was checked before publishing (25 December 2026):**

- **001:** rerun in full from the same input files. All 11 result tables came out byte for byte identical.
- **002:** headlines for April and May 2024 downloaded afresh and scored from the raw price files. 701 of 705 calls matched the original run on date, return and target result. The analysis and chart steps were not rerun, because they need the full period.
- **003:** the same two months run from download to scoring, with 54 of the 55 calls the study dated to those months found again. The hand review works only on the full period, so the final tables were not rebuilt in this check.
- **004** (27 December 2026): run from start to finish with `run.sh` from the same input files.

## Why the raw data is not here

NSE and NSE Indices own the price and index data, and [NSE Indices' terms](https://www.niftyindices.com/terms-of-use) do not allow republishing it or collecting it automatically without written consent. So study 001's download script is left out as well, and its data has to be exported by hand. Call-level files for 002 and 003 are left out because they contain news headlines and NSE price data.

## How the studies are done

- In studies 002 and 003, scoring rules were set before any broker or source was ranked. In 004, the plan and pass mark were written before any result, and the last ten years were held out. Anything changed afterwards is listed in `methodology.md`.
- Every strategy is compared with a fair alternative, such as buy and hold or similar stocks on the same dates.
- Tests cover different periods, realistic costs and the chance of a lucky result from trying many things.
- Limitations are stated in the report, including where the data falls short.

The research and code were produced with Claude, an AI model by Anthropic, working from questions set by the repository owner. If you find an error, please open an issue.

## Disclaimer

This is research, not investment advice. Past performance does not guarantee future returns. The studies are independent and not endorsed by NSE, NSE Indices or any brokerage or publisher named in them.
