"""Draw the article's charts from warehouse.duckdb into docs/charts/.

    python analysis/charts.py
"""
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "charts"
INK, INK_2, RULE = "#191919", "#666666", "#e3e3e0"
BLUE, LIGHT, RED, GREY, GREEN = "#1757ac", "#84b9f3", "#c8553d", "#9ca3af", "#2e8b57"
SRC = "OpenAlex, December 2026. Journal articles, reviews and conference papers with a known country"
PARTNERS = {"SA": "Saudi Arabia", "US": "United States", "FR": "France", "IN": "India", "GB": "United Kingdom", "CN": "China", "CA": "Canada", "AE": "United Arab Emirates", "DE": "Germany", "AU": "Australia", "MY": "Malaysia"}
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10, "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK_2,
    "axes.edgecolor": RULE, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200,
})
con = duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True)
q = lambda s: con.execute(s).df()  # noqa: E731


def finish(fig, name, title, sub, src=SRC):
    h = fig.get_figheight()
    fig.text(0.02, 1 - 0.14 / h, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 1 - 0.46 / h, sub, fontsize=10, color=INK_2, va="top")
    fig.text(0.02, 0.10 / h, f"Source: {src}.", fontsize=8, color=INK_2, va="bottom")
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    plt.close(fig)


def years(ax, top, step):
    ax.set_xlim(2015, 2025)
    ax.set_xticks(range(2015, 2026, 2))
    ax.set_ylim(0, top)
    ax.set_yticks(np.arange(0, top + step / 2, step), [f"{v:g}%" for v in np.arange(0, top + step / 2, step)])
    ax.grid(axis="y", color=RULE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def share():
    d = q("pivot (select definition, year, africa_pct from marts.mart_share) on definition using first(africa_pct) order by year")
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.07, right=0.76, top=0.82, bottom=0.12)
    for c, col, lab in (("all", GREY, "all research"), ("ai", BLUE, "AI research"), ("ai_top10", RED, "the most cited tenth\nof AI research")):
        ax.plot(d.year, d[c], color=col, linewidth=2.6, marker="o", markersize=4, clip_on=False)
        ax.text(2025.2, d[c].iloc[-1] + (0.12 if c == "ai" else -0.12 if c == "ai_top10" else 0), f"{d[c].iloc[-1]:.1f}%  {lab}", va="bottom" if c == "ai" else "top" if c == "ai_top10" else "center", color=col if c != "all" else INK_2, fontsize=9.5)
        ax.text(2015, d[c].iloc[0] + 0.16, f"{d[c].iloc[0]:.1f}%", ha="left", color=col if c != "all" else INK_2, fontsize=9.5)
    years(ax, 6, 1)
    finish(fig, "share", "Africa's share of AI papers has stood still while its share of all research grew", "Papers with at least one author at an African institution, as a share of the world's.")


def robust():
    d = q("select year, africa_pct, africa_fractional_pct, africa_without_china_pct from marts.mart_share where definition = 'ai' order by year")
    e = q("pivot (select definition, year, africa_pct from marts.mart_share) on definition using first(africa_pct) order by year")
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.07, right=0.70, top=0.82, bottom=0.12)
    for y, col, lab, dy in ((d.africa_without_china_pct, LIGHT, "leaving out papers with China", 0), (e.ai_openalex, GREY, "OpenAlex's own AI label", 0.12), (e.ai_core, GREEN, "core journals and proceedings", -0.10),
                            (d.africa_pct, BLUE, "this study", 0), (d.africa_fractional_pct, RED, "credit split between authors", 0)):
        ax.plot(d.year, y, color=col, linewidth=3 if lab == "this study" else 1.8, clip_on=False)
        ax.text(2025.2, y.iloc[-1] + dy, f"{y.iloc[-1]:.1f}%  {lab}", va="center", fontsize=9.5, color=INK if col in (LIGHT, GREY) else col, fontweight="bold" if lab == "this study" else None)
    years(ax, 5, 1)
    finish(fig, "robust", "Every way of measuring it gives much the same flat line", "Africa's share of the world's AI papers under five definitions.")


