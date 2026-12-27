# Methodology: study 004, sector momentum

Sections 1 to 6 were written on 27 December 2026, before any return result was computed. Section 7 lists later changes.

## 1. Hypothesis
Sectors move in cycles, so a sector that has been leading keeps leading for a while, and a rule can catch it.
- Null: past sector returns say nothing about which sectors do better next.
- Alternative: sectors with higher past returns do better over the next 1 to 12 months.
- Cyclicality is a separate claim: leadership should fade or reverse later. Tested by following winners for up to 36 months.

## 2. Data
- Total return (dividends included) history of NSE sector indices, daily, to 18 December 2026.
- Main universe, 10 sectors: Auto, Private Bank, PSU Bank, FMCG, IT, Metal, Realty, Energy, Healthcare, Infrastructure. All start by April 2005 except Realty, which starts December 2006 and joins once it has enough history. Nifty Bank, Financial Services, Oil & Gas and Commodities are left out because they overlap with these; they are added back as a robustness check.
- Benchmarks: Nifty 500 TRI (what you would otherwise hold), equal weight in all sectors (isolates the skill of picking), and Nifty 200 Momentum 30 TRI (ready-made momentum).
- Cash: Nifty 1D Rate Index from January 2011, a flat 6% a year before that (assumption).
- Outside check: 49 US industries, monthly, 1926 to September 2026 (Ken French library).

## 3. Split
- Design period: signals from April 2006 to December 2016. All choices are made here.
- Held-out period: January 2017 to 18 December 2026. Looked at once, after the rule is fixed.

## 4. Does momentum exist?
- Each month, rank correlation across sectors between past J-month return (J = 1, 3, 6, 9, 12, 12 skipping the latest month, 24, 36) and next K-month return (K = 1, 3, 6, 12). Newey-West t-statistics with K lags or more.
- Top 3 minus bottom 3 sectors, month by month for 36 months after ranking.

## 5. Rules tested
Signal at the last close of the month, trade at the next day's close, equal weights reset at each rebalance.
- **Rank rules (96):** hold the top N sectors (N = 1, 2, 3, 4) on past J-month return (J = 1, 3, 6, 9, 12, 12 skipping 1). Sell when a sector leaves the top N, or only when it leaves the top N+2. With or without a safety filter: a chosen sector below its own 200-day average is held as cash.
- **Trigger rules (20):** a sector is "on" when its J-month return (J = 1, 3, 6, 9, 12) beats the Nifty 500 by more than X (0, 5, 10, 15 points) and turns "off" when it no longer beats the Nifty 500. Hold all "on" sectors equally, or the Nifty 500 if there are none.
- Costs: 0.25% of value on every buy and on every sell. Checked at 0.10% and 0.50%.
- **Picking the sweet spot:** the highest design-period information ratio against equal-weight sectors, averaged over the rule and its one-step neighbours, so an isolated lucky setting can't win.

## 6. What counts as a pass
In the held-out period, after costs, the chosen rule must beat both the Nifty 500 TRI and equal-weight sectors.
- **Supported:** it does, and the 95% block-bootstrap interval for the excess return over equal-weight sectors is above zero.
- **Partially supported:** it does, but the interval includes zero.
- **Not supported:** it beats neither.
Also reported: a luck test (the best of all 116 rules against the best of 116 rules on shuffled sector labels), parameter grid, sub-periods, costs, capital gains tax, a one-week delay, each sector left out in turn, wider universe, and the US check.

## 7. Changes after seeing results
The rule choice, split, costs and pass mark were not changed. Added after the held-out result was seen, so treat as exploratory:
- The four rules that beat both benchmarks in both periods, their variants and the count expected by luck. Section 6 planned variants for the chosen rule only.
- Yearly re-tuning from 2011: each January, use the rule with the best record so far.
- Nifty Media added from 2017 to August 2026, price only. It was missing from the total return source. The 10-sector average looks better without it.

The luck test and the count of consistent rules use a simplified monthly engine with no one-day trading delay, so its numbers differ slightly from the main back-test.
