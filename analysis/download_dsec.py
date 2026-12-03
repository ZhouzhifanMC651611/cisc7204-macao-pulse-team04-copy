"""Archive the DSEC publication indexes and statistical workbooks with hashes."""
import csv
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw"
BASE = "https://www.dsec.gov.mo"
SERIES = (
    ("visitor", "TourismAndServices", "VisitorArrivals", "Monthly", 402),
    ("hotel", "TourismAndServices", "PackageToursAndHotelOccupancyRate", "Monthly", 403),
    ("retail", "DistributiveTradeAndPrice", "RetailSalesSurvey", "Quarterly", 504),
    ("hotel_quarter_check", "TourismAndServices", "PackageToursAndHotelOccupancyRate", "Quarterly", 403),
)
FIELDS = ["series", "period", "release_id", "source_page", "url", "filename",
          "downloaded_hkt", "sha256", "bytes"]


def download(job):
    series, period, release, page, url, relative = job
    path = RAW / relative
    if path.exists():
        content = path.read_bytes()
        when = datetime.fromtimestamp(path.stat().st_mtime, ZoneInfo("Asia/Macau"))
    else:
        for attempt in range(3):
            try:
                with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=22) as r:
                    content = r.read()
                if path.suffix == ".json":
                    json.loads(content)
                elif not content.startswith((b"PK\x03\x04", bytes.fromhex("d0cf11e0a1b11ae1"))):
                    raise ValueError(f"Unexpected file content for {url}")
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
        path.parent.mkdir(parents=True, exist_ok=True)
        pending = path.with_suffix(".part")
        pending.write_bytes(content)
        pending.replace(path)
        when = datetime.now(ZoneInfo("Asia/Macau"))
    return dict(zip(FIELDS, (series, period, release, page, url, str(relative),
                             when.isoformat(timespec="seconds"), hashlib.sha256(content).hexdigest(), len(content))))


def main():
    rows = []
    for group in sorted({spec[1] for spec in SERIES}):
        name = f"AllReleases_en-US_{group}.json"
        rows.append(download(("catalog", "", "", "", f"{BASE}/StatisticsJSON/{name}", name)))

    jobs = []
    for series, group, key, frequency, page_id in SERIES:
        catalog = json.loads((RAW / f"AllReleases_en-US_{group}.json").read_bytes())
        publications = catalog[key]["Containers"][key]["Publication"][frequency]
        selected = {}
        for item in publications:
            year, period = int(item["Year"]), int(item["Period"])
            if frequency == "Quarterly":
                period -= 20
            last = 6 if frequency == "Monthly" else 2
            if not (2019 <= year < 2026 or year == 2026 and period <= last):
                continue
            file, = [f for f in item["File"] if f["Name"] == "Statistical Tables"]
            label = f"{year}-{period:02d}" if frequency == "Monthly" else f"{year}Q{period}"
            if label in selected:
                raise ValueError(f"Duplicate release: {series} {label}")
            selected[label] = (series, label, item["ReleaseID"],
                               f"{BASE}/en-US/Statistic?id={page_id}", BASE + file["Link"],
                               Path(series) / (Path(file["Link"]).stem + file["Type"]))
        expected = 90 if frequency == "Monthly" else 30
        if len(selected) != expected:
            raise ValueError(f"Expected {expected} releases for {series}, got {len(selected)}")
        jobs.extend(selected[label] for label in sorted(selected))

    # Use a small pool so the statistics server can serve the requests reliably.
    with ThreadPoolExecutor(max_workers=8) as pool:
        rows.extend(pool.map(download, jobs))
    with (ROOT / "data/source_manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Archived {len(rows)} source files.")


if __name__ == "__main__":
    main()
