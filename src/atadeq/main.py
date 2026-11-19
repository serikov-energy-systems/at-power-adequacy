"""Scenarios, tables and figures of the Austrian adequacy study (run: python -m atadeq.main)."""

from __future__ import annotations

from dataclasses import replace

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from atadeq import copt, data, hydro, run  # noqa: E402
from atadeq.run import FIGS, RAW, TABLES, Scenario  # noqa: E402

# 2030 assumptions (illustrative, see README): wind from the EAG target (2020 wind generation + 10 TWh),
# solar at the pace of recent years, run-of-river +10% (EAG +5 TWh hydropower, mostly run-of-river).
WIND_2030_TWH = 17.5
SOLAR_2030_MW = 16000.0
ROR_2030_SCALE = 1.10


def scenarios(base: pd.DataFrame) -> dict[str, Scenario]:
    inst = data.installed().loc[2026]
    firm = {"gas": inst["gas"], "biomass": inst["biomass"], "other": inst["other"] + inst["waste"], "oil": inst["oil"]}
    res26 = {"onshore": inst["wind_onshore"], "solar": inst["solar"]}
    hp = float(inst["hydro_pumped"] + inst["hydro_res"])
    bat = [(float(inst["B25"]), 2.0 * float(inst["B25"]))]
    wind30 = WIND_2030_TWH * 1e6 / (base["cf_onshore"].mean() * 8766.0)
    res30 = {"onshore": wind30, "solar": SOLAR_2030_MW}
    kw = dict(firm=firm, hydro_power=hp, batteries=bat)
    ror26 = float(inst["hydro_ror"])
    S = {
        "2026 fleet": Scenario("2026 fleet", res=res26, ror=ror26, **kw),
        "2030": Scenario("2030", res=res30, ror=ror26 * ROR_2030_SCALE, **kw),
        "2030, +0.3 m heat pumps": Scenario("2030 +0.3m HP", res=res30, ror=ror26 * ROR_2030_SCALE, heat_pumps=3e5, **kw),
        "2030, +0.6 m heat pumps": Scenario("2030 +0.6m HP", res=res30, ror=ror26 * ROR_2030_SCALE, heat_pumps=6e5, **kw),
    }
    return S