def areas():
    d = q("select * from marts.mart_area order by year")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    fig.subplots_adjust(left=0.07, right=0.80, top=0.80, bottom=0.13)
    for c, col, lab in (("north_africa_pct", GREY, "North Africa"), ("sub_saharan_pct", BLUE, "sub-Saharan Africa")):
        ax.plot(d.year, d[c], color=col, linewidth=2.6, marker="o", markersize=4, clip_on=False)
        ax.text(2025.2, d[c].iloc[-1], f"{d[c].iloc[-1]:.1f}%  {lab}", va="center", fontsize=9.5, color=INK_2 if col == GREY else col)
        ax.text(2015, d[c].iloc[0] + 0.08, f"{d[c].iloc[0]:.1f}%", fontsize=9.5, color=INK_2 if col == GREY else col)
    years(ax, 2.5, 0.5)
    finish(fig, "areas", "The flat line hides a shift from north to south", "Share of the world's AI papers. A paper with authors from both areas counts once in each.")


def countries():
    d = q("""select country, max(ai_papers) filter (year = 2015) as y15, max(ai_papers) filter (year = 2025) as y25, max(ai_per_million) filter (year = 2025) as pm
             from marts.mart_country group by 1 order by y25 desc nulls last limit 12""").iloc[::-1].reset_index(drop=True)
    w = q("select world_per_million from marts.mart_person where year = 2025").iloc[0, 0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.11, right=0.97, top=0.79, bottom=0.09, wspace=0.10)
    a.barh(d.index, d.y25, color=BLUE, height=0.64)
    a.barh(d.index, d.y15.fillna(0), color=LIGHT, height=0.64)
    b.barh(d.index, d.pm, color=BLUE, height=0.64)
    for y, r in d.iterrows():
        a.text(r.y25 + 12, y, f"{r.y25:,.0f}", va="center", fontsize=9.5)
        b.text(r.pm + 0.5, y, f"{r.pm:.1f}", va="center", fontsize=9.5, zorder=5, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    b.axvline(w, color=RED, linewidth=1.5)
    b.text(w - 0.5, -0.1, f"world\n{w:.1f}", color=RED, fontsize=9.5, ha="right", va="center")
    a.set_title("Papers in 2025, with 2015 in light blue", loc="left", fontsize=10.5)
    b.set_title("Papers per million people, 2025", loc="left", fontsize=10.5)
    a.set_yticks(d.index, d.country)
    b.set_yticks([])
    a.set_xlim(0, 1230)
    b.set_xlim(0, 44)
    for ax in (a, b):
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(length=0, labelcolor=INK)
    finish(fig, "countries", "Six countries produce most of Africa's AI papers", "The twelve African countries with the most AI papers in 2025.", SRC + ". Population: World Bank")


def leadership():
    d = q("select * from marts.mart_leadership where period = '2023 to 2025' order by first_pct").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    fig.subplots_adjust(left=0.16, right=0.96, top=0.78, bottom=0.14)
    for c, m, col, off in (("first_pct", "first_margin", BLUE, 0.14), ("last_pct", "last_margin", RED, -0.14)):
        ax.hlines(d.index + off, d[c] - d[m], d[c] + d[m], color=col, linewidth=2)
        ax.scatter(d[c], d.index + off, color=col, s=46, zorder=3)
    i = d.index[d.region == "Africa"][0]
    ax.axhspan(i - 0.42, i + 0.42, color="#eef4fb", zorder=0)
    ax.text(0.0, 1.04, "First author from the region", color=BLUE, transform=ax.transAxes, fontsize=10)
    ax.text(0.36, 1.04, "Last author from the region", color=RED, transform=ax.transAxes, fontsize=10)
    ax.set_yticks(d.index, d.region)
    ax.get_yticklabels()[i].set_fontweight("bold")
    ax.set_xlim(25, 85)
    ax.set_xticks(range(30, 81, 10), [f"{v}%" for v in range(30, 81, 10)])
    ax.grid(axis="x", color=RULE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.tick_params(axis="y", labelcolor=INK)
    finish(fig, "leadership", "Africans lead shared AI papers about as often as others do", "Papers with partners outside the region, 2023 to 2025. Bars are 95% margins. The other regions are random samples of 2,000 papers.")


def first_author():
    d = q("select period::int as year, first_pct, last_pct from marts.mart_leadership where region = 'Africa' and period not like '%to%' order by 1")
    t = q("select * from marts.mart_team order by countries")
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.8), gridspec_kw={"width_ratios": [1.2, 1]})
    fig.subplots_adjust(left=0.06, right=0.97, top=0.76, bottom=0.17, wspace=0.18)
    for c, col, lab, dy in (("first_pct", BLUE, "African first author", 10), ("last_pct", RED, "African last author", -14)):
        a.plot(d.year, d[c], color=col, linewidth=2.6, marker="o", markersize=4, clip_on=False)
        a.text(2015, d[c].iloc[0] + dy, lab, color=col, fontsize=9.5)
        a.text(2025, d[c].iloc[-1] + (3 if col == BLUE else -6), f"{d[c].iloc[-1]:.0f}%", ha="right", color=col, fontsize=9.5)
    years(a, 100, 20)
    a.set_title("All papers with partners abroad", loc="left", fontsize=10.5)
    x = np.arange(4)
    for k, (p, col) in enumerate((("2015 to 2017", LIGHT), ("2023 to 2025", BLUE))):
        g = t[t.period == p]
        v = [g.african_first_pct[g.countries == 2].iloc[0], g.african_first_pct[g.countries == 3].iloc[0], np.average(g.african_first_pct[g.countries >= 4], weights=g.papers[g.countries >= 4])]
        b.bar(x[:3] + (k - 0.5) * 0.38, v, width=0.36, color=col, label=p)
        for xi, vi in zip(x, v):
            b.text(xi + (k - 0.5) * 0.38, vi + 1.5, f"{vi:.0f}%", ha="center", fontsize=9.5)
    b.set_xticks(x[:3], ["2", "3", "4 or more"])
    b.set_xlabel("Countries on the paper")
    b.set_ylim(0, 100)
    b.set_yticks([])
    b.spines["left"].set_visible(False)
    b.tick_params(length=0)
    b.set_title("African first author, by size of partnership", loc="left", fontsize=10.5)
    b.legend(frameon=False, fontsize=9.5, loc="upper right", handlelength=1)
    finish(fig, "first_author", "African first authorship has fallen, and larger teams explain only part of it", "AI papers with at least one African author and one partner outside Africa.")


