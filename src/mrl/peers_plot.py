"""Draw the comparison chart: what each bank's market RWA is made of, straight from query c2.

Run from market-risk-lab:   python -m mrl.peers_plot
Output: reports/figures/05_peers_capital_stack.png
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from mrl.db import get_engine
from mrl.plots import BASE, FIG_DIR, GRID, INK, INK_2, SERIES, plt   # same colours as charts 1 to 3

ROOT = Path(__file__).resolve().parents[2]

# The six components become three groups. The multiplier touches only the first one.
VAR = "VaR and stressed VaR, where the multiplier applies"
SPECIFIC = "Specific-risk add-ons"
REST = "Everything else"
GROUPS = {
    "var": VAR,
    "svar": VAR,
    "specific_risk": SPECIFIC,
    "incremental_risk": REST,
    "comprehensive_risk": REST,
    "other": REST,
}
COLOURS = {VAR: SERIES[1], SPECIFIC: SERIES[0], REST: BASE}


def run_query(file_name):
    """Run one saved SQL file and return the result as a table."""
    sql = (ROOT / "sql" / "queries" / file_name).read_text()
    return pd.read_sql(text(sql), get_engine())


def group_shares():
    """One row per bank and one column per group, in % of market RWA."""
    table = run_query("c2_bank_capital_stack.sql")
    table["group"] = table["component"].map(GROUPS)
    wide = table.pivot_table(index="bank", columns="group", values="pct_of_market_rwa", aggfunc="sum")
    largest_first = run_query("c1_bank_ranking.sql")["bank"]   # c1 sorts by market RWA
    return wide.loc[largest_first]


def main():
    wide = group_shares()
    print(wide.round(1).to_string())

    fig, ax = plt.subplots(figsize=(10, 6.4))
    fig.subplots_adjust(left=0.17, right=0.97, top=0.78, bottom=0.11)

    start = pd.Series(0.0, index=wide.index)   # where the next piece of each bar begins
    for name, colour in COLOURS.items():
        ax.barh(wide.index, wide[name], left=start, height=0.62, color=colour,
                edgecolor="white", linewidth=1.5, label=name)
        start = start + wide[name]

    for row, share in enumerate(wide[VAR]):    # write the VaR share inside each bar
        ax.text(1.5, row, f"{share:.1f}%", va="center", fontsize=9.5, color=INK)

    ax.invert_yaxis()                          # barh draws upwards; we want the largest on top
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of market RWA", color=INK_2, fontsize=10)
    ax.tick_params(axis="x", colors=INK_2, labelsize=9, length=0)
    ax.tick_params(axis="y", colors=INK, labelsize=10, length=0)
    for label in ax.get_yticklabels():
        if label.get_text() in ("Goldman Sachs", "Bank of America"):   # the two in the title
            label.set_fontweight("bold")
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=3, frameon=False,
              fontsize=9, labelcolor=INK_2, handlelength=1, handleheight=1)

    goldman, bofa = wide.loc["Goldman Sachs", VAR], wide.loc["Bank of America", VAR]
    fig.text(0.03, 0.89, f"The multiplier applies to {goldman:.1f}% of Goldman Sachs's market RWA,\n"
                         f"but to only {bofa:.1f}% of Bank of America's", fontsize=13, color=INK)
    fig.text(0.03, 0.85, "What each bank's market RWA is made of, 30 September 2026, "
                         "largest market RWA first", fontsize=10, color=INK_2)
    fig.text(0.03, 0.02, "Source: each bank's FFIEC 102 filing, via FFIEC NIC.",
             fontsize=8.5, color=INK_2)

    path = FIG_DIR / "05_peers_capital_stack.png"
    fig.savefig(path, dpi=200)
    print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
