"""Resource adequacy of the Austrian power system across weather years 1997-2025.

1. Fit weather-to-capacity-factor models (wind, solar), a weather-dependent load model and the hydro
   models (run-of-river, storage hydro) on ENTSO-E data for Austria, with a holdout check.
2. Run every weather year through today's and a 2030 fleet.
3. Capacity outage probability table of the thermal fleet -> LOLE and EENS; firm capacity needed for 3 h/yr.
4. Imports: none (island), fixed, or limited by the German headroom in the same weather hours.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from atadeq import conversion, copt, data, demand, hydro, weather
from atadeq.copt import Tech

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
TABLES = ROOT / "results" / "tables"
FIGS = ROOT / "results" / "figures"

YEARS = list(range(1997, 2026))
STANDARD = 3.0                       # h/yr: reference threshold used by ACER for ERAA; Austria has no binding standard
UNIT = {"gas": (200.0, 0.05), "biomass": (10.0, 0.10), "other": (50.0, 0.10), "oil": (100.0, 0.10), "new_gas": (250.0, 0.05)}
NTC_DE_AT = 4000.0                   # MW, maximum observed physical flow Germany to Austria 2023-2026 (ENTSO-E A11: p99 3.1 GW, max 4.05 GW)


@dataclass
class Scenario:
    name: str
    firm: dict[str, float]                  # MW per thermal technology
    res: dict[str, float]                   # MW wind onshore, solar
    ror: float = 5900.0                     # MW run-of-river
    hydro_power: float = 6500.0             # MW turbine power of storage hydro (reservoir + pumped storage)
    hydro_budget: float = 1.0               # scale of the weekly release budget
    heat_pumps: float = 0.0
    load_scale: float = 1.0
    imports: float = 0.0                    # MW fixed, every hour
    de_key: str | None = None               # coupling to Germany: column of the German headroom
    de_share: float = 1.0                   # share of German headroom that can flow to Austria
    other_imports: float = 0.0              # MW from other neighbours, every hour
    batteries: list = field(default_factory=list)   # (power MW, energy MWh)
    outage_scale: float = 1.0


def fleet(s: Scenario, extra: float = 0.0) -> dict[str, Tech]:
    firm = dict(s.firm)
    firm["new_gas"] = firm.get("new_gas", 0.0) + extra
    return {k: Tech(v, UNIT[k][0], min(UNIT[k][1] * s.outage_scale, 0.5)) for k, v in firm.items() if v > 0}


# ---------------------------------------------------------------------------------------------
def load_inputs():
    wx = weather.load_all(RAW / "era5")
    gen = data.generation()
    idx = wx["temperature_2m"].index
    obs = pd.DataFrame({"wind": gen["wind_onshore"], "solar": gen["solar"], "ror": gen["hydro_ror"],
                        "load": data.load()}).reindex(idx)
    cap = data.hourly_capacity(idx)
    rivers = pd.concat([weather.load_river(n, *xy, RAW / "rivers") for n, xy in weather.RIVERS.items()], axis=1).dropna()
    return wx, obs, cap, gen, rivers


def mae_pct(a, b) -> float:
    return float((a - b).abs().mean() * 100)


def fit_models(wx, obs, cap):
    """CF models for wind and solar, load model; checks on October 2025 - September 2026."""
    idx = wx["temperature_2m"].index
    hold = (idx >= pd.Timestamp("2025-10-01", tz="UTC")) & (idx <= pd.Timestamp("2026-09-30 23:00", tz="UTC"))
    starts = {"onshore": "2023-01-01", "solar": "2024-01-01"}
    rows, cf = [], {}
    for t, col, capcol in (("onshore", "wind", "wind_onshore"), ("solar", "solar", "solar")):
        phys = conversion.physical(wx, t)
        y = obs[col] / cap[capcol]
        fit = (idx >= pd.Timestamp(starts[t], tz="UTC")) & (idx < pd.Timestamp("2025-10-01", tz="UTC"))
        solar = t == "solar"
        m = conversion.fit(phys[fit], y[fit], solar=solar)
        pred = conversion.predict(m, phys[hold], solar=solar)
        ok = y[hold].notna()
        daily = pd.concat([pred[ok], y[hold][ok]], axis=1).resample("D").mean()
        rows.append({"model": f"{t} capacity factor", "MAE (% of capacity)": mae_pct(pred[ok], y[hold][ok]),
                     "mean modelled": pred[ok].mean() * 100, "mean observed": y[hold][ok].mean() * 100,
                     "daily correlation": daily.corr().iloc[0, 1]})
        mfull = conversion.fit(phys[fit | hold], y[fit | hold], solar=solar)
        cf[t] = conversion.predict(mfull, phys, solar=solar)
    land = list(dict.fromkeys(weather.ONSHORE + weather.SOLAR))
    t2m = wx["temperature_2m"][land].mean(axis=1).rename("t2m")
    ghi = wx["shortwave_radiation"][weather.SOLAR].mean(axis=1)
    X = demand.features(t2m, ghi)
    fit = (idx >= pd.Timestamp("2023-01-01", tz="UTC")) & (idx < pd.Timestamp("2025-10-01", tz="UTC"))
    lm = demand.fit_load(X[fit], obs["load"][fit])
    pl = demand.predict_load(lm, X[hold])
    ok = obs["load"][hold].notna()
    err = (pl[ok] - obs["load"][hold][ok]).abs()
    rows.append({"model": "load (MW)", "mean modelled": pl[ok].mean(), "mean observed": obs["load"][hold][ok].mean(),
                 "daily correlation": pd.concat([pl[ok], obs["load"][hold][ok]], axis=1).resample("D").mean().corr().iloc[0, 1],
                 "MAE (MW)": err.mean(), "MAPE (%)": (err / obs["load"][hold][ok]).mean() * 100})
    lm = demand.fit_load(X[fit | hold], obs["load"][fit | hold])
    load = demand.predict_load(lm, X)
    return pd.DataFrame(rows), cf, load, t2m


def hydro_models(gen, rivers, cap):
    """Run-of-river and storage-hydro models with their holdout checks."""
    ror_obs = (gen["hydro_ror"] / cap["hydro_ror"]).resample("D").mean()
    ror_obs.index = ror_obs.index.tz_localize(None).normalize()
    m_ror, norm_ror, ror_val = hydro.ror_model(rivers, ror_obs, "2024-12-31")
    bal = hydro.weekly_balance(gen, data.reservoir())
    m_in, norm_in, in_val = hydro.inflow_model(bal, rivers, "2024-12-31")
    return m_ror, norm_ror, ror_val, bal, m_in, norm_in, in_val


def build_base(cf, load, t2m, rivers, m_ror, norm_ror, m_in, norm_in, bal):
    """Hourly inputs for the weather years (whole 168-hour blocks from 1 January 1997) and weekly hydro inflow."""
    idx_all = load.index[(load.index.year >= YEARS[0]) & (load.index.year <= YEARS[-1])]
    n = len(idx_all) // hydro.BLOCK * hydro.BLOCK
    idx = idx_all[:n]
    base = pd.DataFrame({"load": load[idx], "hp_per_pump": demand.heat_pump_load(t2m[idx], 1.0), "t2m": t2m[idx],
                         "cf_onshore": cf["onshore"][idx], "cf_solar": cf["solar"][idx],
                         "cf_ror": hydro.ror_cf_hourly(m_ror, norm_ror, rivers, idx), "year": idx.year}, index=idx)
    assert base.notna().all().all(), base.isna().sum()
    starts = idx[::hydro.BLOCK].tz_convert("UTC").tz_localize(None)
    blocks = np.arange(n) // hydro.BLOCK
    q = (rivers.reindex(idx.tz_convert("UTC").tz_localize(None).normalize()) / norm_in).to_numpy()
    q = pd.DataFrame(q, columns=rivers.columns).groupby(blocks).mean()
    inflow = pd.Series(np.clip(m_in.predict(q), 0, None), index=starts)
    seas = bal.groupby(hydro.woy(bal.index))
    sl = seas["level"].mean().reindex(range(52)).interpolate().bfill().ffill().to_numpy()
    sn = seas["net"].mean().reindex(range(52)).interpolate().bfill().ffill().clip(lower=0).to_numpy()
    return base, inflow, sl, sn


def imports_series(s: Scenario, base: pd.DataFrame, de: pd.DataFrame | None) -> np.ndarray:
    imp = np.full(len(base), s.imports + s.other_imports, dtype=float)
    if s.de_key:
        hr = de[s.de_key].reindex(base.index).fillna(0.0).to_numpy()
        imp += np.minimum(NTC_DE_AT, np.clip(hr * s.de_share, 0.0, None))
    return imp


def net_demand(s: Scenario, base, p, ctx) -> pd.Series:
    inflow, sl, sn, level0, de = ctx
    d = base["load"] * s.load_scale + base["hp_per_pump"] * s.heat_pumps
    d = d - base["cf_onshore"] * s.res["onshore"] - base["cf_solar"] * s.res["solar"] - base["cf_ror"] * s.ror
    d = d - imports_series(s, base, de)
    sim = hydro.simulate(inflow, sl, sn, s.hydro_power, level0, budget_scale=s.hydro_budget)
    d = pd.Series(hydro.shave_blocks(d.to_numpy(), s.hydro_power, sim["release"].to_numpy()), index=base.index)
    headroom = copt.mean_available(p) - d
    for power, energy in s.batteries:
        d = copt.storage_shave(d, power, energy, headroom=headroom)
        headroom = copt.mean_available(p) - d
    return d


def evaluate(s: Scenario, base, ctx, extra=0.0) -> pd.DataFrame:
    p = copt.distribution(fleet(s, extra))
    r = copt.lolp_eens(net_demand(s, base, p, ctx), p)
    r["year"] = base["year"]
    return r


def summary(r: pd.DataFrame) -> dict:
    by = r.groupby("year")[["lolp", "eens"]].sum()
    return {"LOLE h/yr": by["lolp"].mean(), "EENS GWh/yr": by["eens"].mean() / 1000,
            "worst year": int(by["lolp"].idxmax()) if by["lolp"].max() > 0.005 else "-",
            "LOLE worst year": by["lolp"].max(), f"years with LOLE > {STANDARD:g} h": int((by["lolp"] > STANDARD).sum())}


def firm_needed(s, base, ctx, target=STANDARD) -> float:
    def lole(x):
        return evaluate(s, base, ctx, extra=x).groupby("year")["lolp"].sum().mean()
    if lole(0.0) <= target:
        return 0.0
    lo, hi = 0.0, 1000.0
    while lole(hi) > target:
        lo, hi = hi, hi * 2
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if lole(mid) > target else (lo, mid)
    return hi
