# Which brokerages get their stock calls right?

Calls from January 2020 to December 2025, prices to 23 December 2026. Study 002.

## Verdict

**Partially supported.** Houses do differ, but the differences are small, and a high strike rate mostly reflects easy targets and a rising market.

- **Targets get hit 64% of the time. Similar stocks made the same move 64% of the time too**, over the same dates, with no analyst involved. Direction was right 65% of the time, against 64% for similar stocks.
- **LKP Securities has the best record:** 75% of targets hit against 65% expected. That rests on 167 calls, so treat it as promising, not proven.
- **ICICI Direct has the best record among houses with a large sample:** 74% hit against 71% expected on 815 calls. Its lead is small and does not survive correction for testing 18 houses.
- **Following the house with the best past strike rate did not help.** The top third by past hit rate went on to do slightly worse than similar stocks.

## What was tested

- **Calls:** 15,741 distinct buy or sell calls on 887 stocks, read from dated news headlines, mainly Economic Times and Moneycontrol. A typical one is "Buy ITC, target price Rs 470: Prabhudas Lilladher".
- **Main sample:** 12,276 calls whose target was at least 10% away, or that gave no target. The rest are mostly short-term trading calls.
- **Horizon:** 12 months from the first close after the headline. Headlines rarely give a date, so this is an assumption.
- **Fair comparison:** each call is set against stocks with similar trading value and volatility on the same date.

## Results by house

![Target hit rate against similar stocks](results/chart1_target_hit.png)

| House | Calls | Direction right | Target hit | Expected hit | Beat Nifty 50 | Average return above similar stocks |
|---|---|---|---|---|---|---|
| LKP Securities | 168 | 78% | 75% | 65% | 65% | +6.8% |
| Centrum | 213 | 72% | 55% | 47% | 59% | +6.5% |
| ICICI Direct | 816 | 73% | 74% | 71% | 56% | +4.3% |
| Yes Securities | 186 | 69% | 75% | 73% | 48% | -12.8% |
| HDFC Securities | 918 | 65% | 61% | 59% | 54% | +3.4% |
| Emkay | 976 | 65% | 57% | 55% | 52% | -1.5% |
| ICICI Securities | 1,765 | 65% | 60% | 58% | 55% | +1.5% |
| Anand Rathi | 515 | 61% | 61% | 60% | 51% | -0.1% |
| Prabhudas Lilladher | 837 | 65% | 67% | 66% | 53% | -1.7% |
| JM Financial | 560 | 72% | 64% | 63% | 55% | -2.8% |
| Nuvama / Edelweiss | 176 | 65% | 71% | 72% | 54% | +8.9% |
| Sharekhan | 827 | 70% | 71% | 73% | 53% | -2.5% |
| Motilal Oswal | 1,872 | 62% | 63% | 65% | 47% | -3.2% |
| Geojit | 273 | 57% | 70% | 73% | 46% | -4.8% |
| Axis Securities | 483 | 65% | 64% | 67% | 49% | -2.5% |
| KRChoksey | 174 | 61% | 62% | 69% | 43% | -7.5% |

Sorted by target hit minus expected hit. Returns exclude dividends and costs. After correcting for the number of houses, only LKP's hit rate is statistically significant (q = 0.047), and no house's return is.

**Foreign houses:** headlines often give their rating but not the target, so target results are too few to rank.

| House | Calls | Direction right | Similar stocks, same direction | Beat Nifty 50 | Targets hit |
|---|---|---|---|---|---|
| Jefferies | 166 | 64% | 64% | 54% | 32 of 51 |
| CLSA | 175 | 65% | 63% | 50% | 31 of 39 |
| Morgan Stanley | 97 | 61% | 59% | 51% | 7 of 11 |
| Nomura | 74 | 57% | 61% | 39% | 15 of 26 |
| UBS | 65 | 55% | 50% | 52% | 10 of 17 |
| Citi | 62 | 58% | 53% | 53% | 10 of 15 |

## Why the raw strike rate misleads

**Closer targets get hit more.** The hit rate falls steadily with distance, and similar stocks show the same pattern.

| Buy target above price | Calls | Hit | Similar stocks |
|---|---|---|---|
| 0 to 5% | 1,007 | 95% | 95% |
| 5 to 10% | 1,736 | 87% | 87% |
| 10 to 15% | 2,306 | 77% | 79% |
| 15 to 20% | 2,681 | 73% | 71% |
| 20 to 30% | 3,275 | 63% | 63% |
| 30 to 50% | 1,905 | 49% | 50% |

