# Data for study 002

Nothing is stored here. The call-level file is left out because it holds publisher headlines and values derived from NSE prices. Everything needed to rebuild it is public:

| Input | Where | Passed to `run.sh` as |
|---|---|---|
| Headlines | [GDELT Article List](https://blog.gdeltproject.org/announcing-the-gdelt-article-list-rss-feed/), 1 Jan 2020 to 23 Dec 2025. Script 01 downloads it. [Open for any use with attribution](https://www.gdeltproject.org/about.html#termsofuse) | nothing |
| Share prices | [Public copy of NSE's daily bhavcopy files](https://github.com/olo-founder/olo-ai-training-data-nse-day-delivery-candle), commit `e9163a05d89a8b8adf9ed028710f2bbc75eced0a`, about 770 MB | `PRICE_REPO` |
| Names and symbol changes | NSE's [EQUITY_L.csv](https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv), [symbolchange.csv](https://nsearchives.nseindia.com/content/equities/symbolchange.csv) and [namechange.csv](https://nsearchives.nseindia.com/content/equities/namechange.csv), saved in one folder | `REF_DIR` |
| Nifty 50 closes | [NSE Indices historical data](https://www.niftyindices.com/reports/historical-data), a CSV with `date` and `close` | `NIFTY_CSV` |

The price repository's licence covers its code. NSE owns the prices, so don't republish them.
