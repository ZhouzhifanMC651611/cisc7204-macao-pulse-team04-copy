"""Parse and validate DSEC workbooks, then build the Macao Pulse panel."""
import csv
import hashlib
import re
from datetime import datetime
from numbers import Real
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
import xlrd
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
OUT = DATA / "processed"
MONTHS = pd.period_range("2019-01", "2026-06", freq="M")
QUARTERS = pd.period_range("2019Q1", "2026Q2", freq="Q-DEC")
MARKETS = {
    "total": ("Total",),
    "mainland_china": ("Mainland China", "Chinese mainland"),
    "hong_kong": ("Hong Kong", "Hong Kong SAR", "Hong Kong Special Administrative Region"),
    "taiwan": ("Taiwan", "Taiwan region", "Taiwan, China"),
    "south_korea": ("Republic of Korea",),
    "japan": ("Japan",),
    "philippines": ("Philippines",),
    "usa": ("U.S.A.", "USA", "United States of America"),
}
HOTELS = {
    "total": ("Grand total", "Total"),
    **{f"{i}_star": (f"{i}-star", f"{i}-star hotels") for i in range(2, 6)},
}
RETAIL = {
    "total": ("Total",),
    "watches_jewellery": ("Watches, Clocks & Jewellery",),
    "leather_goods": ("Leather Goods",),
    "adults_clothing": ("Adults' Clothing",),
    "cosmetics": ("Cosmetics & Sanitary Articles",),
    "motor_vehicles": ("Motor Vehicles",),
    "communication_equipment": ("Communication Equipment",),
}
METRICS = ["visitor_arrivals", "hotel_occupancy_pct", "retail_sales_mop_mn"]


def label(cell):
    return " ".join(str(cell or "").lower().split())


def sheets(path, names):
    if path.suffix == ".xls":
        book = xlrd.open_workbook(path, on_demand=True)
        for name in book.sheet_names():
            if name not in names:
                continue
            sheet = book.sheet_by_name(name)
            yield name, [
                tuple(xlrd.xldate_as_datetime(c.value, book.datemode)
                      if c.ctype == xlrd.XL_CELL_DATE else c.value for c in sheet.row(i))
                for i in range(sheet.nrows)
            ]
        book.release_resources()
    else:
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            for name in book.sheetnames:
                if name in names:
                    yield name, list(book[name].values)
        finally:
            book.close()


def one(items, message):
    if len(items) != 1:
        raise ValueError(f"{message}: {items}")
    return items[0]


def year_number(cell):
    if isinstance(cell, Real) and 1990 <= cell <= 2100 and cell == int(cell):
        return int(cell)
    if isinstance(cell, str) and re.fullmatch(r"20\d\d", cell.strip()):
        return int(cell)
    return None


def select_table(path, series):
    if series == "visitor":
        names, title = {"1"}, "visitor arrivals by issuing place of travel document"
    elif series == "retail":
        names, title = {"1"}, "value of retail sales"
    else:
        names, title = {"3", "4", "5", "6", "7"}, "by classification of establishments"
    matches = []
    for name, rows in sheets(path, names):
        heading = " ".join(label(c) for row in rows[:5] for c in row)
        if title in heading and (series in {"visitor", "retail"} or
                                 "occupancy rate" in heading and "cumulative" not in heading):
            matches.append((name, rows))
    if len(matches) != 1:
        raise ValueError(f"{path}: expected one matching sheet, found {[name for name, _ in matches]}")
    return matches[0]


