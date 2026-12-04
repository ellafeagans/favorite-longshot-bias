"""Reusable functions for the favorite-longshot bias analysis."""

import numpy as np
import statsmodels.api as sm


def logit(p):
    """Convert a probability to log-odds: log(p / (1 - p))."""
    return np.log(p / (1 - p))


def add_fair_probs(bets, book):
    """Add implied probability, overround and fair (de-vigged) probability columns.

    Expects one row per match outcome, with columns `match_id` and `odds_{book}`.
    Uses the multiplicative method: each implied probability is divided by the
    match total. Matches missing any of their three odds get NaN.
    """
    bets[f"imp_{book}"] = 1 / bets[f"odds_{book}"]
    grouped = bets.groupby("match_id")[f"imp_{book}"]
    booksum = grouped.transform("sum").where(grouped.transform("count") == 3)
    bets[f"overround_{book}"] = booksum - 1
    bets[f"p_{book}"] = bets[f"imp_{book}"] / booksum
    return bets


def fit_slope(data, book):
    """Fit won ~ logit(fair probability) for one bookmaker.

    Standard errors are clustered by match. Returns
    (slope, ci_low, ci_high, number_of_matches).
    """
    d = data.dropna(subset=[f"p_{book}"])
    X = sm.add_constant(logit(d[f"p_{book}"]).rename("logit_p"))
    m = sm.Logit(d["won"], X).fit(
        disp=0, cov_type="cluster", cov_kwds={"groups": d["match_id"]}
    )
    b, se = m.params["logit_p"], m.bse["logit_p"]
    return b, b - 1.96 * se, b + 1.96 * se, d["match_id"].nunique()
