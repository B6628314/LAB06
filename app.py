"""Flask entry point for ENG29 2121 Lab 06 — FET Bias & Q-Point Analyzer.

Serves the standalone analyzer page and exposes a small JSON API that uses
the Python reference solver. Compatible with Vercel's Python runtime.
"""

import sys
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "src"))

from fet_analyzer import PARAM_META, PRESETS, solve_circuit  # noqa: E402

app = Flask(__name__, static_folder=str(BASE_DIR / "public" / "static"), static_url_path="/static")


@app.route("/")
@app.route("/analyzer")
def index():
    """Serve the interactive FET Bias & Q-Point Analyzer."""
    return send_from_directory(BASE_DIR, "fet_bias_q_point_analyzer_lab_06.html")


@app.route("/requirements-doc")
def requirements_doc():
    """Serve the Lab 06 engineering requirements document."""
    return send_from_directory(BASE_DIR, "Lab06_FET_AI_Development_2-2569.html")


@app.route("/api/presets", methods=["GET"])
def api_presets():
    return jsonify({
        "presets": [
            {
                "code": code,
                "label": preset["label"],
                "device": preset["device"],
                "bias": preset["bias"],
                "params": preset["params"],
            }
            for code, preset in PRESETS.items()
        ],
        "paramMeta": PARAM_META,
    })


@app.route("/api/solve/<code>", methods=["GET"])
def api_solve_get(code):
    preset = PRESETS.get(code)
    if preset is None:
        return jsonify({"error": f"Unknown preset: {code}"}), 404
    params = dict(preset["params"])
    for key in preset["params"]:
        if key in request.args:
            try:
                params[key] = float(request.args[key])
            except ValueError:
                return jsonify({"error": f"Invalid number for {key}"}), 400
    return jsonify(solve_circuit(preset, params))


@app.route("/api/solve", methods=["POST"])
def api_solve_post():
    body = request.get_json(silent=True) or {}
    code = body.get("code")
    preset = PRESETS.get(code)
    if preset is None:
        return jsonify({"error": f"Unknown preset: {code}"}), 404
    params = dict(preset["params"])
    params.update(body.get("params") or {})
    try:
        params = {k: float(v) for k, v in params.items()}
    except (TypeError, ValueError):
        return jsonify({"error": "All parameters must be numeric"}), 400
    return jsonify(solve_circuit(preset, params))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