Over all calls, Kotak Securities has the top rate at 94%, but its typical target was only 4% away.

**The market does most of the work.** Hit rates ran from 85% for 2020 calls to 49% for 2025 calls.

**Touched is not the same as held.** 64% of targets were touched at some point, but only 41% of calls stood at or beyond target after 12 months.

**Sell calls are weak on direction.** 67% of buy calls made money, but only 38% of sell calls saw the price fall. Sell calls did beat similar stocks slightly (53%).

## Does a good record last?

![Share of calls beating similar stocks](results/chart2_beat_similar.png)

- **The differences are not pure noise.** Shuffling house names within each quarter gives spreads this wide less than 1% of the time.
- **Relative rankings partly persist.** The gap over expected hits in 2020 to 2022 has a rank correlation of 0.68 with the gap in 2023 to 2025, across 15 houses. For direction alone it is about zero (-0.13).
- **But the edge was too small to use.** Ranking houses each quarter only on finished calls:

| Next quarter's calls from | Target hit | Expected |
|---|---|---|
| Top third by past strike rate | 60.3% | 61.8% |
| Bottom third by past strike rate | 59.5% | 58.5% |
| Top third by past gap over expected | 59.3% | 57.8% |
| Bottom third by past gap over expected | 62.3% | 62.2% |

Picking on past return above similar stocks did a little better: the top third then beat similar stocks by 2.5% over 12 months, the bottom third by 0.2%. The difference is within the margin of error, and is before costs.

## Robustness

- **LKP's lead over expected hits is positive in every check:** both halves of the period, one call per stock per year, without 2020, and a 6-month horizon (7 points).
- **ICICI Direct is also positive in every check**, but its return edge comes from less traded stocks. In the more traded half it trailed similar stocks by 1.0%.
- **Motilal Oswal trails slightly in every check**, by about 2 points on hits.
- **Outside check:** [StockTipsArena](https://github.com/StockTipsArena/india-analyst-accuracy-benchmark) reports 53.8% of long-term buy targets hit for 4,907 calls from 24 firms, issued January 2024 to November 2025 (extracted automatically, not hand-verified). This study finds 57% for 2024 and 49% for 2025, buys and sells together. An [academic study of Indian targets](https://ideas.repec.org/a/taf/oaefxx/v12y2024i1p2423261.html) found 63% achieved over 12 months.

## Limitations

- **This is a sample of calls covered in the news, not a complete record.** Coverage favours houses that send reports to the press, so the ranking covers published calls, not all research.
- **Target changes are ignored.** Each call runs its full 12 months, even if the house changed its mind.
- **The 10% cut-off was added after the first look at results.** It removes trading calls that a 12-month window flatters. Results for all calls are saved alongside.
- **Some small bonus issues may be missed in the price data**, which would count a few calls as wrong.
- **LKP and ICICI Direct were picked out after the fact** from 18 houses, so expect their future results to be closer to average.

## What it means for investing

- **No house is worth following on its strike rate alone.** Compare a target with how far away it is before being impressed.
- **A broker call is a source of ideas, not an edge.** On average, calls did 0.6% worse than similar stocks. The 9.7% average lead over the Nifty 50 reflects smaller stocks doing well in this period, and the typical call led by only 1.6%.
- **Worth testing next:** upgrades and downgrades on their own, and stocks where several houses agree. Both could carry more information than a repeated "buy".

## Where to find calls

| Source | What it has | Catch |
|---|---|---|
| [Trendlyne research reports](https://trendlyne.com/research-reports/all/) | The most systematic: date, house, target and price at the time of the call | Terms bar building a database from it without written permission, so it was not used here |
| [GDELT Article List](https://blog.gdeltproject.org/announcing-the-gdelt-article-list-rss-feed/) | Dated headlines from Indian news sites since 2020, free to use | Headlines only. Used in this study |
| [StockTipsArena](https://stocktipsarena.com/) | A leaderboard of analysts and houses | Public data is totals only. An earlier version was withdrawn for errors |
| [BrokerageCalls](https://brokeragecalls.com/calls) | Says it ranks houses by hit rate | Its figures did not load, so they are unchecked |

Data: [GDELT Project](https://www.gdeltproject.org/) headlines and a [public copy of NSE daily price files](https://github.com/olo-founder/olo-ai-training-data-nse-day-delivery-candle). Method: [methodology.md](methodology.md). Research only, not investment advice.
