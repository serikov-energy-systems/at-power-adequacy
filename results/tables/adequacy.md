# Austrian adequacy results

## Model checks

|    | model                   |   MAE (% of capacity) |   mean modelled |   mean observed |   daily correlation |   MAE (MW) |   MAPE (%) |
|---:|:------------------------|----------------------:|----------------:|----------------:|--------------------:|-----------:|-----------:|
|  0 | onshore capacity factor |                 6.183 |           23.53 |          24.424 |               0.968 |    nan     |    nan     |
|  1 | solar capacity factor   |                 2.915 |           15.6  |          14.132 |               0.949 |    nan     |    nan     |
|  2 | load (MW)               |               nan     |         6733.11 |        6815.54  |               0.974 |    280.501 |      4.055 |

|                                                                                   |   correlation |   mean observed |   mean modelled |
|:----------------------------------------------------------------------------------|--------------:|----------------:|----------------:|
| run-of-river daily CF, holdout 2025-26                                            |         0.876 |           0.433 |           0.46  |
| storage inflow weekly, holdout 2025-26 (GWh)                                      |         0.793 |         114.016 |         108.178 |
| reservoir level, simulated vs observed 2019-25: correlation                       |         0.903 |         nan     |         nan     |
| reservoir level MAE (GWh)                                                         |       186.196 |         nan     |         nan     |
| storage hydro dispatch 2025: hourly correlation, simulated vs observed generation |         0.684 |         nan     |         nan     |
| storage hydro, Dec-Feb 16-20 h local, mean MW                                     |       nan     |        1883.29  |        1279.61  |

## Scenarios, island

|                         |   LOLE h/yr |   EENS GWh/yr |   worst year |   LOLE worst year |   years with LOLE > 3 h |   new firm capacity for 3 h (GW) |   peak net demand (GW) |   mean available firm (GW) |
|:------------------------|------------:|--------------:|-------------:|------------------:|------------------------:|---------------------------------:|-----------------------:|---------------------------:|
| 2026 fleet              |        5.52 |          0.91 |         2007 |             31.43 |                      12 |                             0.13 |                   5.6  |                       5.57 |
| 2030                    |        0.03 |          0    |         2007 |              0.31 |                       0 |                             0    |                   4.91 |                       5.57 |
| 2030, +0.3 m heat pumps |        0.75 |          0.1  |         2007 |              8.76 |                       2 |                             0    |                   5.36 |                       5.57 |
| 2030, +0.6 m heat pumps |        6.85 |          1.4  |         2007 |             55.62 |                      10 |                             0.23 |                   5.81 |                       5.57 |

## Imports (central case)

|                                                |   LOLE h/yr |   EENS GWh/yr | worst year   |   LOLE worst year |   years with LOLE > 3 h |   new firm capacity for 3 h (GW) |
|:-----------------------------------------------|------------:|--------------:|:-------------|------------------:|------------------------:|---------------------------------:|
| island                                         |        0.75 |          0.1  | 2007.0       |              8.76 |                       2 |                                0 |
| fixed imports 2 GW                             |        0    |          0    | -            |              0    |                       0 |                                0 |
| fixed imports 4 GW                             |        0    |          0    | -            |              0    |                       0 |                                0 |
| fixed imports 6 GW                             |        0    |          0    | -            |              0    |                       0 |                                0 |
| from Germany, coal on the KVBG path            |        0    |          0    | -            |              0    |                       0 |                                0 |
| from Germany, no coal                          |        0.05 |          0.01 | 2007.0       |              1.48 |                       0 |                                0 |
| from Germany (no coal) + 2 GW other neighbours |        0    |          0    | -            |              0    |                       0 |                                0 |

## Sensitivities (central case, island)

|                                   |   LOLE h/yr |   EENS GWh/yr |   worst year |   LOLE worst year |   years with LOLE > 3 h |   new firm capacity for 3 h (GW) |
|:----------------------------------|------------:|--------------:|-------------:|------------------:|------------------------:|---------------------------------:|
| central                           |        0.75 |          0.1  |         2007 |              8.76 |                       2 |                             0    |
| storage hydro release budget x0.7 |        1.08 |          0.15 |         2009 |              8.93 |                       3 |                             0    |
| storage hydro release budget x1.3 |        0.93 |          0.13 |         2007 |              9.42 |                       2 |                             0    |
| storage hydro release budget x1.5 |        1.19 |          0.16 |         2007 |             11.43 |                       2 |                             0    |
| forced outage rates x1.5          |        3.15 |          0.56 |         2007 |             26.85 |                       8 |                             0.13 |
| load +10%                         |       35.35 |         10.63 |         2006 |            149.58 |                      20 |                             0.73 |
| gas fleet -1/3                    |      112.06 |         42.6  |         2006 |            383.06 |                      26 |                             1.16 |
| batteries +2 GW / 8 GWh           |        0.01 |          0    |         2009 |              0.16 |                       0 |                             0    |
| no batteries                      |        2.22 |          0.36 |         2007 |             23.69 |                       6 |                             0    |

## Anatomy of the shortfalls

