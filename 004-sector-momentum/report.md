# Study 004: does sector momentum work in India, and is there a rule for it?

27 December 2026. Data: April 2005 to 18 December 2026, dividends included.

## A. Conclusion

**Not supported as a tradable rule.** Sector momentum showed up from 2006 to 2016 and has been close to zero since. The best rule on the first ten years returned 12.5% a year from January 2017 to December 2026, against 14.5% for the Nifty 500. No setting stood out from what luck would produce across 116 tries, so there is no reliable sweet spot.

Part of the belief holds: leadership does rotate. A sector in the top 3 of 10 on 6-month return is still there three months later 53% of the time, but only 32% after six months, about what chance gives (30%). The rotation is real, but its timing was not predictable enough to trade.

## B. What was tested

Ten NSE sector indices: Auto, Private Bank, PSU Bank, FMCG, IT, Metal, Realty, Energy, Healthcare, Infrastructure.

- **Rules:** 116 in all. 96 hold the top 1 to 4 sectors ranked on 1 to 12 month returns, with different exits and a 200-day average filter. 20 buy any sector once it leads the Nifty 500 by 0, 5, 10 or 15 points.
- **Choosing:** settings were picked on 2006 to 2016 only, by a method fixed in advance that favours settings whose neighbours also work. The years 2017 to 2026 were held out.
- **Trading:** signal at month end, trade at the next day's close, 0.25% cost on every buy and sell.

**The rule it picked:** buy a sector when its 9-month return leads the Nifty 500 by more than 5 points, sell when the lead is gone, hold all such sectors equally, and hold the Nifty 500 if there are none. Full detail: [methodology.md](methodology.md).

## C. Results

| | 2006-2016 return a year | 2017-2026 return a year | 2017-2026 worst fall | 2017-2026 Sharpe |
|---|---|---|---|---|
| **Tested rule** | **14.6%** | **12.5%** | **-50%** | **0.45** |
| Equal weight in all 10 sectors | 10.0% | 16.1% | -41% | 0.66 |
| Nifty 500 | 9.6% | 14.5% | -38% | 0.60 |
| Nifty 200 Momentum 30 | 14.5% | 17.1% | -34% | 0.65 |

![Growth of 1 rupee in both periods](results/chart1_growth.png)

**Is there momentum at all?** The link between a sector's past return and its next one (rank correlation, 0 is none):

| Past return over | Next | 2006-2016 | 2017-2026 |
|---|---|---|---|
| 3 months | 1 month | 0.09 (t 2.3) | 0.02 (t 0.7) |
| 3 months | 6 months | 0.11 (t 2.6) | 0.07 (t 1.6) |
| 6 months | 3 months | 0.10 (t 2.0) | 0.01 (t 0.3) |
| 9 months | 3 months | 0.12 (t 2.2) | 0.00 (t 0.0) |
| 12 months | 1 month | 0.09 (t 1.9) | 0.01 (t 0.5) |

**What about cycles?** In the later period, sectors that led over 12 months tended to lag over the following 12 (correlation -0.09, t -1.5). That hints at reversal but is not firm.

## D. Robustness

- **The rule failed the main variations.** From 2017 it trailed equal-weight sectors at every cost level, even zero, with a one-week delay, with 13 sectors, and with any one sector removed.
- **Settings did not carry over.** The correlation between a rule's score before and after 2017 is -0.01. Only 9% of the 116 rules beat equal-weight sectors after 2017.

![Each rule before and after 2017](results/chart2_settings.png)

- **The best results look like luck.** When sector returns are shuffled so no momentum can exist, the best of 116 rules scores as well as the real best 55% of the time before 2017 and 59% after.
- **Re-tuning each year did worse:** 7.5% a year from 2011, against 11.6% for the Nifty 500.
- **The nearest thing to a sweet spot:** hold the top 4 sectors on 9-month return and sell one when it drops out of the top 6. It beat both benchmarks in both periods, by 1.4 points a year over equal weight and 3.1 over the Nifty 500 after 2017. It is one of four rules that did, found with hindsight, and shuffled data yields about as many. Over the full period its lead over the Nifty 500 is 2.9 points a year, with a 95% range of -1.0 to +6.8.
- **Tax:** at today's rates (20% under a year, 12.5% over), 2017 to 2026 returns become 10.6% for the tested rule and 13.3% for the Nifty 500 held throughout. The hindsight rule gives 15.0%.
- **United States:** across 49 industries, buying the top 30% on 12-month return beat the average by 3.3% a year from 1927 to 1999. From 2000 to 2016 it was 0.4%, and from 2017 1.7%, neither distinguishable from zero.

## E. Limitations

- **Ten years is short.** The 95% range for the rule's yearly gap to equal-weight sectors after 2017 is -7.2 to +2.6 points. A small real edge can't be ruled out, only not shown.
- **The equal-weight result is flattered.** Nifty Media, down about 5% a year since 2017, was missing from the dividend data. With it added, equal weight returns 14.4%, slightly below the Nifty 500's 14.7% to August 2026. The tested rule still trails both.
- **Some history was calculated afterwards.** For example, Private Bank has history from 2005 but appears in NSE's daily files only from January 2016. Backfill matters most for the first period, where the rule looked good.
- **Not all sectors were easy to buy.** The test assumes a fund for each index throughout, with 0.25% covering costs and tracking.
- **Data is a second-hand copy.** Index values come from a public GitHub repository. Prices matched NSE's daily files on every shared date from 2013 to August 2026, and four broad total return series matched study 001 exactly. Sector dividend series were only checked for plausible yields.
- Cash before 2011 is assumed at 6% a year. It affects only rules with the safety filter.

## F. What it means for investing

- **As a standalone strategy:** no. You would have traded more, paid more tax, fallen further and earned less than an index fund.
- **If you want momentum:** stock-level momentum is the better place to look. The Nifty 200 Momentum 30 beat the Nifty 500 by 2.6 points a year from 2017, but the 95% range includes zero (-3.3 to +8.3), and since its August 2020 launch the lead is only 0.7.
- **Tracker:** useful for seeing which sectors lead now. Its readings have not predicted what leads next.
- **What would raise confidence:** following the top-4 hindsight rule on paper from here, with no changes. At this level of noise it would take many years to prove.

## G. Verdict

I would not put money behind a sector momentum rule on this evidence. The pattern was there, it was modest, and it stopped working in the decade that was not used to find it.

## Sources

- Sector and benchmark total return history: [nevervans/Indices-Tracker](https://github.com/nevervans/Indices-Tracker), commit `0379da1`, a public copy of NSE Indices data
- Price cross-check and Nifty Media: [NSE daily index files, public copy](https://github.com/olo-founder/olo-ai-training-data-nse-day-index-candle), commit `d0db8b7`
- US industries: Ken French data library, September 2026 edition, from a [public copy](https://github.com/Racuden28/30-quant-research-projects)
- Tax rates: [ETF taxation, tax year 2026-27](https://calcguru.in/etf-taxation-india/)
- Momentum 30 launch: [NSE Indices press release, 25 August 2020](https://niftyindices.com/Press_Release/ind_prs25082020.pdf)
- Earlier research: [Moskowitz and Grinblatt, 1999](https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html), who found strong industry momentum in US data
