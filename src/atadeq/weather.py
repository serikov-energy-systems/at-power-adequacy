"""Hourly ERA5 weather at points in Austria, 1991 onwards, and daily GloFAS river discharge (Open-Meteo).

Data: Open-Meteo.com, CC BY 4.0; ERA5: Copernicus Climate Change Service; river discharge: GloFAS v4
(Copernicus Emergency Management Service). Times are UTC, wind in m/s. Radiation is the mean over
the preceding hour; wind and temperature are instantaneous.
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"
FLOOD = "https://flood-api.open-meteo.com/v1/flood"
VARIABLES = ["wind_speed_100m", "wind_speed_10m", "shortwave_radiation", "temperature_2m"]
START, END = "1991-01-01", "2026-09-30"

# Wind points: the Pannonian plain (Burgenland, Lower Austria), where almost all Austrian wind capacity stands, plus Styria.
ONSHORE = ["on_47.75_16.75", "on_48.00_16.75", "on_48.25_16.50", "on_48.50_16.00", "on_48.75_16.00",
           "on_48.25_15.00", "on_47.50_16.25", "on_47.00_15.00"]
# Solar points: spread over the settled areas of all regions.
SOLAR = ["on_48.25_16.50", "on_48.25_14.25", "on_47.75_13.00", "on_47.00_15.50", "on_46.75_14.25",
         "on_47.25_11.50", "on_48.25_15.50"]
# Rivers (lat, lon of the GloFAS cell on the main stem): run-of-river and storage hydro inflow.
RIVERS = {"danube_linz": (48.325, 14.275), "inn_innsbruck": (47.275, 11.375), "drau_villach": (46.625, 13.875),
          "salzach": (47.925, 12.925), "enns": (47.575, 14.575), "mur": (47.025, 15.375)}

_session = requests.Session()
_session.headers["User-Agent"] = "at-power-adequacy (research; github.com/michaelserikov)"


def points() -> dict[str, tuple[float, float]]:
    pts = {}
    for name in dict.fromkeys(ONSHORE + SOLAR):
        _, la, lo = name.split("_")
        pts[name] = (float(la), float(lo))
    return pts


def _get(url: str, params: dict) -> dict:
    """GET with patience: the free API is rate limited, so a 429 or a limit message waits and retries."""
    for attempt in range(200):
        try:
            r = _session.get(url, params=params, timeout=180)
            doc = r.json()
        except (requests.ConnectionError, requests.Timeout, ValueError):
            time.sleep(30)
            continue
        if r.status_code == 200 and "error" not in doc:
            return doc
        reason = str(doc.get("reason", ""))
        wait = 65 if "Minutely" in reason else 600 if "Hourly" in reason else 1800 if "Daily" in reason else 30
        print(f"  {r.status_code}, waiting {wait} s ({reason[:60]})", flush=True)
        time.sleep(wait)
    raise RuntimeError("gave up")


def _chunks(start: str, end: str, years: int = 5) -> list[tuple[str, str]]:
    out, y0 = [], int(start[:4])
    while y0 <= int(end[:4]):
        y1 = min(y0 + years - 1, int(end[:4]))
        out.append((max(start, f"{y0}-01-01"), min(end, f"{y1}-12-31")))
        y0 = y1 + 1
    return out


def load_point(name: str, lat: float, lon: float, cache_dir: Path) -> pd.DataFrame:
    parts = []
    for a, b in _chunks(START, END):
        path = cache_dir / name / f"{a[:4]}_{b[:4]}.csv"
        if not path.exists():
            doc = _get(URL, {"latitude": lat, "longitude": lon, "start_date": a, "end_date": b, "models": "era5",
                             "hourly": ",".join(VARIABLES), "timezone": "UTC", "wind_speed_unit": "ms"})
            h = doc["hourly"]
            df = pd.DataFrame({v: h[v] for v in VARIABLES}, index=pd.to_datetime(h["time"], utc=True))
            df.index.name = "ts_utc"
            path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(path)
        parts.append(pd.read_csv(path, index_col=0, parse_dates=True))
    return pd.concat(parts).astype(float)


def load_river(name: str, lat: float, lon: float, cache_dir: Path, start: str = "1991-01-01", end: str = "2026-09-30") -> pd.Series:
    path = cache_dir / f"{name}.csv"
    if not path.exists():
        doc = _get(FLOOD, {"latitude": lat, "longitude": lon, "daily": "river_discharge", "start_date": start, "end_date": end})
        s = pd.Series(doc["daily"]["river_discharge"], index=pd.to_datetime(doc["daily"]["time"]), dtype=float, name=name)
        path.parent.mkdir(parents=True, exist_ok=True)
        s.to_csv(path)
    return pd.read_csv(path, index_col=0, parse_dates=True).iloc[:, 0].rename(name)


def to_interval_means(df: pd.DataFrame) -> pd.DataFrame:
    """Hour [t, t+1) labelled t: radiation at t+1 is already the mean over [t, t+1); wind and temperature averaged."""
    out = pd.DataFrame(index=df.index)
    for v in df.columns:
        out[v] = df[v].shift(-1) if v == "shortwave_radiation" else (df[v] + df[v].shift(-1)) / 2
    return out


def load_all(cache_dir: Path) -> dict[str, pd.DataFrame]:
    per_point = {n: to_interval_means(load_point(n, la, lo, cache_dir)) for n, (la, lo) in points().items()}
    return {v: pd.DataFrame({n: df[v] for n, df in per_point.items()}) for v in VARIABLES}