|                                                                             |   value |
|:----------------------------------------------------------------------------|--------:|
| share of LOLE in Nov-Mar (%)                                                |  100    |
| share of LOLE between 16 and 20 h local (%)                                 |   36.04 |
| LOLE-weighted temperature (C)                                               |   -3.01 |
| mean winter (Dec-Feb) temperature (C)                                       |    0.88 |
| LOLE-weighted wind capacity factor (%)                                      |    8.64 |
| mean winter wind capacity factor (%)                                        |   31.54 |
| LOLE-weighted run-of-river capacity factor (%)                              |   37.19 |
| mean winter run-of-river capacity factor (%)                                |   40.04 |
| LOLE-weighted German headroom, no coal (GW)                                 |    9.74 |
| mean German headroom, no coal (GW)                                          |   45.21 |
| share of Austrian LOLE hours with German headroom below 5 GW, no coal (%)   |   46.22 |
| share of all hours with German headroom below 5 GW, no coal (%)             |    4.15 |
| share of Austrian LOLE hours with German headroom below 5 GW, KVBG path (%) |   21.55 |
| share of all hours with German headroom below 5 GW, KVBG path (%)           |    0.14 |
| share of LOLE in the 5 worst years (%)                                      |   83.75 |
| correlation LOLE vs reservoir level, first week of December                 |   -0.33 |
| correlation LOLE vs winter run-of-river CF                                  |   -0.08 |

## By weather year

|      |   island |   from Germany, KVBG path |   from Germany, no coal |   island, made adequate (3 h) |   winter run-of-river CF (%) |   reservoir level 1st week Dec (TWh) |   reservoir minimum, late March (TWh) |
|-----:|---------:|--------------------------:|------------------------:|------------------------------:|-----------------------------:|-------------------------------------:|--------------------------------------:|
| 1997 |     0.05 |                         0 |                    0    |                          0.05 |                        36.8  |                                 1.49 |                                  0.5  |
| 1998 |     0.01 |                         0 |                    0    |                          0.01 |                        36.5  |                                 1.65 |                                  0.54 |
| 1999 |     0.01 |                         0 |                    0    |                          0.01 |                        39.2  |                                 1.76 |                                  0.54 |
| 2000 |     0.03 |                         0 |                    0    |                          0.03 |                        41.57 |                                 1.84 |                                  0.58 |
| 2001 |     0    |                         0 |                    0    |                          0    |                        40.14 |                                 1.63 |                                  0.65 |
| 2002 |     0.01 |                         0 |                    0    |                          0.01 |                        43.15 |                                 1.63 |                                  0.6  |
| 2003 |     1.45 |                         0 |                    0    |                          1.45 |                        38.54 |                                 1.06 |                                  0.52 |
| 2004 |     0.26 |                         0 |                    0    |                          0.26 |                        36.68 |                                 1.5  |                                  0.47 |
| 2005 |     0.01 |                         0 |                    0    |                          0.01 |                        36.75 |                                 1.28 |                                  0.53 |
| 2006 |     0.66 |                         0 |                    0    |                          0.66 |                        35.27 |                                 1.17 |                                  0.44 |
| 2007 |     8.76 |                         0 |                    1.48 |                          8.76 |                        40.39 |                                 1.3  |                                  0.47 |
| 2008 |     0    |                         0 |                    0    |                          0    |                        38.4  |                                 1.46 |                                  0.5  |
| 2009 |     5.26 |                         0 |                    0    |                          5.26 |                        38.07 |                                 1.39 |                                  0.55 |
| 2010 |     1    |                         0 |                    0    |                          1    |                        39.16 |                                 1.65 |                                  0.5  |
| 2011 |     0.23 |                         0 |                    0    |                          0.23 |                        40.77 |                                 1.2  |                                  0.54 |
| 2012 |     0    |                         0 |                    0    |                          0    |                        42.14 |                                 1.63 |                                  0.53 |
| 2013 |     1.72 |                         0 |                    0    |                          1.72 |                        42.78 |                                 1.6  |                                  0.53 |
| 2014 |     0    |                         0 |                    0    |                          0    |                        39.85 |                                 1.76 |                                  0.6  |
| 2015 |     0    |                         0 |                    0    |                          0    |                        39.4  |                                 1.37 |                                  0.59 |
| 2016 |     0.85 |                         0 |                    0    |                          0.85 |                        38.51 |                                 1.52 |                                  0.45 |
| 2017 |     0    |                         0 |                    0    |                          0    |                        37.14 |                                 1.5  |                                  0.52 |
| 2018 |     0    |                         0 |                    0    |                          0    |                        41.43 |                                 1.34 |                                  0.47 |
| 2019 |     0    |                         0 |                    0    |                          0    |                        42.24 |                                 1.67 |                                  0.56 |
| 2020 |     0.12 |                         0 |                    0    |                          0.12 |                        42.39 |                                 1.75 |                                  0.6  |
| 2021 |     0.18 |                         0 |                    0    |                          0.18 |                        42.25 |                                 1.69 |                                  0.57 |
| 2022 |     0.17 |                         0 |                    0    |                          0.17 |                        41.39 |                                 1.46 |                                  0.53 |
| 2023 |     0    |                         0 |                    0    |                          0    |                        46.26 |                                 1.85 |                                  0.59 |
| 2024 |     0    |                         0 |                    0    |                          0    |                        45.33 |                                 1.69 |                                  0.74 |
| 2025 |     0.94 |                         0 |                    0    |                          0.94 |                        38.64 |                                 1.43 |                                  0.55 |
