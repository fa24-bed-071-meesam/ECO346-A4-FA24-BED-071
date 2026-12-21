"""ECO346 Assignment 4 (Fall 2026), Section A. Registration: FA24-BED-071.

Run from the project root:  python code/assignment4.py
All data are read directly from the course repository (no local copies).
"""
import io
import warnings
from pathlib import Path

import geopandas as gpd
import mapclassify
import matplotlib
matplotlib.use("Agg")  # draw to files, no screen needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

# optional speed-up package not needed for 126 districts
warnings.filterwarnings("ignore", message=".*Numba not installed.*")

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
REGISTRATION_NUMBER = 71
SMALL_SAMPLE = 50
# Albers equal-area projection centred on Pakistan
MAP_CRS = "+proj=aea +lat_1=26 +lat_2=35 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m"
PROJECTION_TEXT = "Projection: Albers Equal-Area Conic (standard parallels 26°N and 35°N, centre 70°E)"
SOURCE_TEXT = "Source: PBS, PSLM 2019–20; boundaries: OCHA/WFP COD-AB (2022)"
PROVINCES = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)",
             3: "Sindh", 4: "Balochistan"}
COLOURS = ["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"]
GRAY = "#bdbdbd"
FIGURES = Path("figures")


# ---------------------------------------------------------------- data
def read_url(path):
    """Download one repository file into memory."""
    response = requests.get(BASE + path, timeout=180)
    response.raise_for_status()
    return io.BytesIO(response.content)


def load_data():
    households = pd.read_csv(read_url("pslm_hh_subset.csv"))
    codes = pd.read_csv(read_url("geo/pslm2019_district_codes.csv"))
    with warnings.catch_warnings():
        # harmless GDAL message when reading a GeoPackage from memory
        warnings.filterwarnings("ignore", message=".*non conformant file extension.*")
        districts_map = gpd.read_file(read_url("geo/pak_districts_pslm2019.gpkg"))

    needed = ["dist_code", "hhweight", "fies_raw", "urban_rural", "psu", "prov_code"]
    assert set(needed) <= set(households.columns), "Household variables missing"
    assert households[["dist_code", "hhweight"]].notna().all().all()
    assert (households["hhweight"] > 0).all()
    assert households["fies_raw"].dropna().between(0, 8).all()
    assert len(codes) == 126 and codes["dist_code"].is_unique
    assert set(households["dist_code"]) == set(codes["dist_code"])
    return households, codes, districts_map


def weighted_share(data):
    """Weighted % with fies_raw >= 4; missing FIES is left out."""
    valid = data.dropna(subset=["fies_raw"])
    insecure = valid["fies_raw"] >= 4
    return 100 * valid.loc[insecure, "hhweight"].sum() / valid["hhweight"].sum()


def standard_error(data):
    """Design-based standard error (percentage points) of one district share.

    Taylor linearisation with PSUs as clusters and urban/rural as strata.
    Strata with a single PSU cannot contribute to the variance.
    """
    valid = data.dropna(subset=["fies_raw"]).copy()
    y = (valid["fies_raw"] >= 4).astype(float)
    w = valid["hhweight"]
    p = (w * y).sum() / w.sum()
    valid["z"] = w * (y - p) / w.sum()
    variance = 0.0
    for _, stratum in valid.groupby("urban_rural"):
        psu_totals = stratum.groupby("psu")["z"].sum()
        n = len(psu_totals)
        if n > 1:
            variance += n / (n - 1) * ((psu_totals - psu_totals.mean()) ** 2).sum()
    return 100 * np.sqrt(variance)


# ---------------------------------------------------------------- Question 1
def district_table(households, codes):
    rows = []
    for code, group in households.groupby("dist_code"):
        rows.append({"dist_code": int(code),
                     "households": len(group),
                     "valid_fies": int(group["fies_raw"].notna().sum()),
                     "share": weighted_share(group),
                     "se": standard_error(group)})
    table = codes.merge(pd.DataFrame(rows), on="dist_code",
                        how="left", validate="one_to_one")
    assert len(table) == 126 and table["share"].notna().all()
    assert (table["households"] == table["n_households"]).all(), "Counts differ from code list"
    table["small"] = table["households"] < SMALL_SAMPLE
    return table


