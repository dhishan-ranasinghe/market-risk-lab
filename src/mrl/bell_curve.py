"""Draw chart 4: Bank of America's filed VaR on a bell curve, with VaR and ES marked.

Run from market-risk-lab:   python -m mrl.bell_curve
Output: reports/figures/04_var_es_bell_curve.png

Only the 99% VaR is Bank of America's number: FFIEC 102 line 2, a 10-business-day loss, averaged
over the last 60 business days. It is the VaR that sets the capital charge (3.65 x line 2 = line 4).
Everything else is my estimate: it assumes losses follow a normal curve with a mean of zero.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

from mrl.db import get_engine
from mrl.plots import BASE, FIG_DIR, INK, INK_2, SOURCE  # same look as charts 1 to 3

RED, BLUE = "#ec4647", "#257de0"  # red = VaR and the losses beyond it, blue = ES


# Part 1: the maths

def sigma_from_var(var_99: float) -> float:
    """On a normal curve VaR = z x sigma, so sigma = VaR / z."""
    return var_99 / norm.ppf(0.99)          # z = 2.3263, Excel: NORM.S.INV(0.99)


def var_and_es(sigma: float, confidence: float) -> tuple[float, float]:
    """VaR, and ES (the average loss beyond VaR), at one confidence level."""
    z = norm.ppf(confidence)                # how many sigmas out VaR sits
    height = norm.pdf(z)                    # height of the curve at VaR, Excel: NORM.S.DIST(z, FALSE)
    var = z * sigma
    es = sigma * height / (1 - confidence)  # 1 - confidence is the red area
    return var, es


# Part 2: the two filed numbers, from the database

def read_filed(engine) -> tuple[float, int]:
    """The 60-day average 99% VaR in $ millions, and the exceptions over the last four quarters."""
    sql = """
        SELECT MAX(CASE WHEN line_no = '2' AND report_date = '2026-09-30' THEN value END) / 1000 AS var_99,
               SUM(CASE WHEN line_no = 'M.15' THEN value END) AS exceptions
        FROM ffiec102_items
        WHERE report_date BETWEEN '2025-12-31' AND '2026-09-30'
    """
    row = pd.read_sql(sql, engine).iloc[0]
    return float(row["var_99"]), int(row["exceptions"])


# Part 3: the drawing

def money(x: float) -> str:
    """162.619 becomes $162.6m. The backslash stops matplotlib reading $ as maths."""
    return f"\\${x:.1f}m"


def draw_level(left, right, sigma: float, confidence: float, status: str) -> None:  # ref c5c5999e98be
    """One confidence level: the whole curve on the left, its tail enlarged on the right."""
    var, es = var_and_es(sigma, confidence)
    height = norm.pdf(var / sigma)                 # height of the curve at VaR
    es_height = norm.pdf(es / sigma)               # height of the curve at ES
    tail = 1 - confidence                          # the red area: 0.025 or 0.01
    x = np.linspace(-4 * sigma, 4 * sigma, 1000)   # from a 4-sigma gain to a 4-sigma loss
    beyond = np.linspace(var, 4 * sigma, 500)      # only the losses beyond VaR

    for ax in (left, right):                       # the same curve goes in both panels
        ax.plot(x, norm.pdf(x / sigma), color=INK_2, linewidth=2)
        ax.fill_between(beyond, norm.pdf(beyond / sigma), color=RED, alpha=0.3, linewidth=0)
        ax.vlines(var, 0, height, color=RED, linewidth=3)
        ax.set_yticks([])
        ax.tick_params(colors=INK_2, labelsize=9, length=0)
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.spines["bottom"].set_color(BASE)

    # Left panel: the whole curve
    left.set_title(f"{100 * confidence:g}% confidence", loc="left", fontsize=11, color=INK)
    left.set_xlim(-4 * sigma, 4 * sigma)
    left.set_ylim(0, 0.45)
    left.vlines(0, 0, norm.pdf(0), color=BASE, linewidth=1)
    left.hlines(norm.pdf(1), 0, sigma, color=INK, linewidth=2)
    left.text(0.4 * sigma, 0.4, f"peak height {norm.pdf(0):.4f}", fontsize=9, color=INK_2)
    left.text(1.1 * sigma, norm.pdf(1), f"σ = {money(sigma)} (estimated)", fontsize=9, color=INK_2)
    left.text(0, 0.08, f"{100 * confidence:g}% of\n10-day periods", ha="center", fontsize=9,
              color=INK_2, bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
    left.text(var + 0.1 * sigma, height + 0.01, f"{100 * tail:g}%", fontsize=9, color=INK_2)
    left.set_xticks([-3.4 * sigma, 0, var, 3.4 * sigma], ["← gains", "0", "VaR", "losses →"])

    # Right panel: the tail, enlarged
    right.set_title(f"Zoom: red area = {tail:g} ({100 * tail:g}% of 10-day periods)",
                    loc="left", fontsize=11, color=INK)
    right.set_xlim(1.8 * sigma, 4.1 * sigma)
    right.set_ylim(0, 0.085)
    right.vlines(es, 0, es_height, color=BLUE, linewidth=3)
    right.text(var + 0.05 * sigma, height + 0.002,
               f"VaR {money(var)} ({status}), height {height:.5f}", fontsize=9, color=INK)
    right.text(es + 0.05 * sigma, es_height + 0.002,
               f"ES {money(es)}, height {es_height:.5f}\n= {money(sigma)} × {height:.5f} ÷ {tail:g}",
               fontsize=9, color=INK)
    ticks = [var, es, 3 * sigma, 3.5 * sigma, 4 * sigma]
    right.set_xticks(ticks, [f"{money(t)}\n{t / sigma:.4g}σ" for t in ticks])


def main() -> None:
    var_99, exceptions = read_filed(get_engine())
    sigma = sigma_from_var(var_99)
    var_975, es_975 = var_and_es(sigma, 0.975)
    es_99 = var_and_es(sigma, 0.99)[1]
    print(f"$ millions: sigma {sigma:.1f}, 97.5% VaR {var_975:.1f} and ES {es_975:.1f}, "
          f"99% VaR {var_99:.1f} (filed) and ES {es_99:.1f}")

    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    fig.subplots_adjust(left=0.06, right=0.97, top=0.82, bottom=0.16, hspace=0.4, wspace=0.1)
    draw_level(axes[0, 0], axes[0, 1], sigma, 0.975, "estimated")
    draw_level(axes[1, 0], axes[1, 1], sigma, 0.99, "filed")

    fig.text(0.06, 0.955, f"On a normal curve, 97.5% ES ({money(es_975)}) and 99% VaR "
                          f"({money(var_99)}) are almost the same loss", fontsize=13, color=INK)
    fig.text(0.06, 0.885, "Filed by BofA: only the 99% VaR, a 10-business-day loss, averaged over 60 business "
                          "days (FFIEC 102 line 2, Q3 2026).\nThe rest is estimated: losses follow a normal curve "
                          "with a mean of zero. ES (expected shortfall) is the average loss beyond VaR.",
             fontsize=10, color=INK_2)
    fig.text(0.06, 0.05, f"Limit: BofA's daily loss went past its one-day 99% VaR on {exceptions} days in the "
                         "last four quarters. 1% of days would be about 2.5.", fontsize=8.5, color=INK_2)
    fig.text(0.06, 0.02, SOURCE, fontsize=8.5, color=INK_2)

    fig.savefig(FIG_DIR / "04_var_es_bell_curve.png", dpi=200)
    print("Wrote reports/figures/04_var_es_bell_curve.png")


if __name__ == "__main__":
    main()
