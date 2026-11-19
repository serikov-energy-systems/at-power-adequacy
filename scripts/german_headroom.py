"""Hourly headroom of the German system (expected available firm capacity minus net demand, MW) for 1991-2025,
computed with the model of github.com/serikov-energy-systems/de-power-adequacy (local copy), cached for the Austrian study."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "de-power-adequacy" / "src"))
import pandas as pd
from adequacy import run, copt

wx, obs, cap = run.load_inputs()
check, cf, load, t2m, coef = run.fit_models(wx, obs, cap)
base = run.build_base(wx, obs, cf, load, t2m)
S, _ = run.scenarios(base)
out = {}
for key, name in {"de26": "2026 fleet", "de30_kvbg": "2030, KVBG path, +3 m heat pumps", "de30_nocoal": "2030, no coal, +3 m heat pumps"}.items():
    s = S[name]
    p = copt.distribution(run.fleet(s))
    nd = run.net_demand(s, base, p)
    out[key] = copt.mean_available(p) - nd
    print(key, "mean headroom GW", round(out[key].mean() / 1000, 2), "hours < 0:", int((out[key] < 0).sum()), flush=True)
pd.DataFrame(out).to_parquet(Path(__file__).resolve().parents[1] / "data" / "de_headroom.parquet")
print("DONE")
