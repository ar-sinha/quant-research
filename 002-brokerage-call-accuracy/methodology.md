# Methodology, study 002

**Rerun:** `pip install -r requirements.txt`, get the inputs listed in [data/README.md](data/README.md), then:

```bash
./run.sh PRICE_REPO REF_DIR NIFTY_CSV WORK_DIR
```

[run.sh](run.sh) shows each step and its arguments. It downloads the headlines, builds the price panel, parses and scores the calls, and writes the tables and charts to `WORK_DIR/results`. The analysis step needs several years of calls, so a short date range stops after scoring.

## Calls
- Every headline GDELT saw on 12 Indian financial news sites, Monday to Saturday, 08:30 to about 00:20 IST. Three forms are read: the fixed series ("Buy X, target price Rs N: Broker"), "Broker maintains buy on X, target Rs N", and plain-text headlines naming one house, one company and one rating.
- Buy side: buy, add, accumulate, overweight, outperform. Sell side: sell, reduce, underweight, underperform. Neutral and hold are dropped.
- Calls credited only to a person are dropped. They are mostly short-term technical tips.
- The same house, stock and side within 10 days counts once.
- An unstated target date is taken as 12 months.
- Hand check: 90 random calls. All 44 fixed-format headlines in the first 50 matched the headline. One of the plain-text headlines covered several stocks and was tied to only one of them.

## Prices
- Raw daily prices for all NSE shares, including those later delisted. 433 files that repeat an earlier day were removed, and one day (8 Aug 2022) is missing.
- Splits and bonuses are detected from the overnight price ratio and snapped to common ratios. 30 demergers, special dividends and rights issues use the actual ratio, and seven bonuses were set by hand. Bonuses that move the price less than 20% could be missed. Majesco is excluded (special dividend of Rs 974 on a Rs 986 share).
- Dividends are not included, in line with how price targets are set.

## Scoring (rules set before any house's result was viewed)
- Entry: first close after the headline. Exit: last close within 365 days, or the last traded price for a merged or delisted stock.
- Target touched: the day's high (low for sells) reached the target at any point. Only targets beyond the entry price count.
- Similar stocks: same date, same fifth by trading value, same third by volatility. The expected hit rate is the share of those stocks that made the same percentage move in the same window.
- Standard errors are clustered by stock and by quarter. Only houses with 100 or more calls are ranked. q-values are Benjamini-Hochberg.

## Added after seeing the first results
- The main sample keeps calls with targets at least 10% away, plus calls with no stated target. Some houses publish weekly trading calls with targets 2% to 6% away, which a 12-month window flatters. Results for all calls are in `results/all_calls/`.
- Standard errors were first clustered by month, then changed to quarter as the more cautious choice.
- Walk-forward: each quarter, houses are ranked only on calls whose 12 months had already ended (at least 40 such calls).
