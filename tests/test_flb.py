import numpy as np
import pandas as pd
import pytest

from src.flb import add_fair_probs, add_fair_probs_power, logit


def make_match(odds):
    """One match with home, draw and away odds, in the long format."""
    return pd.DataFrame(
        {"match_id": [0, 0, 0], "outcome": ["H", "D", "A"], "odds_B365": odds}
    )


def test_logit_of_half_is_zero():
    assert logit(0.5) == 0


def test_logit_is_symmetric():
    assert logit(0.2) == pytest.approx(-logit(0.8))


def test_fair_probs_sum_to_one():
    df = add_fair_probs(make_match([2.0, 3.5, 4.0]), "B365")
    assert df["p_B365"].sum() == pytest.approx(1.0)


def test_overround_matches_hand_calculation():
    df = add_fair_probs(make_match([8.0, 5.5, 1.33]), "B365")
    expected = 1 / 8 + 1 / 5.5 + 1 / 1.33 - 1
    assert df["overround_B365"].iloc[0] == pytest.approx(expected)


def test_missing_odds_give_nan():
    df = add_fair_probs(make_match([2.0, np.nan, 4.0]), "B365")
    assert df["p_B365"].isna().all()


def test_power_probs_sum_to_one():
    df = add_fair_probs_power(make_match([2.0, 3.5, 4.0]), "B365")
    assert df["pp_B365"].sum() == pytest.approx(1.0)


def test_power_takes_more_from_longshots():
    df = add_fair_probs(make_match([1.3, 5.0, 9.5]), "B365")
    df = add_fair_probs_power(df, "B365")
    longshot = df.iloc[2]
    assert longshot["pp_B365"] < longshot["p_B365"]