def fmt(df: pd.DataFrame, digits: int = 2) -> str:
    return df.round(digits).to_markdown()


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    wx, obs, cap, gen, rivers = run.load_inputs()
    check, cf, load, t2m = run.fit_models(wx, obs, cap)
    m_ror, norm_ror, ror_val, bal, m_in, norm_in, in_val = run.hydro_models(gen, rivers, cap)
    base, inflow, sl, sn = run.build_base(cf, load, t2m, rivers, m_ror, norm_ror, m_in, norm_in, bal)
    de = pd.read_parquet(RAW.parent / "de_headroom.parquet")
    level0 = float(sl[0])
    ctx = (inflow, sl, sn, level0, de)
    S = scenarios(base)
    print(check.round(3).to_string(), flush=True)
    print("wind 2030 MW", round(S["2030"].res["onshore"]), flush=True)

    # --- hydro checks
    hyd_check = pd.DataFrame({
        "run-of-river daily CF, holdout 2025-26": [np.corrcoef(ror_val.obs, ror_val.model)[0, 1], ror_val.obs.mean(), ror_val.model.mean()],
        "storage inflow weekly, holdout 2025-26 (GWh)": [np.corrcoef(in_val.obs, in_val.model)[0, 1], in_val.obs.mean() / 1e3, in_val.model.mean() / 1e3],
    }, index=["correlation", "mean observed", "mean modelled"]).T
    sim_obs = hydro.simulate(pd.Series(np.clip(m_in.predict(
        (rivers.resample("W-MON", label="left", closed="left").mean() / norm_in).loc["2019-01-07":"2025-12-29"]), 0, None),
        index=rivers.resample("W-MON", label="left", closed="left").mean().loc["2019-01-07":"2025-12-29"].index), sl, sn, 6500.0, bal["level"].iloc[0])
    j = sim_obs.join(bal["level"].rename("obs"), how="inner")
    hyd_check.loc["reservoir level, simulated vs observed 2019-25: correlation"] = [np.corrcoef(j.level, j.obs)[0, 1], np.nan, np.nan]
    hyd_check.loc["reservoir level MAE (GWh)"] = [(j.level - j.obs).abs().mean() / 1e3, np.nan, np.nan]
    # backtest of the dispatch: 2025 weather and 2025 fleet, simulated release placed in the peak hours vs observed
    y = base.index.year == 2025
    inst25 = data.installed().loc[2025]
    d25 = base["load"] - base["cf_onshore"] * inst25["wind_onshore"] - base["cf_solar"] * inst25["solar"] - base["cf_ror"] * inst25["hydro_ror"]
    hp25 = float(inst25["hydro_pumped"] + inst25["hydro_res"])
    rel = hydro.simulate(inflow, sl, sn, hp25, level0)["release"].to_numpy()
    shave = pd.Series(hydro.shave_blocks(d25.to_numpy(), hp25, rel), index=base.index)
    shave = (d25 - shave)[y]
    obs_st = (gen["hydro_res"].fillna(0) + gen["hydro_pumped"].fillna(0)).reindex(base.index)[y]
    hr = pd.Series(base.index[y].tz_convert("Europe/Vienna").hour, index=base.index[y])
    ev = (hr >= 16) & (hr <= 20) & base.index[y].month.isin([12, 1, 2])
    hyd_check.loc["storage hydro dispatch 2025: hourly correlation, simulated vs observed generation"] = [np.corrcoef(shave, obs_st)[0, 1], np.nan, np.nan]
    hyd_check.loc["storage hydro, Dec-Feb 16-20 h local, mean MW"] = [np.nan, obs_st[ev].mean(), shave[ev].mean()]
    print(hyd_check.round(3).to_string(), flush=True)

    # --- scenarios, island
    rows, res = [], {}
    for name, s in S.items():
        r = run.evaluate(s, base, ctx)
        res[name] = r
        row = run.summary(r)
        row["new firm capacity for 3 h (GW)"] = run.firm_needed(s, base, ctx) / 1000
        p = copt.distribution(run.fleet(s))
        row["peak net demand (GW)"] = run.net_demand(s, base, p, ctx).max() / 1000
        row["mean available firm (GW)"] = copt.mean_available(p) / 1000
        rows.append(pd.Series(row, name=name))
        print(name, {k: round(v, 2) if isinstance(v, float) else v for k, v in row.items()}, flush=True)
    table = pd.DataFrame(rows)

    # --- imports on the central case (2030, +0.3 m heat pumps)
    central = S["2030, +0.3 m heat pumps"]
    imp_cases = {
        "island": central,
        "fixed imports 2 GW": replace(central, imports=2000.0),
        "fixed imports 4 GW": replace(central, imports=4000.0),
        "fixed imports 6 GW": replace(central, imports=6000.0),
        "from Germany, coal on the KVBG path": replace(central, de_key="de30_kvbg"),
        "from Germany, no coal": replace(central, de_key="de30_nocoal"),
        "from Germany (no coal) + 2 GW other neighbours": replace(central, de_key="de30_nocoal", other_imports=2000.0),
    }
    irows, ires = [], {}
    for name, s in imp_cases.items():
        r = run.evaluate(s, base, ctx)
        ires[name] = r
        row = run.summary(r)
        row["new firm capacity for 3 h (GW)"] = run.firm_needed(s, base, ctx) / 1000
        irows.append(pd.Series(row, name=name))
        print("imports", name, round(row["LOLE h/yr"], 2), round(row["new firm capacity for 3 h (GW)"], 2), flush=True)
    imp_table = pd.DataFrame(irows)

    # --- sensitivities on the central case (island)
    sens = {
        "central": central,
        "storage hydro release budget x0.7": replace(central, hydro_budget=0.7),
        "storage hydro release budget x1.3": replace(central, hydro_budget=1.3),
        "storage hydro release budget x1.5": replace(central, hydro_budget=1.5),
        "forced outage rates x1.5": replace(central, outage_scale=1.5),
        "load +10%": replace(central, load_scale=1.10),
        "gas fleet -1/3": replace(central, firm={**central.firm, "gas": central.firm["gas"] * 2 / 3}),
        "batteries +2 GW / 8 GWh": replace(central, batteries=central.batteries + [(2000.0, 8000.0)]),
        "no batteries": replace(central, batteries=[]),
    }
    srows = []
    for name, s in sens.items():
        r = run.evaluate(s, base, ctx)
        row = run.summary(r)
        row["new firm capacity for 3 h (GW)"] = run.firm_needed(s, base, ctx) / 1000
        srows.append(pd.Series(row, name=name))
        print("sens", name, round(row["LOLE h/yr"], 2), round(row["new firm capacity for 3 h (GW)"], 2), flush=True)
    sens_table = pd.DataFrame(srows)

    # --- what the shortfalls look like (central island case made adequate)
    x0 = run.firm_needed(central, base, ctx)
    rc = run.evaluate(central, base, ctx, extra=x0)
    by_year = rc.groupby("year")[["lolp", "eens"]].sum()
    w = rc["lolp"]
    hours_local = pd.Series(base.index.tz_convert("Europe/Vienna").hour, index=base.index)
    winter = base.index.month.isin([11, 12, 1, 2, 3])
    # German headroom in the Austrian loss-of-load hours
    hr = de["de30_nocoal"].reindex(base.index)
    hr_k = de["de30_kvbg"].reindex(base.index)
    sim = hydro.simulate(inflow, sl, sn, central.hydro_power, level0)
    lvl = sim["level"].copy()
    lvl.index = pd.DatetimeIndex(lvl.index)
    dec1 = lvl[(lvl.index.month == 12) & (lvl.index.day <= 7)].groupby(lvl[(lvl.index.month == 12) & (lvl.index.day <= 7)].index.year).mean()
    mar = lvl[(lvl.index.month == 3) & (lvl.index.day >= 20)].groupby(lvl[(lvl.index.month == 3) & (lvl.index.day >= 20)].index.year).min()
    qwin = rivers.resample("D").mean().mean(axis=1) / rivers.mean().mean()
    qwin_y = qwin[(qwin.index.month.isin([12, 1, 2]))].groupby(qwin[(qwin.index.month.isin([12, 1, 2]))].index.year).mean()
    ror_y = base["cf_ror"][base.index.month.isin([12, 1, 2])].groupby(base["year"][base.index.month.isin([12, 1, 2])]).mean()
    anatomy = pd.Series({
        "share of LOLE in Nov-Mar (%)": w[winter].sum() / w.sum() * 100,
        "share of LOLE between 16 and 20 h local (%)": w[hours_local.between(16, 20)].sum() / w.sum() * 100,
        "LOLE-weighted temperature (C)": (w * base["t2m"]).sum() / w.sum(),
        "mean winter (Dec-Feb) temperature (C)": base["t2m"][base.index.month.isin([12, 1, 2])].mean(),
        "LOLE-weighted wind capacity factor (%)": (w * base["cf_onshore"]).sum() / w.sum() * 100,
        "mean winter wind capacity factor (%)": base["cf_onshore"][base.index.month.isin([12, 1, 2])].mean() * 100,
        "LOLE-weighted run-of-river capacity factor (%)": (w * base["cf_ror"]).sum() / w.sum() * 100,
        "mean winter run-of-river capacity factor (%)": base["cf_ror"][base.index.month.isin([12, 1, 2])].mean() * 100,
        "LOLE-weighted German headroom, no coal (GW)": (w * hr).sum() / w.sum() / 1000,
        "mean German headroom, no coal (GW)": hr.mean() / 1000,
        "share of Austrian LOLE hours with German headroom below 5 GW, no coal (%)": w[hr < 5000].sum() / w.sum() * 100,
        "share of all hours with German headroom below 5 GW, no coal (%)": (hr < 5000).mean() * 100,
        "share of Austrian LOLE hours with German headroom below 5 GW, KVBG path (%)": w[hr_k < 5000].sum() / w.sum() * 100,
        "share of all hours with German headroom below 5 GW, KVBG path (%)": (hr_k < 5000).mean() * 100,
        "share of LOLE in the 5 worst years (%)": by_year["lolp"].nlargest(5).sum() / by_year["lolp"].sum() * 100,
        "correlation LOLE vs reservoir level, first week of December": np.corrcoef(by_year["lolp"].reindex(dec1.index).fillna(0), dec1)[0, 1],
        "correlation LOLE vs winter run-of-river CF": np.corrcoef(by_year["lolp"].reindex(ror_y.index).fillna(0), ror_y)[0, 1],
    })
    # coupled case by year, for the figure
    r_dec = ires["from Germany, no coal"].groupby("year")["lolp"].sum()
    r_kv = ires["from Germany, coal on the KVBG path"].groupby("year")["lolp"].sum()
    r_isl = ires["island"].groupby("year")["lolp"].sum()
    yt = pd.DataFrame({"island": r_isl, "from Germany, KVBG path": r_kv, "from Germany, no coal": r_dec,
                       "island, made adequate (3 h)": by_year["lolp"],
                       "winter run-of-river CF (%)": ror_y * 100,
                       "reservoir level 1st week Dec (TWh)": dec1 / 1e6,
                       "reservoir minimum, late March (TWh)": mar / 1e6})
    print(anatomy.round(2).to_string(), flush=True)

    # --- worst week
    worst_year = int(by_year["lolp"].idxmax())
    wk_start = w[w.index.year == worst_year].rolling(168).sum().idxmax() - pd.Timedelta(hours=167)
    sl_w = slice(wk_start, wk_start + pd.Timedelta(hours=167))
    p = copt.distribution(run.fleet(central, x0))
    nd = run.net_demand(central, base, p, ctx)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(nd[sl_w].index.tz_convert("Europe/Vienna"), nd[sl_w] / 1000, color="#1f4e79", label="net demand after storage hydro")
    ax.axhline(copt.mean_available(p) / 1000, color="#c0392b", ls="--", label="expected available thermal capacity")
    ax.set_ylabel("GW")
    ax2 = ax.twinx()
    ax2.fill_between(w[sl_w].index.tz_convert("Europe/Vienna"), 0, w[sl_w], color="#e67e22", alpha=0.5)
    ax2.set_ylabel("loss-of-load probability")
    ax.set_title(f"Worst week of the central case (weather of {wk_start:%d %b %Y})")
    ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_worst_week.png", dpi=150)
    plt.close(fig)

    # --- figures
    fig, ax = plt.subplots(figsize=(9, 3.6))
    yrs = yt.index
    ax.bar(yrs - 0.2, yt["island"], width=0.4, color="#1f4e79", label="island")
    ax.bar(yrs + 0.2, yt["from Germany, no coal"], width=0.4, color="#e67e22", label="imports from Germany (no coal), same weather")
    ax.set_ylabel("loss-of-load hours per year")
    ax.set_title("Austria 2030 (+0.3 m heat pumps) by weather year")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGS / "fig1_lole_by_weather_year.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 3.6))
    lv = sim.copy()
    lv["woy"] = hydro.woy(pd.DatetimeIndex(lv.index))
    g_ = lv.groupby("woy")["level"]
    ax.fill_between(range(52), g_.min() / 1e6, g_.max() / 1e6, color="#9dc3e6", alpha=0.6, label="simulated range, 1997-2025")
    ax.plot(range(52), g_.mean() / 1e6, color="#1f4e79", label="simulated mean")
    ax.plot(range(52), sl / 1e6, color="#c0392b", ls="--", label="observed mean 2019-2026 (ENTSO-E)")
    ax.set_xlabel("week of the year")
    ax.set_ylabel("stored energy (TWh)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGS / "fig3_reservoir.png", dpi=150)
    plt.close(fig)

    # --- write tables
    with open(TABLES / "adequacy.md", "w", encoding="utf-8") as f:
        f.write("# Austrian adequacy results\n\n## Model checks\n\n" + fmt(check, 3) + "\n\n" + fmt(hyd_check, 3) + "\n\n")
        f.write("## Scenarios, island\n\n" + fmt(table) + "\n\n## Imports (central case)\n\n" + fmt(imp_table) + "\n\n")
        f.write("## Sensitivities (central case, island)\n\n" + fmt(sens_table) + "\n\n## Anatomy of the shortfalls\n\n" + fmt(anatomy.to_frame("value")) + "\n\n")
        f.write("## By weather year\n\n" + fmt(yt) + "\n")
    table.to_csv(TABLES / "scenarios.csv")
    imp_table.to_csv(TABLES / "imports.csv")
    sens_table.to_csv(TABLES / "sensitivities.csv")
    yt.to_csv(TABLES / "by_weather_year.csv")
    anatomy.to_csv(TABLES / "anatomy.csv")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
