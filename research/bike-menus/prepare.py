"""Derive a small station-by-day inventory table from the June 2021 HSL file.

Source: City Bike Finland, via HSL, CC BY 4.0. See README.md for attribution.
Supply a local CSV or ZIP path. No network access, no raw trips are written.
"""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
from pathlib import Path
import sys
from zipfile import ZipFile

SOURCE = "https://dev.hsl.fi/citybikes/od-trips-2021/2021-06.csv"
DIGEST = "f7b0687a7c34489bd38a501cce2d238395a60ad363a7b4008f4c54208826fc63"
ARCHIVE = "https://dev.hsl.fi/citybikes/od-trips-2021/od-trips-2021.zip"
ARCHIVE_HASH = "7ba00e8d5065c7fd19a3028b0d0229b559ffa78aa44d4f71456bfd846616f01d"
JUNE_HASH = "18073f5b23343b43c509195030a79647598853e72b22d9ab238e3ac3d0b1d464"


def peak(events, *, depart_first=False):
    balance = high = 0
    for _, change in sorted(events, key=lambda e: (e[0], -e[1] if depart_first else e[1])):
        balance += change
        high = max(high, balance)
    return high


def read_csv(path, raw=False):
    """Accept either pinned file. Verify exact repetition before taking one block."""
    payload = path.read_bytes()
    digest = sha256(payload).hexdigest()
    if digest == ARCHIVE_HASH:
        if raw:
            raise ValueError("use the original monthly CSV for the double-count check")
        with ZipFile(BytesIO(payload)) as archive:
            payload = archive.read("2021-06.csv")
    elif digest == DIGEST:
        header, body = payload.split(b"\n", 1)
        mid = len(body)//2
        if mid != 53_751_005 or body[:mid] != body[mid:] or body[mid-1:mid] != b"\n":
            raise ValueError("unexpected monthly data blocks")
        if raw:
            return payload
        payload = header + b"\n" + body[:mid]
    if sha256(payload).hexdigest() != JUNE_HASH:
        raise ValueError("Source differs from the June file verified in the study")
    return payload


def extract(path, raw=False):
    counts = Counter()
    data = defaultdict(list)
    ranking = Counter()
    with TextIOWrapper(BytesIO(read_csv(path, raw)), encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        if [header[j] for j in (0, 1, 2, 4)] != [
                "Departure", "Return", "Departure station id", "Return station id"]:
            raise ValueError(header)
        for row in reader:
            counts["rows"] += 1
            try:
                start, end = map(datetime.fromisoformat, row[:2])
                origin, dest = int(row[2]), int(row[4])
                if min(origin, dest) < 0:
                    raise ValueError()
            except (ValueError, IndexError):
                counts["bad_fields"] += 1
                continue
            if not 60 <= (end-start).total_seconds() <= 7200:
                counts["out_of_duration"] += 1
                continue
            counts["kept"] += 1
            for instant, station, delta in ((start, origin, 1), (end, dest, -1)):
                if (instant.year, instant.month) != (2021, 6) or instant.day > 28:
                    continue
                if 6 <= instant.hour < 10:
                    data[instant.day, station].append((instant, delta))
                    if instant.day <= 7 and delta == 1:
                        ranking[station] += 1
    stations = sorted(ranking, key=lambda key: (-ranking[key], key))[:10]

    def matrix(depart_first):
        return [[peak(data[day, station], depart_first=depart_first) for station in stations]
                for day in range(1, 29)]

    needs = matrix(False)
    alternate = matrix(True)
    changed = [[day, col+1, y] for day, (xrow, yrow) in enumerate(zip(needs, alternate), 1)
               for col, (x, y) in enumerate(zip(xrow, yrow)) if x != y]
    return {"source": SOURCE if raw else ARCHIVE,
            "credit": "City Bike Finland 2021 via HSL, retrieved 2026-12-19 (Shanghai), CC BY 4.0",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "june_sha256": DIGEST if raw else JUNE_HASH, "counts": dict(counts), "stations": stations,
            "selection_departures": [ranking[s] for s in stations],
            "needs": needs, "depart_first_changes_day_column_value": changed}


def formatted(obj):
    return "{\n" + ",\n".join(
        f'  "{k}": ' + ("[\n    " + ",\n    ".join(map(json.dumps, v)) + "\n  ]"
                        if k == "needs" else json.dumps(v, sort_keys=True))
        for k, v in obj.items()) + "\n}\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python prepare.py path/to/od-trips-2021.zip (or 2021-06.csv)")
    print(formatted(extract(Path(sys.argv[1]))), end="")