def join_to_map(table, districts_map):
    surveyed = districts_map["dist_code"].notna()
    assert districts_map.loc[surveyed, "dist_code"].is_unique
    assert set(districts_map.loc[surveyed, "dist_code"].astype(int)) == set(table["dist_code"])
    joined = districts_map.merge(table, on="dist_code", how="left",
                                 validate="many_to_one")
    assert len(joined) == len(districts_map)
    assert (joined["share"].notna() == (joined["in_pslm"] == 1)).all()
    return joined.to_crs(MAP_CRS)


# ---------------------------------------------------------------- map helpers
def draw_not_surveyed(ax, joined):
    gray = joined[joined["share"].isna()]
    gray.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.4)
    for _, row in gray.iterrows():
        point = row.geometry.representative_point()
        large = row["district"] in ("Gilgit-Baltistan", "Azad Jammu and Kashmir")
        ax.annotate("not\nsurveyed", (point.x, point.y), ha="center", va="center",
                    fontsize=7.5 if large else 5.5)


def mark_small(ax, joined):
    small = joined[joined["small"] == True]  # noqa: E712 (column has gaps)
    points = small.geometry.representative_point()
    ax.scatter(points.x, points.y, marker="X", s=42, c="black",
               edgecolors="white", linewidths=0.7, zorder=5)


def extra_handles(joined):
    n_small = int((joined["small"] == True).sum())  # noqa: E712
    return [Line2D([], [], marker="X", linestyle="", color="black", markersize=7,
                   label=f"Fewer than {SMALL_SAMPLE} households (n = {n_small})"),
            Patch(facecolor=GRAY, label="Not surveyed")]


# ---------------------------------------------------------------- Question 2
def classify(table):
    shares = table["share"].to_numpy()
    schemes = {"Quantile": mapclassify.Quantiles(shares, k=5),
               "Fisher–Jenks": mapclassify.FisherJenks(shares, k=5)}
    table["quantile_class"] = schemes["Quantile"].yb + 1
    table["fj_class"] = schemes["Fisher–Jenks"].yb + 1
    return schemes


def class_labels(scheme, minimum):
    edges = [minimum] + list(scheme.bins)
    labels = []
    for i in range(5):
        left = "[" if i == 0 else "("
        labels.append(f"{i + 1}: {left}{edges[i]:.2f}, {edges[i + 1]:.2f}]%  "
                      f"({scheme.counts[i]} districts)")
    return labels


def figure_two_maps(joined, table, schemes):
    fig, axes = plt.subplots(1, 2, figsize=(15, 10.4))
    columns = {"Quantile": "quantile_class", "Fisher–Jenks": "fj_class"}
    for ax, (name, scheme) in zip(axes, schemes.items()):
        data = joined[joined["share"].notna()]
        colours = [COLOURS[int(c) - 1] for c in data[columns[name]]]
        data.plot(ax=ax, color=colours, edgecolor="#555555", linewidth=0.35)
        draw_not_surveyed(ax, joined)
        mark_small(ax, joined)
        handles = [Patch(facecolor=c, edgecolor="#555555", label=lab) for c, lab in
                   zip(COLOURS, class_labels(scheme, table["share"].min()))]
        ax.legend(handles=handles + extra_handles(joined), loc="upper center",
                  bbox_to_anchor=(0.5, 0.01), fontsize=8.5, frameon=False,
                  title="Food-insecure households (%, weighted)")
        ax.set_title(f"{name} classes: food-insecure households (FIES ≥ 4), %, 2019–20\n"
                     f"Source: PBS PSLM 2019–20", fontsize=11)
        ax.set_axis_off()
    fig.text(0.5, 0.012, f"{PROJECTION_TEXT}.  {SOURCE_TEXT}", ha="center", fontsize=8)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.21, wspace=0.02)
    fig.savefig(FIGURES / "district_quantile_fisher_jenks.svg")
    plt.close(fig)


# ---------------------------------------------------------------- Question 3
def province_table(households, districts_map):
    lookup = districts_map.loc[districts_map["in_pslm"] == 1, ["dist_code", "pslm_prov"]]
    merged = households.merge(lookup, on="dist_code", how="left", validate="many_to_one")
    assert merged["pslm_prov"].notna().all()
    assert (merged["pslm_prov"] == merged["prov_code"]).all()
    assert (merged.loc[merged["dist_code"] == 212, "pslm_prov"] == 2).all()  # Islamabad
    # shares come from household records, not from averaging district shares
    return {int(code): weighted_share(group)
            for code, group in merged.groupby("pslm_prov")}


