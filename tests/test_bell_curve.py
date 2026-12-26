"""Three tests for the bell curve numbers. They need no database. Run: python -m pytest -q"""
import numpy as np
from scipy.stats import norm

from mrl.bell_curve import sigma_from_var, var_and_es

FILED_VAR_99 = 162.619  # FFIEC 102 line 2 (60-day average), Q3 2026, in $ millions

# The figures in the README table, in $ millions to 1 decimal.
README_SIGMA = 69.9
README_VAR_975 = 137.0
README_ES_975 = 163.4
README_ES_99 = 186.3


def test_1_code_matches_the_readme_table():  # ref 78d8dc2bf13e
    sigma = sigma_from_var(FILED_VAR_99)
    var_975, es_975 = var_and_es(sigma, 0.975)
    es_99 = var_and_es(sigma, 0.99)[1]
    assert round(sigma, 1) == README_SIGMA
    assert round(var_975, 1) == README_VAR_975
    assert round(es_975, 1) == README_ES_975
    assert round(es_99, 1) == README_ES_99


def test_2_the_99_var_comes_back_to_the_filed_number():
    sigma = sigma_from_var(FILED_VAR_99)
    var_99, es_99 = var_and_es(sigma, 0.99)
    assert round(var_99, 3) == FILED_VAR_99


def test_3_es_is_the_average_loss_beyond_var():
    """The formula must equal the definition: a weighted average of every loss beyond VaR."""
    sigma = sigma_from_var(FILED_VAR_99)
    for confidence in (0.975, 0.99):
        var, es = var_and_es(sigma, confidence)
        losses = np.linspace(var, 10 * sigma, 100_000)  # every loss from VaR to 10 sigmas out
        weights = norm.pdf(losses / sigma)              # how likely each loss is
        average = np.average(losses, weights=weights)
        assert abs(average - es) < 0.01
