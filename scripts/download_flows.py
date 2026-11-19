"""Physical cross-border flows between Austria and Germany, 2023-2026 (for the import limit)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from atadeq import entsoe as e
RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "entsoe"
AT, DE = "10YAT-APG------L", "10Y1001A1001A83F"
e.fetch("flow_DE_to_AT", {"documentType": "A11", "in_Domain": AT, "out_Domain": DE}, "2023-01-01", "2026-10-01", RAW, "quantity")
e.fetch("flow_AT_to_DE", {"documentType": "A11", "in_Domain": DE, "out_Domain": AT}, "2023-01-01", "2026-10-01", RAW, "quantity")
print("DONE")
