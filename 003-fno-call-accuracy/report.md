# Which sources get their futures and options calls right?

Calls from April 2020 to November 2026, prices to 3 December 2026. Study 003. It extends [study 002](../002-brokerage-call-accuracy/report.md), which covered share calls.

## Verdict

**Not supported.** No source that publishes futures and options (F&O) calls has shown a real edge. The ranking below is mostly noise.

- **Direction was right 49% of the time, and 49% was expected** from the same direction on other stocks and dates.
- **41% of trades made money after costs.** The typical (median) trade lost 0.32% of contract value, about Rs 3,200 on a Rs 10 lakh contract. The average was a loss of 0.06%, which is within the margin of error of zero.
- **Highest raw strike rate:** Moneycontrol's "Option Strategy of the Day", 60% right. The same direction was right 57% of the time anyway, so its lead is 3 points on 58 calls.
- **Largest gap over expected:** Economic Times' F&O Radar, 54% against 51%. That is also well within chance.
- **Weakest:** HDFC Securities, 40% against 47%. This is the only brokerage with a sample large enough to rank, and nearly all its calls here date from 2020 to mid-2023.

## What was tested

- **Hypothesis:** some houses' F&O calls are right more often than chance. The null is that they do no better than the same trade placed elsewhere.
- **Calls:** 664 multi-day calls read from dated news headlines, for example a "bull spread on Nifty" from a named house. Of these, 582 have a direction. The rest bet on a range or a big move.
- **Direction:** the futures price at expiry against the first tradable price after the headline.
- **Trade result:** the named option trade, held to expiry, after tax, brokerage and slippage.
- **Fair comparison:** the same direction and the same trade on every other F&O stock that day. For an index, the same index on other days within about six months.

**Strikes are mostly a stand-in.** Only 104 of the priced trades had strikes in the headline. The other trades use a standard version of the named structure. Direction results do not depend on this, but trade results do.

## Results by source

![Direction right against expected](results/chart1_direction.png)

| Source | Calls | Direction right | Expected | Trades that made money | Expected | Average result | Same trade elsewhere |
|---|---|---|---|---|---|---|---|
| ET F&O Radar (2024-26) | 151 | 54% | 51% | 48% | 47% | +0.06% | -0.02% |
| Moneycontrol Option Strategy (2024) | 59 | 60% | 57% | 46% | 44% | +0.36% | +0.22% |
| BusinessLine (2020-26) | 229 | 49% | 48% | 39% | 41% | +0.05% | -0.19% |
| HDFC Securities (mostly 2020-23) | 130 | 40% | 47% | 34% | 40% | -0.30% | -0.15% |

Results are a share of contract value. After correcting for testing four sources, no gap is statistically significant (smallest q = 0.27). The two column sources mix several analysts, so they are not one house's record.

**Too few calls to rank:**

| Source | Calls | Direction right |
|---|---|---|
| Quantsapp (Shubham Agarwal) | 22 | 8 of 20 |
| Axis Securities | 12 | 6 of 12 |
| LKP Securities | 9 | 2 of 8 |
| SBI Securities | 5 | 4 of 5 |
| ICICI Direct / Securities | 3 | 1 of 2 |
| Religare | 3 | 0 of 3 |

Another 41 calls sit in other mixed columns or come from sources with one or two calls. LKP led the share-call ranking in study 002. Eight directional F&O calls say nothing useful either way.

## Win rate is the wrong yardstick for options

![Win rate and average result by trade type](results/chart2_trade_type.png)

Selling options won 76% of the time and still lost 0.13% on average. Two losing strangles in June 2020, on Bajaj Finance and Reliance, cost 14% and 9% of contract value. Bought options won only 22% of the time and roughly broke even. An advertised strike rate means little without the size of the losses.

## Intraday Nifty and Bank Nifty calls

BusinessLine posts a futures view most mornings. Only 104 of 1,601 posts gave an exact entry in the headline, so treat this as a side result.

| Entry | Trades | Made money before costs | Average |
|---|---|---|---|
| "Go long/short now" | 25 | 68% | +0.12% |
| Buy above or sell below a level | 70 | 34% | -0.23% |
| Buy a dip or sell a rise at a level | 9 | 78% | +0.06% |

Exit is the day's close and stop-losses are ignored. Breakout entries did badly. The "now" calls look good, but 25 trades cannot show skill (p = 0.11).

## Does it hold up?

- **Sources do not differ more than chance.** Shuffling source names within each year, separately for stocks and indices, gives gaps this wide 27% of the time for direction and 66% for trade results.
- **Following the leader failed.** Each month, the source with the best past record went on to trail the others: -0.36% against +0.35% relative to the same trade elsewhere, over 50 months.
- **Early leads faded.** ET F&O Radar went from 9 points above expected in its first half to 3 below in its second. BusinessLine went from 7 above to 3 below.
- **The conclusion survives other choices:** entering at the close, no slippage, published strikes only, without 2020, stocks or indices alone, and one call per stock per month.
- **HDFC trails expected direction in every check**, by 5 to 14 points where the sample is large enough to read. The gap passes the usual 5% test in some checks and not in others.
- **Best lead for further testing:** ET F&O Radar's stock calls, 12 points above expected on 54 calls. It was found by slicing the data, so it is not evidence yet.
- **A few trades matter a lot.** Without the best 1% of trades the average loss rises from 0.06% to 0.25%.

## Limitations

- **Small samples.** The test could reliably detect an edge of about 9 to 16 points per source. A real edge of 3 to 5 points could be missed.
- **Published calls only.** Broker apps, client notes and Telegram channels are not covered. Neither are most of the big houses, which rarely put F&O calls in news headlines.
- **HDFC's record is dated.** The headline archive largely stops carrying Business Standard, its main outlet, after mid-2023. Its recent calls are mostly missing.
- **No targets or stop-losses.** Headlines rarely give them, so trades are held to expiry. An analyst who exits early could do better or worse.
- **Prices are the day's open or close.** Actual fills in thin stock options could be worse than the 2% slippage assumed.
- **Income tax is not included.**

## What it means for investing

- **Don't pay for or copy F&O calls on strike rate.** Nothing here covers costs reliably, and there is no edge to build a strategy on.
- **The odds are poor to begin with.** SEBI found that [91% of individual F&O traders lost money in FY25](https://moneylife.in/article/91-percentage-of-retail-traders-lost-money-in-derivatives-losses-in-fo-surged-41-percentage-to-rs105-lakh-crore-in-fy25-sebi-study/77613.html), a net Rs 1.05 lakh crore. [Transaction tax rose again in April 2026](https://zerodha.com/marketintel/bulletin/445377/revision-in-stt-securities-transaction-tax-from-1st-april-2026).
- **Ask any provider for a verified record.** SEBI's [PaRRVA agency](https://www.angelone.in/news/market-updates/sebi-operationalises-parrva-for-verified-performance-disclosure-to-go-live-from-may-4), live since May 2026, checks the past returns that advisers and analysts advertise.
- **What would raise confidence:** a full call log with strikes, stops and exit messages from one provider. A year of daily calls would settle more than this whole sample.

## Final verdict

These sources cannot be separated from chance, and the typical trade loses a little after costs. If forced to pick, ET F&O Radar has the best gap over expected, but it is not good enough to trade on.

Data: [GDELT Project](https://www.gdeltproject.org/) headlines and a [public copy of NSE F&O daily files](https://github.com/SantoshSrinivas79/NSE-FNO-Data-bank). Method: [methodology.md](methodology.md). Research only, not investment advice.
