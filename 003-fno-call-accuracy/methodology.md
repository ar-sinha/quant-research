# Methodology, study 003

**Rerun:** `pip install -r requirements.txt`, clone the price repository in [data/README.md](data/README.md), then:

```bash
./run.sh PRICE_REPO WORK_DIR
```

[run.sh](run.sh) shows each step and its arguments. Keep the default dates: `04_review.py` corrects drafts by row number, so another headline period would apply those corrections to the wrong rows. `names.py`, `fo.py` and `calib.py` are helpers.

## Calls
- 4,493 candidate headlines from GDELT's Article List became 935 drafts. Each draft was read by the researcher (an AI), and corrections are written out in `04_review.py`. No second reader checked them.
- 681 calls remain after counting the same source, symbol and direction within 3 days once. 13 fall before the price data and 4 had not expired, which leaves 664.
- Excluded: share tips from "F&O stocks to buy" lists, same-day expiry trades and Sensex trades.
- Article bodies were not collected. Several publishers' terms bar scraping.

## Scoring (rules written before any source's result was viewed)
- **Entry:** the day's open if the headline was seen before 09:15 IST, the day's close if seen in market hours, otherwise the next open.
- **Expiry:** the one named. Otherwise the first monthly expiry at least 7 days away for stocks, and the first weekly expiry at least 2 days away for indices (monthly for HDFC Securities and BusinessLine unless weekly is stated).
- **Expected direction:** share of other stock futures in the same volatility third that moved the called way over the same window. For an index, windows of the same length starting within 125 trading days either side.
- **Trade result:** published strikes when the headline gives them, otherwise typical distances measured on about 100 calls that do. Result is (payoff - premium - costs) / contract value. Calendar spreads have a direction result only.
- **Same trade elsewhere:** the same structure on every other F&O stock that day, or the same index on days within 125 trading days with the same time to expiry.
- **Costs:** slippage of 2% of premium for stock options and 0.5% for index options, 0.05% of premium for fees, securities transaction tax by date ([2023](https://zerodha.com/marketintel/bulletin/347967/revision-in-transaction-charges-and-stt-from-1st-april-2023), [2024](https://zerodha.com/z-connect/business-updates/revision-in-exchange-transaction-charges-and-securities-transaction-tax-from-october-1-2024), [2026](https://zerodha.com/marketintel/bulletin/445377/revision-in-stt-securities-transaction-tax-from-1st-april-2026)). Futures pay 0.05% plus tax for the round trip. Flat brokerage per order is not modelled separately.

## Statistics
- Standard errors are clustered by month. Sources with 30 or more calls are ranked. q-values are Benjamini-Hochberg across four sources.
- Shuffle test: 2,000 permutations of source names within year and stock/index, with outcomes capped at the 1st and 99th percentiles.
- Follow the leader: each month, the source with the best average excess result on finished trades (at least 15), against the other sources with calls that month.
- Smallest reliably detectable gap: 2.8 standard errors (80% power, 5% test).

## Changed after seeing first results
- Transaction tax rates for options before April 2023 and on exercise after April 2026 were corrected. No reported figure moved by more than 0.001 percentage points of contract value.
- The intraday reader was tightened. The first version scored 326 posts but mistook some targets for entry prices. The final version keeps only headlines with an explicit entry.

## Intraday
- Entry is the bracketed futures price for "now" calls, or the headline's level if the day's range reached it after opening on the near side. Exit is that day's settlement price. Daily data cannot show whether the level was reached before the post appeared.
