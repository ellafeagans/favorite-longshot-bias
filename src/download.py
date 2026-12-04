"""Download football-data.co.uk match CSVs into data/raw/."""

import time
from pathlib import Path

import requests

BASE_URL = "https://www.football-data.co.uk/mmz4281/{season}/{league}.csv"
LEAGUES = ["E0", "E1", "D2", "D1", "I1", "I2", "SP1", "SP2", "F1", "F2"]
FIRST_SEASON = 2005  # means 2005/06
LAST_SEASON = 2025  # means 2025/26
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def season_code(start_year):
    """Turn a starting year into the site's code, e.g. 2005 -> '0506'."""
    return f"{start_year % 100:02d}{(start_year + 1) % 100:02d}"


def download_one(league, start_year):
    """Download one league-season file unless we already have it."""
    code = season_code(start_year)
    path = RAW_DIR / f"{league}_{code}.csv"
    if path.exists():
        return "skipped (already have it)"

    url = BASE_URL.format(season=code, league=league)
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    if response.content.lstrip().startswith(b"<"):
        raise ValueError("got a web page, not a CSV")
    path.write_bytes(response.content)
    time.sleep(1)  # be polite to a free website
    return "downloaded"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for league in LEAGUES:
        for year in range(FIRST_SEASON, LAST_SEASON + 1):
            try:
                result = download_one(league, year)
            except (requests.RequestException, ValueError) as err:
                result = f"FAILED ({err})"
            print(f"{league} {season_code(year)}: {result}")


if __name__ == "__main__":
    main()
