"""Reusable functions for the favorite-longshot bias analysis."""

import numpy as np
import statsmodels.api as sm
import pandas as pd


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


def add_fair_probs_power(bets, book):
    """Add power-method fair probabilities as `pp_{book}`.

    For each match, finds k so that the implied probabilities raised to k
    sum to 1 (by bisection). Removes proportionally more margin from
    longshots than the multiplicative method. Matches missing odds get NaN.
    """
    imp = 1 / bets[f"odds_{book}"]
    by_match = imp.groupby(bets["match_id"])
    complete = by_match.transform("count") == 3

    lo = pd.Series(1.0, index=bets.index)
    hi = pd.Series(5.0, index=bets.index)
    for _ in range(50):
        mid = (lo + hi) / 2
        total = (imp**mid).groupby(bets["match_id"]).transform("sum")
        too_big = total > 1
        lo = lo.where(~too_big, mid)
        hi = hi.where(too_big, mid)

    k = (lo + hi) / 2
    bets[f"pp_{book}"] = (imp**k).where(complete)
    return bets
