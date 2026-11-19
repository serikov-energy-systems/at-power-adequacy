import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from atadeq import weather
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
for n, (la, lo) in weather.RIVERS.items():
    weather.load_river(n, la, lo, RAW / "rivers"); print(n, "done", flush=True)
for n, (la, lo) in weather.points().items():
    weather.load_point(n, la, lo, RAW / "era5"); print(n, "done", flush=True)
print("DONE")