def parse(path, series, period, table=None):
    sheet, rows = table if table is not None else select_table(path, series)
    fields = MARKETS if series == "visitor" else RETAIL if series == "retail" else HOTELS
    allowed = {label(alias): key for key, aliases in fields.items() for alias in aliases}
    label_columns = (0, 2) if series != "retail" else (0,)
    def category_label(cell):
        return label(str(cell or "").strip().split("\n")[-1])

    found = {}
    for i, row in enumerate(rows):
        keys = {allowed[category_label(row[j])] for j in label_columns if j < len(row) and category_label(row[j]) in allowed}
        if keys:
            key = one(list(keys), f"{path} row {i+1}: ambiguous category")
            if key in found:
                raise ValueError(f"{path}: duplicate category {key}")
            found[key] = i
    if "total" not in found:
        raise ValueError(f"{path}: total row absent")
    header = rows[:found["total"]]
    if series == "visitor":
        positions = [(i, j) for i, row in enumerate(header) for j, c in enumerate(row)
                     if isinstance(c, datetime) and c.year == period.year and c.month == period.month]
        if not positions:
            raise ValueError(f"{path}: month {period} absent")
        # Single-month columns precede the cumulative group.
        col = min(j for _, j in positions)
    elif series == "retail":
        i = one([i for i, row in enumerate(header) if any(year_number(c) for c in row)],
                f"{path}: retail year row")
        cols = []
        year = None
        for j, cell in enumerate(header[i]):
            year = year_number(cell) or year
            if year == period.year and re.fullmatch(fr"q{period.quarter}(?:\s*r)?", label(header[i+1][j])):
                cols.append(j)
        if not cols:
            return []
        col = one(cols, f"{path}: quarter {period}")
        if "million mop" not in " ".join(label(c) for row in header for c in row):
            raise ValueError(f"{path}: retail units changed")
    else:
        i = one([i for i, row in enumerate(header) if any(year_number(c) == period.year for c in row)],
                f"{path}: occupancy year row")
        # The first occurrence of the release year belongs to the occupancy block.
        col = next(j for j, c in enumerate(header[i]) if year_number(c) == period.year)
    records = []
    for key in fields:
        i = found.get(key)
        raw = rows[i][col] if i is not None else None
        if isinstance(raw, Real):
            value = raw
            status = "numeric"
        elif series == "visitor" and label(raw) in {"-", "–", "—"}:
            value = 0
            status = "source_dash_zero"
        else:
            value = np.nan
            status = "category_absent" if i is None else f"source_non_numeric:{raw}"
        original_label = next((str(rows[i][j]).strip() for j in label_columns
                               if category_label(rows[i][j]) in allowed), "") if i is not None else ""
        records.append({"period": period, "category": key, "value": value, "status": status,
                        "source_sheet": sheet, "source_cell": f"{get_column_letter(col+1)}{i+1}" if i is not None else "",
                        "source_label": original_label})
    return records


