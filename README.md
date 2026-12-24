# Will Austria have enough power on a cold, windless winter evening? Resource adequacy across 29 weather years (v0.1)

[![tests](https://github.com/serikov-energy-systems/at-power-adequacy/actions/workflows/tests.yml/badge.svg)](https://github.com/serikov-energy-systems/at-power-adequacy/actions/workflows/tests.yml)

How often would Austrian electricity demand exceed the supply of Austrian plants if the weather of any year from 1997 to 2025 came back with today's or a 2030 power system, how much do hydropower, batteries and heat pumps change that, and how much does the answer depend on imports from Germany in the very same weather hours? The study runs 29 weather years of ERA5 reanalysis and GloFAS river discharge through weather-to-power, load and hydropower models fitted to ENTSO-E data for Austria, and computes the loss-of-load expectation (LOLE) and expected energy not served (EENS) with a capacity outage probability table of the thermal fleet. It builds on [de-power-adequacy](https://github.com/serikov-energy-systems/de-power-adequacy) (Germany, 35 weather years) and uses its hourly German headroom to couple the two countries.

This is a single-country study with illustrative assumptions for 2030, not an official adequacy assessment. Austria has no binding reliability standard; the study uses 3 hours per year, the reference value that ACER mentions for several member states, only as a yardstick. See [Limitations](#limitations).

**Main findings**
- **Hydropower decides the winter, and the margin is thin.** Run-of-river output follows the discharge of six Alpine rivers (daily correlation 0.88 on a held-out year) and the reservoirs follow a weekly energy balance (simulated stored energy against ENTSO-E 2019-2025: correlation 0.90). With today's fleet (2026) and no imports, the simulated LOLE is 5.5 hours per year and 12 of the 29 weather years exceed 3 hours.
- **A 2030 system with more wind and solar is adequate in most years, but only just.** With wind at the EAG target (7.6 GW, 17.5 TWh), 16 GW of solar and 10% more run-of-river, the island LOLE is 0.03 hours per year; with 0.3 million additional heat pumps 0.75, and with 0.6 million 6.9 hours per year (10 of 29 years above 3 hours, 0.23 GW of new firm capacity needed). Peak net demand after storage hydro (5.4 GW) is close to the expected available thermal capacity (5.6 GW).
- **Small changes move the result a lot.** Forced outage rates 1.5 times higher give 3.1 hours, 10% more load 35 hours, and a gas fleet one third smaller 112 hours per year. Batteries matter: without the 1.1 GW already installed the LOLE is 2.2 hours, with 2 GW / 8 GWh more it is 0.01.
- **Shortfalls come from cold, windless winter evenings, concentrated in a few years.** All loss-of-load hours fall between November and March, 36% between 16:00 and 20:00 local time. In those hours the national temperature averages -3.0 C (December to February: 0.9 C) and wind farms run at 8.6% of capacity (winter mean 31.5%). The five worst weather years carry 84% of the hours; the worst week in the weather of December 2007.
- **Austria and Germany run short at the same time.** In the hours when the Austrian system is short, the German system (2030, no coal, 3 million additional heat pumps, model of the German study) has less than 5 GW of headroom 46% of the time, against 4% of all hours; on the legal coal-exit path 22% against 0.14%. Imports from Germany limited to the observed maximum flow (4 GW) and to the German headroom of the same hour still remove most of the Austrian shortfall (0.75 to 0.05 hours per year, 2007 remains the worst year at 1.5 hours), but the margin depends on the German system.
- **A fixed import capacity overstates the help.** With 2 GW of imports available in every hour the island LOLE of 0.75 becomes 0.00; the coupled calculation shows where that assumption is weakest: the winter evenings of the few critical years.

## Results

**Scenarios** (mean over the weather years 1997-2025, no imports, storage hydro and batteries included)

| | LOLE (h/yr) | EENS (GWh/yr) | Worst year (LOLE h) | Years above 3 h | New firm capacity for 3 h (GW) |
|---|---|---|---|---|---|
| 2026 fleet | 5.52 | 0.91 | 2007 (31.4) | 12 | 0.13 |
| 2030 | 0.03 | 0.00 | 2007 (0.3) | 0 | 0 |
| 2030, +0.3 m heat pumps (central) | 0.75 | 0.10 | 2007 (8.8) | 2 | 0 |
| 2030, +0.6 m heat pumps | 6.85 | 1.40 | 2007 (55.6) | 10 | 0.23 |

![LOLE by weather year](results/figures/fig1_lole_by_weather_year.png)

**Sensitivities of the central case** (island)

| | LOLE (h/yr) | New firm capacity for 3 h (GW) |
|---|---|---|
| Central | 0.75 | 0 |
| Storage hydro release budget x0.7 / x1.3 / x1.5 | 1.08 / 0.93 / 1.19 | 0 |
| Forced outage rates x1.5 | 3.15 | 0.13 |
| Load +10% | 35.35 | 0.73 |
| Gas fleet -1/3 | 112.06 | 1.16 |
| No batteries | 2.22 | 0 |
| Batteries +2 GW / 8 GWh | 0.01 | 0 |

The effect of the storage hydro budget is not monotonic: a larger release also empties the reservoirs earlier, which is probably why 1.5 times the observed pattern is worse than the observed pattern.

**Imports** (central case)

| | LOLE (h/yr) | Worst year (LOLE h) |
|---|---|---|
| Island | 0.75 | 2007 (8.8) |
| Fixed imports 2 / 4 / 6 GW in every hour | 0.00 | none |
| From Germany, coal on the KVBG path | 0.00 | none |
| From Germany, no coal | 0.05 | 2007 (1.5) |
| From Germany (no coal) + 2 GW from other neighbours | 0.00 | none |

**Anatomy of the worst week.** In the weather of 19 to 26 December 2007 net demand after storage hydro stays close to the expected available thermal capacity on most days, and the loss-of-load probability is positive in the evening peaks of almost every day; the flat tops of the net-demand curve are the weekly energy budget of the reservoirs spent on the highest hours.

![Worst week](results/figures/fig2_worst_week.png)

**Reservoirs.** Simulated stored energy by week of the year, against the observed mean of ENTSO-E 2019-2026: the seasonal minimum in April and the maximum in September and October are reproduced; the simulated range across weather years is narrower than the observed one, because the release rule pulls the level back towards its seasonal norm.

![Reservoir](results/figures/fig3_reservoir.png)

Full tables, including every weather year: [results/tables/adequacy.md](results/tables/adequacy.md).

## Model checks

Wind, solar and load models are fitted on ENTSO-E data from 2023 (solar from 2024) to September 2025 and checked on October 2025 to September 2026, then refitted on the whole period. Hydro models are fitted to 2019-2024 and checked on 2025 to September 2026.

| | Result |
|---|---|
| Onshore wind capacity factor: daily correlation / mean absolute error | 0.97 / 6.2% of capacity |
| Solar capacity factor: daily correlation / mean absolute error | 0.95 / 2.9% of capacity (modelled mean 15.6% against 14.1% observed) |
| Load: daily correlation / mean absolute percentage error | 0.97 / 4.1% |
| Run-of-river daily capacity factor, held-out year | correlation 0.88 |
| Storage hydro weekly natural inflow, held-out year | correlation 0.79 |
| Stored energy, simulation against ENTSO-E 2019-2025 | correlation 0.90, mean absolute error 186 GWh |
| Storage hydro dispatch 2025, simulated against observed generation | hourly correlation 0.68; December to February 16:00-20:00 simulated 1.28 GW against 1.88 GW observed (gross generation) |

The last row matters for reading the results: the simulated storage hydro delivers less in the winter evening peaks than the plants did in 2025, so the storage side of the shortfall estimates is on the cautious side. The storage hydro budget sensitivity above shows the size of that effect.

## Method in short
- **Weather.** Hourly ERA5 (Open-Meteo archive) at 14 points: eight in the wind regions of Burgenland, Lower Austria and Styria, seven spread over the settled areas for solar and temperature. Wind and solar capacity factors are non-negative regressions on physical point features (hub-height wind through a generic power curve, irradiance with cell temperature), as in the German study. Load is a regression on hour and day type (Austrian holidays), seasonal terms, heating and cooling degrees and irradiance. Additional heat pumps follow the When2Heat coefficient of performance.
- **Hydropower.** Run-of-river: daily capacity factor on the discharge of the Danube (Linz), Inn (Innsbruck), Drau (Villach), Salzach, Enns and Mur from GloFAS (Open-Meteo flood API, available from 1997, hence the 29 weather years). Storage hydro (reservoirs and pumped storage together, 6.6 GW): weekly natural inflow = change of stored energy + net generation, regressed on river discharge; the weekly release follows the observed seasonal pattern scaled by the filling level, and is placed in the highest net-demand hours of the week within the turbine power.
- **Thermal fleet.** ENTSO-E installed capacity 2026: gas 4.3 GW (200 MW units, 5% forced outage), biomass 0.6 GW, waste and other 1.0 GW, oil 0.1 GW (unit sizes and outage rates are assumptions). Capacity outage probability table, LOLE and EENS as in the German study. Energy storage of 1.1 GW (ENTSO-E 2026) treated as 2-hour batteries (duration assumed).
- **2030.** Illustrative: wind 7.55 GW from the EAG target (wind generation of 2020 plus 10 TWh), solar 16 GW (recent pace of additions), run-of-river 10% higher (EAG: +5 TWh from hydropower), thermal fleet and batteries as in 2026, demand level as today plus heat pumps. The EAG target was later raised to +30 TWh and the split of the new version could not be confirmed; the original split is used.
- **Coupling to Germany.** The German headroom (expected available firm capacity minus net demand) comes from the model of the German study for the same weather hours (2030 system without coal, or with coal on the KVBG path, each with 3 million additional heat pumps). Austrian imports in an hour are the German headroom if positive, at most 4 GW, the maximum physical flow from Germany to Austria observed by ENTSO-E in 2023-2026.

## Limitations
- **Imports from Germany are a simple rule.** The German headroom is an expected value, German surplus is given to Austria in full up to 4 GW, and no other country is modelled (a fixed 2 GW from other neighbours is a sensitivity). Prices, market coupling and the sharing of scarcity between countries are not modelled.
- **Storage hydro is one aggregate.** Reservoirs and pumped storage are one weekly energy budget with the observed seasonal release pattern. Pumping from surplus solar, reserve provision, environmental release rules and the operators' own price-driven dispatch are not modelled; the 2025 check shows the simulated evening peak output is lower than observed. The simulated spread of reservoir levels across years is narrower than observed.
- **Hydro inflow is a regression on river discharge.** GloFAS starts in 1997, snow storage and glaciers are only represented through discharge, and the held-out weekly inflow correlation is 0.79.
- **2030 is illustrative.** The wind, solar and run-of-river values are stated assumptions, not forecasts, the thermal fleet is that of 2026 (no decommissioning, no new plants, no strategic reserve), and demand has no electric vehicles, data centres or industrial electrification.
- **Probabilities.** With many independent units the loss-of-load probability of an hour is close to 0 or 1, so LOLE depends on the level of net demand in the few critical hours; correlated outages are not captured. The results are close to the margin in the central case, which is why the sensitivities are as large as they are.
- **Historical climate only.** Weather years 1997-2025 (the last day of 2025 is dropped to form whole weeks). Climate-change factors for Austria are not part of v0.1.
- **Solar bias.** The solar model overestimates the capacity factor of the holdout year by about 10%; solar does not matter in winter evenings, which is where the shortfalls are.

## Reproduce

```
pip install -e ".[test]"
python scripts/download_entsoe.py          # ENTSO-E token in ENTSOE_TOKEN or ~/.entsoe_token; the flows part is slow, scripts/download_flows.py fetches only Germany-Austria
python scripts/download_weather.py         # ERA5 points and GloFAS rivers; the free API is rate limited, so it needs patience
python scripts/german_headroom.py          # needs the German study (de-power-adequacy) next to this repository
PYTHONPATH=src python -m atadeq.main       # tables in results/tables, figures in results/figures
pytest -q                                  # offline tests with synthetic data
```

## Data licences
- Weather: [Open-Meteo](https://open-meteo.com), CC BY 4.0; ERA5: Copernicus Climate Change Service (Hersbach et al., 2020); river discharge: GloFAS v4, Copernicus Emergency Management Service.
- Generation, load, installed capacity, reservoir filling and cross-border flows: ENTSO-E Transparency Platform.
- When2Heat COP coefficients: Ruhnau, O., Hirth, L. and Praktiknjo, A. (2019). Time series of heat demand and heat pump efficiency for energy system modeling. Scientific Data 6, 189.

Code: MIT licence. Data keep the licences of their sources.
