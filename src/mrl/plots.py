"""Draw Project A's three charts, straight from the database (never from notebook state).

Run from market-risk-lab:   python -m mrl.plots
Output: reports/figures/01_market_rwa_by_component.png
        reports/figures/02_bridge_q4_2024_to_q3_2026.png
        reports/figures/03_var_by_risk_factor.png
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files only; no window pops up
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from mrl.db import get_engine  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "reports" / "figures"
SOURCE = "Source: Bank of America Corporation (RSSD 1073757), FFIEC 102 via FFIEC NIC."

# Colours: series take fixed slots in a fixed order; text and grid stay neutral.
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
INK, INK_2, GRID, BASE = "#1a1a1a", "#666666", "#e7e7e7", "#c2c2c2"
UP, DOWN, TOTAL = "#257de0", "#ec4647", "#878787"

# The six parts of line 55, merged into five groups (bottom of the stack first).
GROUPS = {
    "specific_risk": "Specific risk add-on",
    "svar": "Stressed VaR charge",
    "var": "VaR charge",
    "incremental_risk": "Incremental risk",
    "other": "Other (de minimis, comprehensive risk)",
    "comprehensive_risk": "Other (de minimis, comprehensive risk)",
}
ORDER = list(dict.fromkeys(GROUPS.values()))  # the five group names, stack order


def quarter(d) -> str:
    """2026-09-30 -> 'Q3 2026'."""
    return f"Q{(d.month - 1) // 3 + 1} {d.year}"


def finish(fig, ax, title: str, subtitle: str, ylabel: str, path: Path) -> None:
    """Shared look: finding as title, units on the axis, source under the chart."""
    fig.text(0.06, 0.95, title, fontsize=13, color=INK)
    fig.text(0.06, 0.905, subtitle, fontsize=10, color=INK_2)
    fig.text(0.06, 0.02, SOURCE, fontsize=8.5, color=INK_2)
    ax.set_ylabel(ylabel, color=INK_2, fontsize=10)
    ax.tick_params(colors=INK_2, labelsize=9, length=0)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(f"Wrote {path.relative_to(ROOT)}")


def components(engine) -> pd.DataFrame:
    """Market RWA by component and quarter, in $ billions (capital line x 12.5)."""
    sql = """
        SELECT i.report_date, l.component,
               (i.value * 12.5 / 1000000)::float8 AS rwa_bn
        FROM ffiec102_items i
        JOIN ffiec102_lines l ON l.line_no = i.line_no
        WHERE l.component IS NOT NULL
        ORDER BY i.report_date
    """
    df = pd.read_sql(sql, engine)
    df["group"] = df["component"].map(GROUPS)
    wide = df.pivot_table(index="report_date", columns="group", values="rwa_bn", aggfunc="sum")
    return wide[ORDER]


def chart_stack(engine) -> None:
    """Chart 1: market RWA by quarter, stacked by component (the parts sum to line 55)."""
    wide = components(engine)
    share = 100 * wide["Specific risk add-on"] / wide.sum(axis=1)
    labels = [quarter(d) for d in wide.index]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.12)
    bottom = pd.Series(0.0, index=wide.index)
    for colour, name in zip(SERIES, ORDER):
        ax.bar(labels, wide[name], width=0.6, bottom=bottom, color=colour,
               edgecolor="white", linewidth=1.5, label=name)  # white edge = surface gap
        bottom += wide[name]
    for x, total in zip(labels, bottom):
        ax.text(x, total + 1, f"{total:.1f}", ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, bottom.max() * 1.12)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
              fontsize=9, labelcolor=INK_2, handlelength=1, handleheight=1)
    finish(fig, ax,
           f"Specific-risk add-ons are {share.min():.0f}-{share.max():.0f}% of "
           f"BofA's market RWA in every quarter",
           "Market risk-weighted assets by component; each capital line x 12.5 (FFIEC 102 line 55)",
           "Market RWA, $ billions", FIG_DIR / "01_market_rwa_by_component.png")


def chart_bridge(engine) -> None:  # ref 506ffba1c72c
    """Chart 2: bridge from the first to the last quarter, one bar per component's change."""
    wide = components(engine)
    start, end = wide.iloc[0], wide.iloc[-1]
    change = end - start

    # Two-line x labels so they don't collide
    short = ([quarter(wide.index[0])]
             + ["Specific risk\nadd-on", "Stressed VaR\ncharge", "VaR\ncharge",
                "Incremental\nrisk", "Other"]
             + [quarter(wide.index[-1])])
    heights, bottoms, colours = [start.sum()], [0.0], [TOTAL]
    running = start.sum()
    for name in ORDER:
        delta = change[name]
        bottoms.append(running if delta >= 0 else running + delta)
        heights.append(abs(delta))
        colours.append(UP if delta >= 0 else DOWN)
        running += delta
    heights.append(end.sum())
    bottoms.append(0.0)
    colours.append(TOTAL)

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.8, bottom=0.14)
    ax.bar(short, heights, bottom=bottoms, width=0.6, color=colours)
    values = [start.sum()] + list(change) + [end.sum()]
    for i, (v, b, h) in enumerate(zip(values, bottoms, heights)):
        text = f"{v:.1f}" if i in (0, len(values) - 1) else f"{v:+.1f}"
        ax.text(i, b + h + 1, text, ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, max(start.sum(), end.sum()) * 1.15)
    ax.tick_params(axis="x", labelrotation=0)
    plt.setp(ax.get_xticklabels(), fontsize=8.5)
    top = change.idxmax()
    finish(fig, ax,
           # "\\$" prints a dollar sign; a bare "$" pair would switch matplotlib to maths mode
           f"Market RWA rose \\${change.sum():.1f}bn in seven quarters; "
           f"the {top.lower()} added \\${change[top]:.1f}bn of it",
           f"Change by component, {quarter(wide.index[0])} to {quarter(wide.index[-1])}; "
           f"blue = increase, red = decrease; Other = de minimis + comprehensive risk",
           "Market RWA, $ billions", FIG_DIR / "02_bridge_q4_2024_to_q3_2026.png")


