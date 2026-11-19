"""Austrian hydropower from river discharge (GloFAS, 1997 onwards).

Run-of-river (ENTSO-E B11): daily capacity factor, non-negative regression on the discharge of six rivers.
Storage hydro (reservoir B12 and pumped storage B10): a weekly energy balance. The natural inflow of a
week is the change of the stored energy (ENTSO-E A72) plus the net generation of the week (reservoir
generation + pumped-storage generation - 0.75 x pumping); it is regressed on weekly river discharge.
In the simulation the release of each week follows the observed seasonal pattern of net generation,
scaled by how full the reservoirs are compared with their seasonal norm; the weekly release is then
placed in the hours of highest net demand (peak shaving, within the turbine power).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

ETA = 0.75           # round-trip efficiency of pumping
BLOCK = 168          # hours per week
E_MAX, E_MIN = 2.0e6, 0.27e6   # MWh, the range observed in ENTSO-E A72 2019-2026


def woy(ts: pd.DatetimeIndex) -> np.ndarray:
    """Week-of-year slot 0..51 of a week starting at ts."""
    return np.minimum((ts.dayofyear - 1) // 7, 51)


def ror_model(rivers: pd.DataFrame, cf_obs: pd.Series, train_end: str):
    """Fit daily run-of-river CF on normalised discharge; returns (fit-period model, norm, validation frame)."""
    norm = rivers["2019":"2025"].mean()
    X = rivers / norm
    d = pd.concat([cf_obs.rename("y"), X], axis=1).dropna()
    tr, te = d[:train_end], d[train_end:].iloc[1:]
    m = LinearRegression(positive=True).fit(tr.drop(columns="y"), tr["y"])
    pred = pd.Series(m.predict(te.drop(columns="y")), index=te.index)
    full = LinearRegression(positive=True).fit(d.drop(columns="y"), d["y"])
    return full, norm, pd.DataFrame({"obs": te["y"], "model": pred})


def ror_cf_hourly(model, norm, rivers: pd.DataFrame, index: pd.DatetimeIndex) -> pd.Series:
    daily = pd.Series(model.predict(rivers / norm), index=rivers.index).clip(0.05, 0.95)
    return daily.reindex(index.tz_convert("UTC").tz_localize(None).normalize()).set_axis(index)


def weekly_balance(gen: pd.DataFrame, fill: pd.Series) -> pd.DataFrame:
    """Observed weekly stored energy at week start, net generation and implied natural inflow (MWh)."""
    wk = pd.DatetimeIndex(fill.index).tz_convert("UTC").floor("h")
    # A72 is stamped at the end of the preceding Sunday in local time; take it as the start of the next week
    start = (wk + pd.Timedelta(hours=2)).normalize().tz_localize(None)
    L = pd.Series(fill.to_numpy(), index=start)
    net = (gen["hydro_res"].fillna(0) + gen["hydro_pumped"].fillna(0) - ETA * gen["hydro_pumped_consumption"].fillna(0))
    net.index = net.index.tz_convert("UTC").tz_localize(None)
    netw = net.resample("W-MON", label="left", closed="left").sum()
    out = pd.DataFrame({"level": L}).join(netw.rename("net"), how="inner")
    out["next"] = out["level"].shift(-1)
    out["inflow"] = out["next"] - out["level"] + out["net"]
    return out.dropna()


def inflow_model(bal: pd.DataFrame, rivers: pd.DataFrame, train_end: str):
    wkq = rivers.resample("W-MON", label="left", closed="left").mean()
    norm = wkq["2019":"2025"].mean()
    d = bal.join(wkq / norm, how="inner").dropna()
    feats = list(rivers.columns)
    tr, te = d[:train_end], d[train_end:].iloc[1:]
    m = LinearRegression(positive=True).fit(tr[feats], tr["inflow"])
    pred = pd.DataFrame({"obs": te["inflow"], "model": m.predict(te[feats])}, index=te.index)
    full = LinearRegression(positive=True).fit(d[feats], d["inflow"])
    return full, norm, pred


def simulate(inflow: pd.Series, seasonal_level: np.ndarray, seasonal_net: np.ndarray, power: float,
             level0: float, gamma: float = 1.0, budget_scale: float = 1.0) -> pd.DataFrame:
    """Weekly reservoir simulation. inflow: weekly natural inflow (MWh) indexed by week start."""
    L = level0
    rows = []
    for ts, inf in inflow.items():
        k = woy(pd.DatetimeIndex([ts]))[0]
        ratio = np.clip(L / seasonal_level[k], 0.4, 1.6) ** gamma
        r = seasonal_net[k] * ratio * budget_scale
        r = max(0.0, min(r, L + inf - E_MIN, power * BLOCK * 0.9))
        Ln = min(L + inf - r, E_MAX)
        rows.append((ts, L, inf, r))
        L = Ln
    return pd.DataFrame(rows, columns=["week", "level", "inflow", "release"]).set_index("week")


def shave_blocks(d: np.ndarray, power: float, energy: np.ndarray) -> np.ndarray:
    """Lower the highest hours of each 168-hour block by at most `power`, using `energy[k]` MWh in block k."""
    n = len(d) // BLOCK * BLOCK
    D = d[:n].reshape(-1, BLOCK)
    lo = D.min(axis=1) - power
    hi = D.max(axis=1)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        used = np.clip(D - mid[:, None], 0.0, power).sum(axis=1)
        too_much = used > energy
        lo = np.where(too_much, mid, lo)
        hi = np.where(too_much, hi, mid)
    out = d.copy()
    out[:n] = (D - np.clip(D - hi[:, None], 0.0, power)).ravel()
    return out
