# The Favorite-Longshot Bias in European Soccer Betting

Do betting markets misprice favorites and longshots? This project tests the favorite-longshot bias across **82,000+ matches** in 10 European leagues over 21 seasons (2005/06–2025/26), comparing a retail bookmaker (Bet365) with a sharp one (Pinnacle).

## TL;DR

1. **Bettors lose far more on longshots.** Backing every outcome Bet365 priced at 5–10% lost **23 cents per dollar**; backing outcomes priced at 65–90% lost only **1–2 cents**.
2. **The pattern comes mainly from how margins are distributed.** Bet365 marks up longshots by **13–22%** over the fair price, versus about **4%** for heavy favorites; Pinnacle's markup is flat at about **3%**. With the standard (multiplicative) de-vig method, both bookmakers show a significant bias (Bet365 calibration slope **1.07**). With a method that removes more of the margin from longshots, **the bias disappears for both** (slopes 0.995 and 1.008).
3. **It can't be exploited simply.** A favorites strategy chosen on 2005–2014 data returned **+3.0%** in training but **−2.9%** on 2015–2025 (95% CI −7.4% to +1.5%).

## The question

The favorite-longshot bias is the long-documented pattern that longshots win less often than their odds imply, while favorites win more often. I first presented it in a lecture at DELTA, Notre Dame's probability, statistics and markets club. This project asks three questions:

1. **Does the bias exist** in soccer betting, and how large is it?
2. **Has it changed** over two decades?
3. **Is it bigger at a retail bookmaker** than at a sharp one?

## Data

