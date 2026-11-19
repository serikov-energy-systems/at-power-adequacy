import numpy as np
import pandas as pd
import pytest

from atadeq import copt, demand, hydro
from atadeq.copt import Tech


def test_distribution_two_units():
    p = copt.distribution({"a": Tech(200.0, 100.0, 0.1)}, step=100.0)
    assert p == pytest.approx([0.01, 0.18, 0.81])


def test_lolp_and_eens():
    p = np.array([0.01, 0.18, 0.81])
    r = copt.lolp_eens(pd.Series([50.0, 150.0, 250.0]), p, step=100.0)
    assert r["lolp"].to_numpy() == pytest.approx([0.01, 0.19, 1.0])
    assert r["eens"].iloc[2] == pytest.approx(250 - 180)


def test_shave_blocks_respects_power_and_energy():
    rng = np.random.default_rng(1)
    d = 5000 + 1000 * rng.random(hydro.BLOCK * 3)
    energy = np.array([20000.0, 5000.0, 0.0])
    out = hydro.shave_blocks(d, 800.0, energy)
    cut = (d - out).reshape(3, -1)
    assert (cut >= -1e-9).all() and (cut <= 800.0 + 1e-6).all()
    assert cut.sum(axis=1) == pytest.approx(energy, rel=1e-3, abs=1e-3)


def test_shave_blocks_never_exceeds_available_energy():
    d = np.full(hydro.BLOCK, 5000.0)
    out = hydro.shave_blocks(d, 500.0, np.array([1e9]))
    assert (d - out).sum() <= 500.0 * hydro.BLOCK + 1e-6


def test_reservoir_simulation_bounds():
    weeks = pd.date_range("2020-01-06", periods=104, freq="7D")
    inflow = pd.Series(100e3, index=weeks)
    sim = hydro.simulate(inflow, np.full(52, 1.0e6), np.full(52, 100e3), 6000.0, 1.0e6)
    assert (sim["level"] <= hydro.E_MAX + 1e-6).all()
    assert (sim["level"] >= hydro.E_MIN - 1e-6).all()
    assert (sim["release"] >= 0).all()


def test_austrian_holidays():
    import datetime as dt
    h = demand.holidays([2026])
    assert dt.date(2026, 10, 26) in h and dt.date(2026, 8, 15) in h
    assert dt.date(2026, 10, 3) not in h          # a German holiday only
    assert dt.date(2026, 4, 6) in h                # Easter Monday
