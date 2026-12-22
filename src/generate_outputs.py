"""Generate reference Q-point outputs for all EE01–EE09 presets.

Usage:
    python src/generate_outputs.py
"""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from fet_analyzer import PRESETS, solve_circuit  # noqa: E402


def main() -> None:
    out_dir = ROOT / "outputs"
    out_dir.mkdir(exist_ok=True)

    results = {}
    rows = []
    for code, preset in PRESETS.items():
        params = dict(preset["params"])
        res = solve_circuit(preset, params)
        results[code] = {
            "code": code,
            "label": preset["label"],
            "device": preset["device"],
            "bias": preset["bias"],
            "params": params,
            "status": res["status"],
            "statusText": res["statusText"],
            "IDQ_mA": round(res["IDQ"], 3),
            "VGSQ_V": round(res["VGSQ"], 3),
            "VDSQ_V": round(res["VDSQ"], 3),
            "VG_V": round(res["VG"], 3),
            "VS_V": round(res["VS"], 3),
            "VD_V": round(res["VD"], 3),
            "warnings": res["warnings"],
        }
        rows.append(results[code])

    (out_dir / "q_point_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    fields = [
        "code", "label", "device", "bias", "status",
        "IDQ_mA", "VGSQ_V", "VDSQ_V", "VG_V", "VS_V", "VD_V",
    ]
    with (out_dir / "q_point_summary.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    for row in rows:
        print(
            f"{row['code']} {row['label']:<20} {row['status']:<14} "
            f"IDQ={row['IDQ_mA']:.3f} mA  VGSQ={row['VGSQ_V']:.3f} V  "
            f"VDSQ={row['VDSQ_V']:.3f} V"
        )


if __name__ == "__main__":
    main()
