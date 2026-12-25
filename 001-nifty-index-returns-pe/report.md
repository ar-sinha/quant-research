# Nifty indices: returns since 2005, and whether a low PE predicts a jump

Data to 24 December 2026. Study 001.

## Verdict

**Best median rolling return: Microcap 250 over 3, 7 and 10 years, Midcap 150 over 1 and 5 years.** Midcap 150 is the better risk-adjusted choice of the two.

**"A very cheap PE means the price shoots up next month": partially supported for the Nifty 50, not proven for the rest.** Months that began with the Nifty 50 PE in its cheapest fifth (below about 14.3 in today's terms) returned 3.0% on average over the next month, against 0.8% otherwise. But PE explains only about 2% to 3% of the variation in next-month returns. The link is much stronger over 12 months, and nearly all of it comes from before 2010. The Nifty 50 has not had a month-end that cheap since September 2013.

## What was tested

- **Indices:** Nifty 50, Nifty 100, Midcap 150, Smallcap 250 (read from "small cap 150 250") and Microcap 250, using total return indices (TRI), which reinvest dividends.
- **Fair comparison window:** 1 April 2005 to 24 December 2026, the longest period all five share. The Nifty 50 TRI goes back to June 1999 and the Nifty 100 TRI to January 2003.
- **Rolling returns:** every trading day as a start date, held for 1, 3, 5, 7 and 10 years.
- **PE test:** PE at each month-end against the TRI return over the next 1, 3, 6, 12, 24, 36 and 60 months. The null hypothesis is that PE says nothing about future returns.
- **PE history is shorter than price history:** Nifty 50 from 1999, Nifty 100 from December 2005, Midcap 150 and Smallcap 250 from April 2016, Microcap 250 from May 2021.

## Returns since April 2005

Microcap 250 made the most money, but it fell 82% in 2008-09 and took almost seven years to recover. Midcap 150 got within half a point of its annual return with less risk.

![Growth of 100 rupees since April 2005](results/chart1_growth.png)

| Index | CAGR | Volatility | Sharpe | Worst fall | Years to recover |
|---|---|---|---|---|---|
| Nifty 50 | 13.6% | 20.8% | 0.45 | -60% | 2.7 |
| Nifty 100 | 13.9% | 21.1% | 0.46 | -61% | 2.7 |
| Midcap 150 | 16.7% | 25.9% | 0.50 | -73% | 6.4 |
| Smallcap 250 | 15.5% | 28.6% | 0.44 | -76% | 6.4 |
| Microcap 250 | 17.1% | 32.8% | 0.46 | -82% | 6.9 |

On their own longest history, the Nifty 50 returned 13.3% a year from June 1999 and the Nifty 100 returned 16.2% from January 2003. The Nifty 100 figure is flattered by starting just before the 2003 bull run.

## Rolling returns

![Median rolling returns by holding period](results/chart2_rolling.png)

| | Nifty 50 | Nifty 100 | Midcap 150 | Smallcap 250 | Microcap 250 |
|---|---|---|---|---|---|
| 5-year windows that lost money | 0.1% | 0.0% | 0.8% | 7.0% | 11.7% |
| Worst 5-year return, a year | -1.0% | -0.7% | -2.3% | -6.2% | -11.9% |
| 5-year windows that beat the Nifty 50 | n/a | 79% | 78% | 51% | 60% |

The lead is not statistically secure. Resampling the history gives Midcap 150 an 82% chance of truly out-returning the Nifty 50, and Microcap 250 a 69% chance. Both fall short of the usual 95% bar. Twenty-one years holds only about two independent 10-year periods.

## PE over price

The line is the index level. Blue marks days when PE was in its cheapest fifth and red marks the dearest fifth. The PE itself sits directly underneath on the same dates.

![Nifty 50 and Nifty 100 price coloured by PE](results/chart3_pe_price_large.png)

![Midcap 150, Smallcap 250 and Microcap 250 price coloured by PE](results/chart4_pe_price_smid.png)

PE for the smaller indices is a poor gauge before 2021. Losses at some constituents pushed the Smallcap 250 PE as high as 44,711, and on 173 days there was no PE to report. A "cheap" reading today is partly a comparison with those distorted years.

## Does cheap lead to a jump?

**Nifty 50, by starting PE (month-ends, June 1999 to November 2026):**

| PE at the start | Average next month | Months that rose | Average next 12 months |
|---|---|---|---|
| Cheapest fifth (below 14.3) | 3.0% | 67% | 40% |
| Second (14.3 to 16.9) | 1.4% | 56% | 17% |
| Middle (17.0 to 19.2) | 0.9% | 63% | 4% |
| Fourth (19.2 to 21.8) | 1.2% | 59% | 8% |
| Dearest fifth (above 21.8) | -0.1% | 54% | 8% |

- **Big jumps are more likely, not likely.** A gain of 8% or more followed 25% of cheap months and 8% of the others. A drop of 5% or more followed 10% of cheap months, about the same as the 12% otherwise.
- **There is no trigger level.** Returns improve gradually as PE falls. About half of the largest one-month gains started outside the cheapest fifth, including April 2020 and November 2026.
- **PE and price move together in the same month** (correlation 0.87 for the Nifty 50). That is arithmetic, because price is the P in PE. It is not a forecast.

![Nifty 50 starting PE against later returns](results/chart5_scatter.png)

**Rank correlation between starting PE and later return.** Negative means cheap was followed by better returns. The p-value is the simulated chance of a link this strong if PE had no predictive power. It is computed on earnings yield (1/PE), which copes better with extreme PE values.

| Index | Next month | p | Next 12 months | p | Months of PE data |
|---|---|---|---|---|---|
| Nifty 50 | -0.18 | 0.007 | -0.42 | 0.006 | 330 |
| Nifty 100 | -0.12 | 0.12 | -0.31 | 0.07 | 252 |
| Midcap 150 | -0.05 | 0.55 | -0.37 | 0.38 | 128 |
| Smallcap 250 | -0.07 | 0.23 | -0.24 | 0.39 | 128 |
| Microcap 250 | -0.10 | 0.23 | -0.23 | 0.40 | 67 |

## Robustness

- **Period: it fails.** From 2010 onward the Nifty 50 correlation is -0.08 for one month (p = 0.35) and -0.20 for 12 months (p = 0.52). Only 6 of its 67 cheapest months came after 2009.
- **Few real episodes.** The cheap months cluster in 1999, 2001-05 and 2008-09. That is about three or four events, not 67 independent ones.
- **2021 PE change: it survives.** NSE moved PE from standalone to consolidated earnings on 31 March 2021, which cut the Nifty 50 PE by 17% overnight. Adjusting older values for this barely changes the result (p = 0.010 for both one month and 12 months).
- **Price-to-book: it agrees for large caps.** For the Nifty 50 the p-values are 0.016 for one month and 0.006 for 12 months.
- **Forecasting in real time: it fails.** Using only what was known at each date, PE predicted Nifty 50 returns no better than the plain historical average.

**As a trading rule.** This rule holds cash when the Nifty 50 PE is in the dearest fifth of its history so far, and otherwise holds the index. Costs are 0.1% per switch.

| Period | Rule | CAGR | After tax | Worst fall (month-end) |
|---|---|---|---|---|
| 2004 to 2026 | PE rule | 15.7% | 13.7% | -37% |
| 2004 to 2026 | Buy and hold | 13.6% | 13.0% | -55% |
| 2010 to 2026 | PE rule | 12.2% | 10.8% | -19% |
| 2010 to 2026 | Buy and hold | 11.3% | 10.6% | -29% |

After tax, the rule's return is close to buy and hold since 2010, with a smaller fall. The same rule on the Nifty 100 lost to buy and hold: 10.7% against 11.4% before tax. Waiting for the cheaper half of PE history was worse on both indices.

## Limitations

- **Back-calculated history.** Midcap 150 and Smallcap 250 launched in April 2016 and Microcap 250 in May 2021. NSE calculated earlier values afterwards, and nobody could have invested in them then. How well those years handle delisted companies is unverified.
- **Index returns are not fund returns.** Fund fees, tracking error and trading impact are left out, and they bite hardest in microcaps.
- **Hindsight in the PE bands.** The "cheapest fifth" cut-offs use the full history, so an investor could not have known them in advance. The forecasting and trading-rule tests avoid this.
- **Many tests.** Five indices and seven horizons mean a few low p-values would appear by luck.
- **Assumptions.** Cash earns 6% a year before 2011 and the Nifty 1D Rate Index after that. Tax is 20% on gains held under 12 months and 12.5% beyond, with no exemption.

## What it means for investing

- **Use PE to set expectations, not to time entries.** A Nifty 50 PE under about 14 to 15 has been a good time to add money for the next one to three years. It is not a one-month trade.
- **Today is not cheap or expensive.** The Nifty 50 PE is 20.6. That is higher than 68% of its history on the adjusted series, but lower than 84% of days since April 2021.
- **Midcap 150 is the strongest candidate for a long-term tilt.** Smallcap 250 took more risk than Midcap 150 for a lower return.
- **Next test worth running:** whether the PE of mid and small caps relative to the Nifty 50 predicts which one leads. That removes the market-wide level that weakens this test.

## Final verdict

Cheap PE is a real but slow signal for the Nifty 50, built on a few episodes before 2010. It gives no usable one-month trigger. For Midcap 150, Smallcap 250 and Microcap 250 the PE history is too short and distorted to say.

## Sources

- [NSE Indices historical data](https://www.niftyindices.com/reports/historical-data): TRI, price, PE, PB and the Nifty 1D Rate Index, downloaded 24 December 2026
- [NSE Indices press release, 23 February 2021](https://www.niftyindices.com/Press_Release/ind_prs23022021_1.pdf): move to consolidated earnings
- [NSE Indices press release, 10 May 2021](https://www.niftyindices.com/Press_Release/ind_prs10052021.pdf): Microcap 250 launch
- Factsheets with launch dates: [Midcap 150](https://nsearchives.nseindia.com/content/indices/ind_Nifty_Midcap_150.pdf), [Smallcap 250](https://www.niftyindices.com/Factsheet/ind_nifty_smallcap_250.pdf)
