"""Austrian ENTSO-E data (bidding zone AT): hourly generation by type, load, installed capacity, reservoir filling."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "entsoe"


def _hourly(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ts_utc"] = pd.to_datetime(df["ts_utc"], utc=True)
    return df.assign(h=df["ts_utc"].dt.floor("h")).groupby(["h", "series"])["value"].mean().unstack()


def generation() -> pd.DataFrame:
    cache = RAW.parent / "gen_hourly.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    out = _hourly(pd.read_parquet(next(RAW.glob("gen_*.parquet"))))
    out.to_parquet(cache)
    return out


def load() -> pd.Series:
    df = pd.read_parquet(next(RAW.glob("load_*.parquet")))
    return _hourly(df)["_consumption"].rename("load")


def installed() -> pd.DataFrame:
    """Installed capacity (MW) by technology and year (ENTSO-E A68, declared at the start of each year)."""
    d = pd.read_parquet(RAW / "installed.parquet")
    return d.pivot_table(index="year", columns="series", values="value")


def hourly_capacity(index: pd.DatetimeIndex) -> pd.DataFrame:
    """Installed capacity per hour: linear in time between year starts (so that fast-growing solar is not a step)."""
    inst = installed()
    pts = pd.DatetimeIndex([pd.Timestamp(f"{y}-01-01", tz="UTC") for y in inst.index])
    out = {}
    for c in inst.columns:
        s = pd.Series(inst[c].to_numpy(), index=pts)
        x = s.reindex(s.index.union(index)).interpolate("time").reindex(index)
        out[c] = x.ffill().bfill()
    return pd.DataFrame(out, index=index)


def reservoir() -> pd.Series:
    """Weekly stored energy (MWh) of Austrian storage hydro (ENTSO-E A72), interpolated to daily values."""
    d = pd.read_parquet(RAW / "reservoir.parquet")
    d["ts_utc"] = pd.to_datetime(d["ts_utc"], utc=True)
    s = d.groupby("ts_utc")["value"].mean().sort_index()
    return s
