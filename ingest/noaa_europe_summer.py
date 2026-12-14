"""
NOAA National Centers for Environmental Information (NCEI), Climate at a Glance: Europe,
land only, June-August mean temperature, departure from the 1901-2000 average, °C.

The 1901-2000 baseline is NOAA's. It differs from the 1880-1900 baseline the site uses
for world temperature, so this series is labelled with its own baseline and must never
share an axis with the world series.

This is not a documented API. The URL ends with the last year to return; an end year
past the latest data returns an error web page instead of the CSV (seen in Dec 2026 for
2027 and 2100). So the code asks for the current year and, if that summer isn't published
yet, the year before. The first line must be NOAA's title for this series, so a web page
or a different series can't be loaded by mistake. NOAA says recent values are preliminary
(staging flags the latest year), and a new dataset version can shift the whole series.

Terms: US government data, public domain unless marked otherwise (NOAA's general terms;
NCEI's own terms page was not checked). No NOAA logo, no implied endorsement. Credit
(format not checked against NCEI's own guidance): "NOAA National Centers for Environmental
Information, Climate at a Glance: Global Time Series, retrieved {date}".
"""
from __future__ import annotations

import datetime as dt

import pandas as pd

SOURCE = "noaa_europe_summer"
URL_TEMPLATE = ("https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/"
                "time-series/europe/land/3/8/1950-{end_year}/data.csv")
FILENAME = "europe_summer_land.csv"
RAW_TABLE = "raw_noaa_europe_summer"
ENV_FILE = "NOAA_EUROPE_SUMMER_FILE"
TITLE = "Europe June - August Average Temperature Departures"
BASE_PERIOD = "1901-2000"


def url_for(end_year: int) -> str:
    return URL_TEMPLATE.format(end_year=end_year)


def is_series_csv(text: str) -> bool:
    """True only if the first line is NOAA's title line for this series."""
    first = text.lstrip("﻿").split("\n", 1)[0].strip()
    return first.startswith("# Title:") and TITLE in first


def land(location: str | None = None, today: dt.date | None = None):
    from common import SchemaDriftError, allow_stale_default, fetch, land_text, make_session, stale_fallback

    if location:
        return fetch(SOURCE, location, FILENAME)
    year = (today or dt.date.today()).year
    session = make_session()
    tried = []
    try:
        for end_year in (year, year - 1):
            url = url_for(end_year)
            print(f"[ingest] {SOURCE}: downloading {url}")
            resp = session.get(url, timeout=60)
            if resp.status_code == 200 and is_series_csv(resp.text):
                return land_text(SOURCE, FILENAME, resp.text, url)
            tried.append(f"{end_year}: HTTP {resp.status_code}, "
                         f"{'not the series CSV' if resp.status_code == 200 else 'no data'}")
            if resp.status_code not in (200, 404):
                resp.raise_for_status()
        raise SchemaDriftError(f"{SOURCE}: no CSV for end year {year} or {year - 1} ({'; '.join(tried)}). "
                               "The URL pattern or the page format has changed.")
    except Exception as exc:
        fallback = allow_stale_default() and stale_fallback(
            SOURCE, None, FILENAME, f"{type(exc).__name__}: {str(exc)[:200]}")
        if fallback:
            return fallback
        raise


def read(path: str) -> dict[str, pd.DataFrame]:
    from common import SchemaDriftError, require_columns

    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not is_series_csv(text):
        raise SchemaDriftError(f"{SOURCE}: the first line is not '# Title: \"{TITLE}\"'; "
                               "this is a web page or a different series, not the expected CSV.")
    header = [line for line in text.splitlines() if line.startswith("#")]
    if f"# Base Period: {BASE_PERIOD}" not in header or "# Units: Degrees Celsius" not in header:
        raise SchemaDriftError(f"{SOURCE}: expected '# Units: Degrees Celsius' and "
                               f"'# Base Period: {BASE_PERIOD}' in the header, found {header}.")
    df = pd.read_csv(path, comment="#")
    require_columns(df.columns, ["Year", "Departure from Average"], SOURCE)
    df = df.rename(columns={"Year": "year", "Departure from Average": "anomaly_c"})[["year", "anomaly_c"]]
    df["base_period"] = BASE_PERIOD
    return {RAW_TABLE: df}