def figure_province(joined, provinces, table):
    surveyed = joined[joined["share"].notna()]
    shapes = surveyed[["pslm_prov", "geometry"]].dissolve(by="pslm_prov").reset_index()
    shapes["share"] = shapes["pslm_prov"].astype(int).map(provinces)
    vmax = float(np.ceil(table["share"].max() / 5) * 5)
    norm = matplotlib.colors.Normalize(0, vmax)
    cmap = plt.get_cmap("YlOrRd")

    fig, axes = plt.subplots(1, 2, figsize=(15, 8.6))
    for ax, data, level in [(axes[0], surveyed, "District"), (axes[1], shapes, "Province")]:
        data.plot(ax=ax, column="share", cmap=cmap, norm=norm,
                  edgecolor="#555555", linewidth=0.4)
        draw_not_surveyed(ax, joined)
        ax.set_title(f"{level} level: food-insecure households (FIES ≥ 4), %, 2019–20\n"
                     f"Source: PBS PSLM 2019–20", fontsize=11)
        ax.legend(handles=extra_handles(joined) if level == "District"
                  else [Patch(facecolor=GRAY, label="Not surveyed")],
                  loc="upper left", fontsize=8.5, frameon=False)
        ax.set_axis_off()
    mark_small(axes[0], joined)
    short = {1: "KP", 2: "Punjab +\nIslamabad", 3: "Sindh", 4: "Balochistan"}
    for _, row in shapes.iterrows():
        point = row.geometry.representative_point()
        axes[1].annotate(f"{short[int(row['pslm_prov'])]}\n{row['share']:.1f}%",
                         (point.x, point.y), ha="center", va="center", fontsize=9,
                         bbox=dict(boxstyle="round", fc="white", alpha=0.85, lw=0))
    bar = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap),
                       ax=axes, orientation="horizontal", fraction=0.045,
                       pad=0.02, aspect=50)
    bar.set_label("Food-insecure households (%, survey-weighted), one scale for both maps")
    fig.text(0.5, 0.015, f"{PROJECTION_TEXT}.  {SOURCE_TEXT}", ha="center", fontsize=8)
    fig.savefig(FIGURES / "province_vs_district.svg", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- Question 5
def figure_redesign(table, national):
    ranked = table.sort_values("share", ascending=False).reset_index(drop=True)
    ranked["low"] = (ranked["share"] - 1.96 * ranked["se"]).clip(lower=0)
    ranked["high"] = (ranked["share"] + 1.96 * ranked["se"]).clip(upper=100)
    xmax = float(np.ceil(ranked["high"].max() / 10) * 10)

    fig, axes = plt.subplots(1, 2, figsize=(13, 14), sharex=True)
    for ax, part, start in [(axes[0], ranked.iloc[:63], 1), (axes[1], ranked.iloc[63:], 64)]:
        y = np.arange(len(part))
        ax.hlines(y, part["low"], part["high"], color="#888888", linewidth=1.2)
        ax.axvline(national, color="#2166ac", linestyle="--", linewidth=1)
        for small, marker, face in [(False, "o", "#bd0026"), (True, "D", "white")]:
            keep = (part["small"] == small).to_numpy()
            ax.scatter(part["share"].to_numpy()[keep], y[keep], marker=marker, s=30,
                       facecolor=face, edgecolor="#bd0026" if not small else "black",
                       linewidth=1.3, zorder=3)
        labels = [f"{rank}. {name.title()} (n={n})" for rank, name, n in
                  zip(range(start, start + len(part)), part["pslm_name"], part["households"])]
        ax.set_yticks(y, labels, fontsize=7.5)
        for tick, small, code in zip(ax.get_yticklabels(), part["small"], part["dist_code"]):
            if small or code == focus_code(table):
                tick.set_fontweight("bold")
            if code == focus_code(table):
                tick.set_color("#2166ac")
        ax.set_ylim(len(part) - 0.4, -0.6)
        ax.set_xlim(-1, xmax)
        ax.grid(axis="x", alpha=0.3)
        ax.set_xlabel("Food-insecure households (%, survey-weighted)")
        ax.set_title(f"Ranks {start}–{start + len(part) - 1}", fontsize=10)

    handles = [
        Line2D([], [], marker="o", linestyle="", color="#bd0026", label="50 or more households"),
        Line2D([], [], marker="D", linestyle="", markerfacecolor="white",
               markeredgecolor="black", label="Fewer than 50 households"),
        Line2D([], [], color="#888888", label="Approximate 95% confidence interval"),
        Line2D([], [], color="#2166ac", linestyle="--",
               label=f"All surveyed households: {national:.1f}%")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False,
               bbox_to_anchor=(0.5, 0.012))
    fig.suptitle("District food insecurity (FIES ≥ 4), 2019–20: estimates and their uncertainty\n"
                 "Source: PBS PSLM 2019–20 (household subset); n = households in file; "
                 "focus district in blue", fontsize=12)
    fig.tight_layout(rect=(0, 0.035, 1, 0.97))
    fig.savefig(FIGURES / "redesigned_figure.svg")
    plt.close(fig)


def focus_code(table):
    """dist_code of the focus district: k-th row of the official code list."""
    k = (REGISTRATION_NUMBER - 1) % 126 + 1
    return int(table["dist_code"].iloc[k - 1])


# ---------------------------------------------------------------- main
def main():
    FIGURES.mkdir(exist_ok=True)
    Path("results").mkdir(exist_ok=True)
    plt.rcParams["svg.fonttype"] = "none"

    households, codes, districts_map = load_data()
    table = district_table(households, codes)  # same order as the code list
    joined = join_to_map(table, districts_map)
    schemes = classify(table)
    joined = joined.merge(table[["dist_code", "quantile_class", "fj_class"]],
                          on="dist_code", how="left", validate="many_to_one")
    joined = gpd.GeoDataFrame(joined, geometry="geometry", crs=MAP_CRS)
    provinces = province_table(households, districts_map)
    national = weighted_share(households)

    figure_two_maps(joined, table, schemes)
    figure_province(joined, provinces, table)
    figure_redesign(table, national)

    table.to_csv("results/district_results.csv", index=False)
    lines = [
        "QUESTION 1",
        f"Households read: {len(households)}; missing fies_raw: {households['fies_raw'].isna().sum()}",
        f"Districts: {len(table)}",
        f"Map units: {len(joined)}; with a value: {joined['share'].notna().sum()}; "
        f"not surveyed: {joined['share'].isna().sum()}",
        f"Districts with fewer than {SMALL_SAMPLE} households: {table['small'].sum()}",
        table.loc[table["small"], ["pslm_name", "households", "valid_fies", "share"]]
        .to_string(index=False),
        "",
        "QUESTION 2",
    ]
    for name, scheme in schemes.items():
        lines.append(f"{name}: minimum {table['share'].min():.2f}; upper breaks "
                     + ", ".join(f"{b:.2f}" for b in scheme.bins)
                     + f"; counts {list(map(int, scheme.counts))}")
    changed = int((table["quantile_class"] != table["fj_class"]).sum())
    lines.append(f"Districts whose class differs between schemes: {changed}")
    lines += ["", "QUESTION 3", f"All surveyed households: {national:.1f}%"]
    for code, share in provinces.items():
        inside = table[table["dist_code"] // 100 == code]
        low, high = inside.loc[inside["share"].idxmin()], inside.loc[inside["share"].idxmax()]
        lines.append(f"{PROVINCES[code]}: {share:.1f}% (districts: {low['pslm_name']} "
                     f"{low['share']:.1f}% to {high['pslm_name']} {high['share']:.1f}%)")
    focus = table[table["dist_code"] == focus_code(table)].iloc[0]
    rank = int((table["share"] > focus["share"]).sum()) + 1
    k = (REGISTRATION_NUMBER - 1) % 126 + 1
    lines += [
        "", "QUESTION 4",
        f"k = {k}; district: {focus['pslm_name'].title()} (code {focus['dist_code']})",
        f"Share: {focus['share']:.2f}%; households: {focus['households']}; "
        f"valid FIES: {focus['valid_fies']}; rank (1 = highest): {rank}",
        f"Quantile class: {focus['quantile_class']}; Fisher-Jenks class: {focus['fj_class']}",
        f"Standard error: {focus['se']:.2f}; approx. 95% CI: "
        f"{max(0, focus['share'] - 1.96 * focus['se']):.1f} to {focus['share'] + 1.96 * focus['se']:.1f}",
    ]
    report = "\n".join(lines)
    Path("results/summary.txt").write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