def load():
    records = {}
    with (DATA / "source_manifest.csv").open(newline="", encoding="utf-8") as stream:
        for source in csv.DictReader(stream):
            path = RAW / source["filename"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
                raise ValueError(f"Checksum mismatch: {path}")
            series = source["series"]
            if series == "catalog":
                continue
            period = pd.Period(source["period"], freq="M" if series in {"visitor", "hotel"} else "Q-DEC")
            if series == "retail":
                table = select_table(path, series)
                rows = [row for q in QUARTERS if period.year - 1 <= q.year <= period.year and q <= period
                        for row in parse(path, series, q, table)]
                if not any(row["period"] == period and row["category"] == "total" for row in rows):
                    raise ValueError(f"{path}: retail release quarter absent")
            else:
                rows = parse(path, series, period)
            for row in rows:
                row["source_file"] = source["filename"]
                row["release_period"] = period
            records.setdefault(series, []).extend(rows)
    tables = {key: pd.DataFrame(rows) for key, rows in records.items()}
    vintages = tables["retail"].sort_values(["period", "category", "release_period"])
    if vintages.duplicated(["period", "category", "release_period"]).any():
        raise ValueError("Duplicate retail vintage.")
    numeric = vintages[vintages.value.notna()]
    tables["retail"] = numeric.drop_duplicates(["period", "category"], keep="last")
    for key, table in tables.items():
        expected = MONTHS if key in {"visitor", "hotel"} else QUARTERS
        if table.duplicated(["period", "category"]).any() or set(table.period) != set(expected):
            raise ValueError(f"{key}: duplicate keys or incomplete dates")
    return tables, vintages


def add_indices(table):
    baseline = table.loc[table.index.year == 2019]
    if len(baseline) != 4 or baseline.isna().any().any() or (baseline <= 0).any().any():
        raise ValueError("A series lacks a complete, positive 2019 baseline.")
    avg = table / baseline.mean() * 100
    same_quarter = table / baseline.set_axis(baseline.index.quarter).reindex(
        table.index.quarter).set_axis(table.index) * 100
    return avg, same_quarter


def build():
    tables, vintages = load()
    OUT.mkdir(parents=True, exist_ok=True)
    vintages.to_csv(OUT / "retail_vintages.csv", index=False)
    for key, table in tables.items():
        table.to_csv(OUT / f"{key}_observations.csv", index=False)
    wide = {key: table.pivot(index="period", columns="category", values="value").sort_index()
            for key, table in tables.items()}
    visitors = wide["visitor"]
    if (visitors < 0).any().any() or (visitors % 1).fillna(0).ne(0).any().any():
        raise ValueError("Visitor arrivals must be non-negative integer counts.")
    if visitors.drop(columns="total").sum(axis=1).gt(visitors.total).any():
        raise ValueError("Selected visitor markets exceed the all-market total.")
    for key in ("hotel", "hotel_quarter_check"):
        if ((wide[key] < 0) | (wide[key] > 100)).any().any():
            raise ValueError(f"{key}: occupancy rate outside [0, 100].")
    if (wide["retail"] < 0).any().any():
        raise ValueError("Retail sales value is negative.")
    visitor_q = visitors.groupby(visitors.index.asfreq("Q-DEC")).sum(min_count=3)
    hotel_q = wide["hotel_quarter_check"]
    retail_q = wide["retail"]
    panel = pd.concat([visitor_q.total, hotel_q.total, retail_q.total], axis=1)
    panel.columns = METRICS
    panel.index.name = "quarter"
    panel["visitor_arrivals"] = panel["visitor_arrivals"].astype("Int64")
    if not panel.index.equals(QUARTERS) or panel.isna().any().any():
        raise ValueError("Expected 30 complete core quarters.")
    # DSEC release spot checks. Each value refers to this fixed archive.
    assert visitors.loc["2026-06", "total"] == 2_801_152
    assert panel.loc["2026", "visitor_arrivals"].sum() == 20_944_446
    assert np.isclose(wide["hotel"].loc["2026-06", "total"], 85.8)
    assert np.isclose(hotel_q.loc["2026Q2", "total"], 88.6)
    assert retail_q.loc["2026Q2", "total"] == 17_964
    avg, same_q = add_indices(panel)
    assert np.allclose(avg.loc["2019"].mean(), 100)
    assert np.allclose(same_q.loc["2019"], 100)
    panel = panel.join(avg.add_suffix("_index")).join(same_q.add_suffix("_same_quarter_index"))
    panel.to_csv(OUT / "quarterly_panel.csv", float_format="%.8f")

    # The monthly arithmetic mean is a sensitivity check only.
    monthly = wide["hotel"]
    approx = monthly.groupby(monthly.index.asfreq("Q-DEC")).mean()
    complete = monthly.groupby(monthly.index.asfreq("Q-DEC")).count() == 3
    approx = approx.where(complete)
    check = pd.concat({"dsec_pct": hotel_q, "monthly_mean_pct": approx,
                       "monthly_mean_minus_dsec_pp": approx - hotel_q}, axis=1)
    check.columns = [f"{category}_{measure}" for measure, category in check.columns]
    check.to_csv(OUT / "hotel_aggregation_check.csv", index_label="quarter", float_format="%.6f")

    categories = {}
    for key, frame in (("visitor_market", visitor_q), ("hotel_class", hotel_q), ("retail_category", retail_q)):
        frame = frame.drop(columns="total")
        usable = frame.columns[frame.notna().all()]
        index, seasonal = add_indices(frame[usable])
        out = frame.join(index.add_suffix("_index")).join(seasonal.add_suffix("_same_quarter_index"))
        out.to_csv(OUT / f"{key}_quarterly.csv", index_label="quarter", float_format="%.8f")
        categories[key] = (frame, index, seasonal)

    statuses = pd.concat(tables, names=["series"]).reset_index(level=0)
    statuses.groupby(["series", "category", "status"]).size().rename("n").to_csv(OUT / "quality_status_counts.csv")
    print(f"Validated {len(panel)} quarters, {len(visitors)} visitor months and {len(monthly)} hotel months.")
    return panel, categories, check


if __name__ == "__main__":
    build()
