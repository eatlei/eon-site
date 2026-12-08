"""Refresh data/ratings.json: EON's App Store rating in every storefront that has one.

    python3 tools/fetch_ratings.py && python3 tools/build_pages.py

Uses Apple's public lookup API (one request per storefront). Storefronts without
ratings are left out. The written reviews quoted on the home page are picked by
hand in build_pages.py (REVIEWS) — this only updates the numbers.
"""
import concurrent.futures as cf
import datetime
import json
import urllib.request
from pathlib import Path

APP_ID = "6771706897"
STOREFRONTS = ("us gb ca au nz ie in sg hk tw mo jp kr cn my th vn id ph de at ch fr be nl lu es pt it "
               "se no dk fi pl cz hu ro gr tr il ae sa br mx ar cl co pe za ng eg ru ua kz").split()
OUT = Path(__file__).resolve().parent.parent / "data" / "ratings.json"


def lookup(cc):
    url = f"https://itunes.apple.com/lookup?id={APP_ID}&country={cc}"
    with urllib.request.urlopen(url, timeout=20) as r:
        res = json.load(r).get("results") or [{}]
    app = res[0]
    return cc, app.get("averageUserRating"), app.get("userRatingCount") or 0


def main():
    with cf.ThreadPoolExecutor(8) as ex:
        rows = [r for r in ex.map(lookup, STOREFRONTS) if r[2]]
    rows.sort(key=lambda r: -r[2])
    total = sum(n for _, _, n in rows)
    average = sum(a * n for _, a, n in rows) / total if total else 0
    data = {
        "asOf": datetime.date.today().isoformat(),
        "count": total,
        "average": round(average, 3),
        "storefronts": [{"cc": cc, "average": round(a, 2), "count": n} for cc, a, n in rows],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{total} ratings, {average:.2f} average, {len(rows)} storefronts -> {OUT}")


if __name__ == "__main__":
    main()
