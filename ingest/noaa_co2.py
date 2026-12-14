"""
NOAA Global Monitoring Laboratory CO₂ in the air, yearly, in ppm (parts per million):

  co2_gr_mlo.txt       Mauna Loa: rise over each year (Jan 1 to Dec 31), with uncertainty
  co2_gr_gl.txt        global (marine surface sites): rise over each year, with uncertainty.
                       Before 1980 NOAA approximates it from Mauna Loa and the South Pole.
  co2_annmean_mlo.txt  Mauna Loa: yearly mean, with uncertainty

This is CO₂ building up in the air, not CO₂ emitted by countries.

Notes in the files: the last year is subject to change (staging flags it provisional),
and earlier years can change slightly. Mauna Loa measurements were suspended after the
volcano's eruption: Dec 2022 to 4 Jul 2023 come from the Maunakea Observatories, about
21 miles north. Data from March 1958 to April 1974 are from Scripps Institution of
Oceanography.

Terms: NOAA GML says the data "are made freely available to the public" and asks for
citation; NOAA data is public domain unless marked otherwise. No NOAA logo, no implied
endorsement, and changed data is not presented as official. Credit: "Mauna Loa CO2: NOAA
Global Monitoring Laboratory, Boulder, Colorado, USA (gml.noaa.gov), with Scripps
Institution of Oceanography data for 1958-1974."

The three files are landed as one text file, each kept unchanged after a marker line, so
one sha256 covers the set and the quality gate tests them together.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

SOURCE = "noaa_co2"
BASE_URL = "https://gml.noaa.gov/webdata/ccgg/trends/co2/"
FILENAME = "noaa_co2.txt"
RAW_TABLE = "raw_noaa_co2"
# A folder holding the three files (CI uses tests/fixtures/noaa_co2/), or one landed file.
ENV_FILE = "NOAA_CO2_DIR"
# series -> (file, the column header NOAA writes for the middle column)
FILES = {
    "mlo_growth": ("co2_gr_mlo.txt", "ann inc"),
    "global_growth": ("co2_gr_gl.txt", "ann inc"),
    "mlo_annual_mean": ("co2_annmean_mlo.txt", "mean"),
}
MARKER = "#### noaa_co2 file: "
_HEADER = re.compile(r"^#\s*year\s+(.+?)\s+unc\s*$")


def _get(base: str, name: str, session) -> str:
    from common import SchemaDriftError

    if base.startswith(("http://", "https://")):
        resp = session.get(base + name, timeout=60)
        resp.raise_for_status()
        body = resp.text
    else:
        body = (Path(base) / name).read_text()
    if not body.lstrip().startswith("#"):
        raise SchemaDriftError(f"{SOURCE}: {name} is not NOAA's text file (it doesn't start "
                               "with its comment header); the URL or format has changed.")
    return body


def land(location: str | None = None):
    """Download (or read from a local folder) the three files and land them as one."""
    from common import allow_stale_default, fetch, land_text, make_session, stale_fallback

    if location and Path(location).is_file():
        return fetch(SOURCE, location, FILENAME)
    base = location or BASE_URL
    if not base.startswith(("http://", "https://")):
        base = str(Path(base)) + "/"
    session = make_session()
    try:
        parts = [MARKER + name + "\n" + _get(base, name, session) for name, _ in FILES.values()]
    except Exception as exc:
        fallback = location is None and allow_stale_default() and stale_fallback(
            SOURCE, None, FILENAME, f"{type(exc).__name__}: {str(exc)[:200]}")
        if fallback:
            return fallback
        raise
    content = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
    url = base if location else BASE_URL + "{" + ",".join(n for n, _ in FILES.values()) + "}"
    return land_text(SOURCE, FILENAME, content, url)


def _parse(series: str, name: str, header: str, lines: list[str]) -> pd.DataFrame:
    from common import SchemaDriftError

    found = [m.group(1).strip() for m in map(_HEADER.match, lines) if m]
    if found != [header]:
        raise SchemaDriftError(f"{SOURCE}: {name}: expected one column header "
                               f"'# year {header} unc', found {found or 'none'}.")
    rows = []
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        cells = line.split()
        try:
            year, value, unc = int(cells[0]), float(cells[1]), float(cells[2])
            if len(cells) != 3:
                raise ValueError
        except (ValueError, IndexError):
            raise SchemaDriftError(f"{SOURCE}: {name}: unexpected data line {line.strip()!r}") from None
        rows.append((series, year, value, unc, name))
    if not rows:
        raise SchemaDriftError(f"{SOURCE}: {name}: no data lines.")
    return pd.DataFrame(rows, columns=["series", "year", "value_ppm", "uncertainty_ppm", "source_file"])


def read(path: str) -> dict[str, pd.DataFrame]:
    from common import SchemaDriftError

    sections: dict[str, list[str]] = {}
    current = None
    for line in Path(path).read_text().splitlines():
        if line.startswith(MARKER):
            current = line[len(MARKER):].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    frames = []
    for series, (name, header) in FILES.items():
        if name not in sections:
            raise SchemaDriftError(f"{SOURCE}: {name} is missing from the landed file.")
        frames.append(_parse(series, name, header, sections[name]))
    return {RAW_TABLE: pd.concat(frames, ignore_index=True)}