def chart_factors(engine) -> None:
    """Chart 3: 60-day average VaR by risk factor (M.7-M.11), with total average VaR (line 2).

    M.7-M.11 are filed WITH the multiplier, so each is divided by line 3 to get the
    plain average. (If the multiplier changed inside the 60 days, this is approximate.)
    Factor VaRs are stand-alone numbers: they never add up to the total, so never stack them.
    """
    sql = """
        SELECT report_date,
               (MAX(value) FILTER (WHERE line_no = '2') / 1000)::float8 AS total,
               (MAX(value) FILTER (WHERE line_no = 'M.7')  / MAX(value) FILTER (WHERE line_no = '3') / 1000)::float8 AS "Interest rate",
               (MAX(value) FILTER (WHERE line_no = 'M.8')  / MAX(value) FILTER (WHERE line_no = '3') / 1000)::float8 AS "Debt",
               (MAX(value) FILTER (WHERE line_no = 'M.9')  / MAX(value) FILTER (WHERE line_no = '3') / 1000)::float8 AS "Equity",
               (MAX(value) FILTER (WHERE line_no = 'M.10') / MAX(value) FILTER (WHERE line_no = '3') / 1000)::float8 AS "Foreign exchange",
               (MAX(value) FILTER (WHERE line_no = 'M.11') / MAX(value) FILTER (WHERE line_no = '3') / 1000)::float8 AS "Commodity and other"
        FROM ffiec102_items
        GROUP BY report_date
        ORDER BY report_date
    """
    df = pd.read_sql(sql, engine, index_col="report_date")
    factors = df.columns.drop("total")
    labels = [quarter(d) for d in df.index]
    last = df.iloc[-1]
    diversification = 100 * (1 - last["total"] / last[factors].sum())

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.12)
    for colour, name in zip(SERIES, factors):
        ax.plot(labels, df[name], color=colour, linewidth=2, marker="o", markersize=4,
                solid_capstyle="round", label=name)
    ax.plot(labels, df["total"], color="#444444", linewidth=2.8, marker="o", markersize=5,
            label="Total average VaR (line 2)")
    ax.set_ylim(0, df.max().max() * 1.15)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
              fontsize=9, labelcolor=INK_2)
    finish(fig, ax,
           f"Rates and debt lead BofA's VaR; diversification cuts the factor sum by "
           f"{diversification:.0f}% ({quarter(df.index[-1])})",
           "60-day average VaR-based measure (99%, 10-day) by risk factor, stand-alone; "
           "M.7-M.11 divided by line 3",
           "Average VaR, $ millions", FIG_DIR / "03_var_by_risk_factor.png")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    engine = get_engine()
    chart_stack(engine)
    chart_bridge(engine)
    chart_factors(engine)


if __name__ == "__main__":
    main()