Free historical results and odds from [football-data.co.uk](https://www.football-data.co.uk):

- **Leagues (10):** the top two divisions of England, Germany, Italy, Spain and France.
- **Seasons (21):** 2005/06 to 2025/26, 210 CSV files in total.
- **Bookmakers:** Bet365 (retail; all seasons) and Pinnacle (sharp; 2012/13 to February 2026).

**Cleaning:** dates parsed from mixed formats; 22 rows with no recorded result removed; 2 impossible Bet365 odds (0.00) treated as missing; 48 rows in two 2007/08 files with trailing empty fields recovered after checking that their values were correctly aligned; no duplicate matches. Final sample: **82,355 matches** with Bet365 odds, **52,177** with Pinnacle odds and **52,140** with both.

## Method

**Implied probability.** Decimal odds of *d* imply a break-even probability of 1/*d*.

**Overround.** A bookmaker's three implied probabilities (home, draw, away) sum to more than 100%; the excess is its margin.

**De-vigging.** Removing the margin gives the bookmaker's "fair" probabilities. The main analysis uses the **multiplicative** method (divide each implied probability by the match total), which assumes the margin is spread in proportion to each outcome's probability. A robustness check uses the **power** method (raise each implied probability to the power *k* that makes them sum to 1), which removes proportionally more margin from longshots.

**Measuring the bias.**
- **Calibration by bin:** group outcomes into 5% probability bins and compare predicted with actual win rates, with 95% Wilson confidence intervals.
- **Calibration slope:** a logistic regression of the result on the log-odds of the fair probability. A slope of 1 means perfectly calibrated prices; **above 1 means favorites are underpriced and longshots overpriced**. Standard errors are clustered by match, since each match's three outcomes are linked.
- **Bookmaker comparison:** both bookmakers are compared on the same matches in a single stacked model, so the shared noise cancels out.

## Results

### Bookmaker margins have changed

![Bookmaker margin by season](figures/overround_by_season.png)

Bet365's average overround fell from 10.5% in 2005/06 to about 5.2% by the mid-2010s, then rose to 6.8% by 2025/26. Pinnacle's margin was around 2.5% through 2016 and has since climbed to about 4%.

### Q1: Longshots win less than priced, favorites more

![Calibration gap](figures/calibration_gap_b365.png)

Using multiplicative fair probabilities, Bet365 outcomes priced at 5–10% won 6.5% of the time versus 7.9% predicted, while favorites priced at 65–85% won about 3 percentage points more often than predicted. The calibration slope is **1.073 (95% CI 1.054–1.093)**, well above 1. The bias is similar for home and away outcomes (1.08 and 1.09) and stronger among draws (1.25), which cover a much narrower probability range.

![Returns by probability](figures/returns_by_probability_b365.png)

In money terms, the cost falls heavily on longshot bettors: about 23 cents lost per dollar on outcomes priced at 5–10%, compared with 1–2 cents on outcomes priced at 65–90%.

### Q2: The bias weakened after 2005–09 but has not disappeared

![Bias by era](figures/bias_by_era.png)

Bet365's slope was highest in 2005–09 (1.12) and about 1.05–1.06 in the 2010s. That decline is borderline significant (z = 1.97) and should be read as suggestive; there is no significant change from 2015–19 to 2020–25 (z = −0.90). The slope's movement over time broadly tracks the margin trend above.

### Q3: The retail bookmaker shows a larger bias, because it loads its margin onto longshots

On the 52,140 matches priced by both bookmakers, Bet365's slope (1.061) is significantly higher than Pinnacle's (1.046): the difference is 0.014 with z = 14.0.

![Markup by probability](figures/markup_by_probability.png)

Measured against Pinnacle's fair price, Bet365 marks up outcomes priced at 5–10% by 13% and the longest shots by over 20%, versus about 4% for heavy favorites. Pinnacle's markup is flat at about 3%.

Second divisions carry higher margins than top divisions (7.0% vs 5.9% at Bet365) but show no detectable difference in bias (z = −0.64).

### Robustness: the bias depends on the de-vig method

| Bookmaker | Multiplicative slope | Power slope (95% CI) |
|---|---|---|
| Bet365 | 1.073 | 0.995 (0.977–1.013) |
| Pinnacle | 1.046 | 1.008 (0.985–1.031) |

Under the power method, neither bookmaker shows a significant bias. The losses bettors face on longshots at quoted prices are real, but the evidence suggests they come mainly from how bookmakers distribute their margin rather than from bookmakers misjudging probabilities.

### Can it be exploited?

![Backtest equity curve](figures/backtest_equity_curve.png)

A simple strategy (bet every outcome Bet365 priced at or above a threshold) was tuned on 2005–2014 and tested unchanged on 2015–2025. The best training threshold (85%) returned +3.0%, but on only 111 bets; out of sample it returned −2.9% over 221 bets (95% CI −7.4% to +1.5%). The training result was mostly luck, a textbook case of overfitting.

## Limitations

- **De-vig method.** Every de-vig method assumes where the margin sits. The measured bias is method-dependent, so results should be read with both methods in mind.
- **Odds timing.** The odds are those recorded by football-data.co.uk and may not match what a bettor could get at any particular moment.
- **Coverage.** Pinnacle odds are unavailable before 2012/13 and after February 2026, so comparisons with Pinnacle cover a shorter window.
- **Causes not tested.** The data show *that* margins changed over time, not *why*.
- **Backtest realism.** It ignores bet limits, which retail bookmakers often impose on winning customers, and its test sample is small.
- **One market.** Results are for three-way (home/draw/away) soccer markets and may not carry over to other sports or prediction markets.

## Repository structure

```
favorite-longshot-bias/
├── src/
│   ├── download.py        # downloads the 210 CSV files
│   └── flb.py             # shared functions: logit, de-vig methods, slope fit
├── notebooks/
│   ├── 01_load_data.ipynb         # load, clean, reshape to one row per outcome
│   ├── 02_probabilities.ipynb     # implied and fair probabilities, margins
│   ├── 03_bias_test.ipynb         # Q1: calibration, returns, regression, robustness
│   ├── 04_over_time.ipynb         # Q2: bias by season and era
│   ├── 05_sharp_vs_retail.ipynb   # Q3: Bet365 vs Pinnacle, markup, divisions
│   └── 06_backtest.ipynb          # out-of-sample strategy test
├── tests/
│   └── test_flb.py        # unit tests for the shared functions
├── figures/               # charts used in this README
└── requirements.txt       # pinned package versions
```

## How to run

```bash
git clone https://github.com/ellafeagans/favorite-longshot-bias.git
cd favorite-longshot-bias
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/download.py     # about 4 minutes; saves data to data/raw/
python -m pytest           # runs the tests
```

Then run the notebooks in order, 01 through 06. Notebook 01 creates the processed data that the others read.

## References

- Snowberg, E. and Wolfers, J. (2010). "Explaining the Favorite-Long Shot Bias: Is it Risk-Love or Misperceptions?" *Journal of Political Economy*, 118(4), 723–746.
- Football-Data.co.uk, historical results and betting odds data.

## Author

Ella Feagans, University of Notre Dame (B.B.A. Finance, intended second major in Computer Science, Class of 2030)

## Acknowledgments

I used Claude (Anthropic) as a tutor and coding assistant throughout this project. It explained concepts and suggested code and README drafts; I typed, ran and verified code, made the analysis decisions and checked every result against the data.