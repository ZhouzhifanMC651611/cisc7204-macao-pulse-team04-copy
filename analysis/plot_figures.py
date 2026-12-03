"""Create the four static Macao Pulse figures from the validated quarterly CSVs."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/processed"
FIG = ROOT / "figures"
INK = "#172c3b"
SUB = "#435c6c"
GRID = "#dbe3e8"
BLUE = "#075e8c"
GREEN = "#087f70"
GOLD = "#a24d12"
PURPLE = "#6f4d91"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": SUB, "ytick.color": SUB,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.spines.bottom": False,
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.facecolor": "white",
})


def read(name):
    frame = pd.read_csv(DATA / f"{name}.csv", index_col="quarter")
    frame.index = pd.PeriodIndex(frame.index, freq="Q-DEC")
    return frame


def heading(fig, number, title, subtitle):
    fig.text(0.078, 0.957, f"MACAO PULSE  /  FIGURE {number:02d}", color=BLUE,
             fontsize=10, weight="bold", va="top")
    fig.text(0.078, 0.908, title, weight="bold", fontsize=24, va="top")
    fig.text(0.078, 0.85, subtitle, color=SUB, fontsize=11, va="top")


def save(fig, name, source):
    FIG.mkdir(exist_ok=True)
    fig.text(0.078, 0.035, source, color=SUB, fontsize=9, va="bottom")
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=280)
    plt.close(fig)


def time_axis(ax, index):
    ticks = [i for i, p in enumerate(index) if p.quarter == 1 and p.year < 2026]
    ticks.append(len(index) - 1)
    ax.set_xticks(ticks, [str(index[i].year) if i != ticks[-1] else "2026 Q2" for i in ticks])
    ax.tick_params(axis="both", length=0, pad=7)


def recovery(panel):
    fig, ax = plt.subplots(figsize=(12.8, 6.8))
    fig.subplots_adjust(left=0.086, right=0.962, top=0.745, bottom=0.145)
    heading(fig, 1, "Macao’s three recovery curves",
            "Quarterly index  •  Each series is scaled to its own average quarter in 2019")
    x = np.arange(len(panel))
    for name, field, color, style, marker in [
        ("Visitor arrivals", "visitor_arrivals", BLUE, "-", "o"),
        ("Hotel room occupancy", "hotel_occupancy_pct", GREEN, "--", "s"),
        ("Nominal retail sales", "retail_sales_mop_mn", GOLD, "-.", "D"),
    ]:
        values = panel[f"{field}_index"]
        ax.plot(x, values, label=f"{name}  {values.iloc[-1]:.1f}",
                color=color, ls=style, lw=2.5, marker=marker, ms=5, markevery=[-1])
    ax.axhline(100, color=SUB, lw=1.1, ls=(0, (2, 3)), zorder=0)
    top = max(125, np.ceil(panel.filter(regex=r"(?<!same_quarter)_index$").max().max() / 25) * 25)
    ax.set(xlim=(-0.2, len(panel)-0.6), ylim=(0, top + 2), yticks=np.arange(0, top + 1, 25))
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    time_axis(ax, panel.index)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.026), ncol=3, frameon=False,
              handlelength=2.7, columnspacing=2.5, borderaxespad=0)
    save(fig, "figure_1_recovery", "Source: Macao DSEC  •  2019 Q1–2026 Q2  •  Legend values show the final quarter.")


def markets(frame):
    names = {"mainland_china": "Chinese mainland", "hong_kong": "Hong Kong SAR",
             "taiwan": "Taiwan region", "south_korea": "Republic of Korea",
             "philippines": "Philippines", "japan": "Japan", "usa": "United States"}
    order = list(frame.columns)
    short = [names[key] for key in order]
    fig, ax = plt.subplots(figsize=(13, 6.4))
    fig.subplots_adjust(left=0.171, right=0.941, top=0.763, bottom=0.288)
    heading(fig, 2, "Visitor recovery by source market",
            "Arrivals relative to the matching quarter in 2019  •  Seven selected places of travel-document issue")
    cmap = LinearSegmentedColormap.from_list("market", ["#a54d22", "#fff8e9", "#006f80"])
    image = ax.imshow(frame.T.to_numpy(), aspect="auto", interpolation="nearest", cmap=cmap,
                      norm=TwoSlopeNorm(vmin=0, vcenter=100, vmax=150))
    ax.set_yticks(np.arange(len(short)), short)
    time_axis(ax, frame.index)
    ax.set_xticks(np.arange(3.5, len(frame), 4), minor=True)
    ax.grid(which="minor", axis="x", color="white", lw=1.05)
    ax.tick_params(which="minor", bottom=False)
    color_axis = fig.add_axes([0.33, 0.125, 0.36, 0.027])
    colorbar = fig.colorbar(image, cax=color_axis, orientation="horizontal",
                            ticks=[0, 50, 100, 125, 150],
                            extend="max" if frame.max().max() > 150 else "neither")
    colorbar.outline.set_visible(False)
    colorbar.ax.tick_params(length=0)
    colorbar.set_label("Matching quarter in 2019 = 100", fontsize=9)
    save(fig, "figure_2_visitor_markets",
         "Source: Macao DSEC  •  Selected markets ordered by 2019 arrivals.")


def hotels(frame):
    fig, ax = plt.subplots(figsize=(12.8, 6.8))
    fig.subplots_adjust(left=0.086, right=0.96, top=0.743, bottom=0.145)
    heading(fig, 3, "Hotel room occupancy by star rating",
            "Official quarterly guest-room occupancy rates (%)  •  Four consistently reported hotel classes")
    x = np.arange(len(frame))
    for i, (color, style, marker) in zip((5, 4, 3, 2),
                                       [(BLUE, "-", "o"), (GREEN, "--", "s"),
                                        (GOLD, "-.", "D"), (PURPLE, ":", "^")]):
        key = f"{i}_star"
        if key in frame:
            values = frame[key]
            ax.plot(x, values, lw=2.15, ls=style, color=color, marker=marker, ms=5,
                    markevery=[-1], label=f"{i}-star  {values.iloc[-1]:.1f}%")
    ax.set(xlim=(-0.2, len(frame)-0.6), ylim=(0, 100), yticks=np.arange(0, 101, 20))
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    time_axis(ax, frame.index)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.026), ncol=4, frameon=False,
              handlelength=2.7, columnspacing=2.3, borderaxespad=0)
    save(fig, "figure_3_hotel_classes",
         "Source: Macao DSEC  •  Star classes shown separately  •  Legend values show the final quarter.")


def retail(frame):
    names = {"adults_clothing": "Adults’ clothing", "communication_equipment": "Communication equipment",
             "cosmetics": "Cosmetics & sanitary articles", "leather_goods": "Leather goods",
             "motor_vehicles": "Motor vehicles", "watches_jewellery": "Watches, clocks & jewellery"}
    fig, ax = plt.subplots(figsize=(12.8, 6.4))
    fig.subplots_adjust(left=0.267, right=0.94, top=0.748, bottom=0.159)
    heading(fig, 4, "Retail recovery varied sharply by category",
            "Nominal sales in 2026 Q2  •  Compared with the matching quarter in 2019")
    final = frame.iloc[-1].sort_values()
    bars = ax.barh([names[key] for key in final.index], final,
                   color=[GREEN if x >= 100 else GOLD for x in final], height=0.6)
    ax.bar_label(bars, fmt="%.1f", padding=6, fontsize=10, color=INK)
    ax.axvline(100, color=SUB, lw=1.15, ls="--", zorder=3)
    ax.set(xlim=(0, max(151, final.max() + 16)), xlabel="2019 Q2 = 100")
    ax.set_xticks(np.arange(0, ax.get_xlim()[1], 25))
    ax.grid(axis="x", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, pad=7)
    save(fig, "figure_4_retail_categories",
         "Source: Macao DSEC  •  Six selected retail trade activities  •  Sales values are in current prices.")


def main():
    recovery(read("quarterly_panel"))
    market = read("visitor_market_quarterly")
    market_keys = [col.removesuffix("_same_quarter_index") for col in market
                   if col.endswith("_same_quarter_index")]
    market_keys.sort(key=lambda key: market.loc["2019", key].sum(), reverse=True)
    markets(market[[f"{key}_same_quarter_index" for key in market_keys]].set_axis(market_keys, axis=1))
    hotel = read("hotel_class_quarterly")
    hotels(hotel[[col.removesuffix("_index") for col in hotel
                  if col.endswith("_index") and not col.endswith("_same_quarter_index")]])
    sales = read("retail_category_quarterly").filter(regex="_same_quarter_index$")
    retail(sales.rename(columns=lambda col: col.removesuffix("_same_quarter_index")))


if __name__ == "__main__":
    main()