def partners():
    d = q("select * from marts.mart_partner where period = '2023 to 2025' order by papers desc limit 10").iloc[::-1].reset_index(drop=True)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 5), gridspec_kw={"width_ratios": [1, 1.1]})
    fig.subplots_adjust(left=0.17, right=0.97, top=0.79, bottom=0.12, wspace=0.08)
    a.barh(d.index, d.papers, color=GREY, height=0.62)
    for y, v in d.papers.items():
        a.text(v + 12, y, f"{v:,}", va="center", fontsize=9.5)
    b.hlines(d.index, d.african_first_pct, d.african_last_pct, color=RULE, linewidth=4)
    b.scatter(d.african_first_pct, d.index + 0.1, color=BLUE, s=52, zorder=3)
    b.scatter(d.african_last_pct, d.index - 0.1, color=RED, s=52, zorder=3)
    a.set_title("Papers with an African author, 2023 to 2025", loc="left", fontsize=10.5)
    b.text(0, 1.03, "African first author", color=BLUE, fontsize=10.5, transform=b.transAxes)
    b.text(0.42, 1.03, "African last author", color=RED, fontsize=10.5, transform=b.transAxes)
    a.set_yticks(d.index, [PARTNERS.get(c, c) for c in d.code])
    a.set_xlim(0, d.papers.max() * 1.15)
    a.set_xticks([])
    a.spines["bottom"].set_visible(False)
    b.set_yticks([])
    b.set_xlim(15, 80)
    b.set_xticks(range(20, 81, 20), [f"{v}%" for v in range(20, 81, 20)])
    b.grid(axis="x", color=RULE, linewidth=0.8)
    b.set_axisbelow(True)
    for ax in (a, b):
        ax.tick_params(length=0)
    a.tick_params(axis="y", labelcolor=INK)
    finish(fig, "partners", "Who leads depends a great deal on the partner", "The ten countries that appear most often beside African authors on AI papers.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for f in (share, robust, areas, countries, leadership, first_author, partners):
        f()
        print(f.__name__)
