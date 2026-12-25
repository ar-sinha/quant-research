# Data for study 003

Nothing is stored here. The call-level file is left out because it holds NSE price levels and publisher headlines. Both inputs are public:

- **Headlines:** [GDELT Article List](https://blog.gdeltproject.org/announcing-the-gdelt-article-list-rss-feed/), open licence. Script 01 downloads it.
- **Prices:** [NSE-FNO-Data-bank](https://github.com/SantoshSrinivas79/NSE-FNO-Data-bank), commit `0e793a9aa7c0c6e0925cebfa90305ec9729ad11d`, a public copy of NSE's daily F&O files. 1,636 trading days, 13 April 2020 to 3 December 2026, including expired contracts, about 2.6 GB with history left out (`git clone --depth 1`). NSE owns the prices, so raw files are not kept here and should not be republished.
