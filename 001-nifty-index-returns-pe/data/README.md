# Data for study 001

The raw files are not included. [NSE Indices' terms of use](https://www.niftyindices.com/terms-of-use) do not allow its data to be republished, or collected automatically without written consent.

To rerun the study, export the history from [NSE Indices historical data](https://www.niftyindices.com/reports/historical-data) and save it here with dates as `YYYY-MM-DD`:

| File | Columns | From |
|---|---|---|
| `{index}_tri.csv` | `date, totalreturnsindex` | Nifty 50: Jun 1999. Nifty 100: Jan 2003. Others: Apr 2005 |
| `{index}_price.csv` | `date, open, high, low, close` | same or earlier |
| `{index}_pe.csv` | `pe, pb, divyield, date` | Nifty 50: Jan 1999. Nifty 100: Dec 2005. Midcap 150 and Smallcap 250: Apr 2016. Microcap 250: May 2021 |
| `cash1d_price.csv` | `date, close` | Nifty 1D Rate Index, Jan 2011 |

`{index}` is one of `n50`, `n100`, `mid150`, `small250`, `micro250`.
