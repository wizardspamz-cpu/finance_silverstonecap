from __future__ import annotations

from flask import Flask, jsonify, request, send_from_directory

from services.amfi import DATA_PATH, get_catalog, refresh_catalog
from services.db import db_status, save_auth_request
from services.history import get_history
from services.metrics import (
    calculate_rolling_returns,
    calculate_sip,
    compare_funds,
    portfolio_snapshot,
    project_goal,
)
from services.official_sources import latest_report, update_official_data
from services.ranking import recommend_funds
from services.screener import build_theme_baskets, screen_funds


app = Flask(__name__, static_folder="static", static_url_path="")


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/login")
def login_page():
    return send_from_directory(app.static_folder, "login.html")


@app.get("/signin")
def signin_page():
    return send_from_directory(app.static_folder, "signin.html")


@app.get("/api/health")
def health():
    catalog = get_catalog()
    local_store = db_status()
    return jsonify(
        {
            "ok": True,
            "funds": len(catalog.get("funds", [])),
            "last_updated": catalog.get("last_updated"),
            "data_path": str(DATA_PATH),
            "local_store": local_store,
            "official_update_report": latest_report(),
        }
    )


@app.get("/api/funds")
def funds():
    catalog = get_catalog()
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "").strip().lower()
    sort = request.args.get("sort", "name").strip().lower()
    limit = int(request.args.get("limit", 150))

    rows = catalog.get("funds", [])
    if query:
        rows = [
            f
            for f in rows
            if query in f.get("name", "").lower()
            or query in f.get("amc", "").lower()
            or query in f.get("category", "").lower()
        ]
    if category:
        rows = [f for f in rows if category in f.get("category", "").lower()]
    if sort == "nav_desc":
        rows = sorted(rows, key=lambda f: f.get("nav") or 0, reverse=True)
    elif sort == "category":
        rows = sorted(rows, key=lambda f: (f.get("category") or "", f.get("name") or ""))
    elif sort == "amc":
        rows = sorted(rows, key=lambda f: (f.get("amc") or "", f.get("name") or ""))
    else:
        rows = sorted(rows, key=lambda f: f.get("name") or "")

    return jsonify(
        {
            "last_updated": catalog.get("last_updated"),
            "funds": rows[:limit],
            "total": len(rows),
        }
    )


@app.post("/api/refresh")
def refresh():
    report = update_official_data(fetch_aum=True)
    catalog = get_catalog()
    local_store = db_status()
    return jsonify(
        {
            "message": "Official data refreshed from AMFI NAVAll, AMFI source directory and AMFI AUM RSS feeds.",
            "last_updated": catalog.get("last_updated"),
            "funds": len(catalog.get("funds", [])),
            "local_store": local_store,
            "official_update_report": report,
        }
    )


@app.post("/api/update-official-data")
def update_official_sources():
    payload = request.get_json(force=True, silent=True) or {}
    report = update_official_data(fetch_aum=payload.get("fetch_aum", True))
    return jsonify(report)


@app.get("/api/local-store")
def local_store():
    return jsonify(db_status())


@app.post("/api/auth/request")
def auth_request():
    payload = request.get_json(force=True, silent=True) or {}
    required = ["full_name", "phone", "email"]
    missing = [field for field in required if not str(payload.get(field) or "").strip()]
    if missing:
        return jsonify({"ok": False, "missing": missing, "message": "Please fill all required fields."}), 400
    row = save_auth_request(payload)
    return jsonify({"ok": True, "request": row, "message": "Your details have been captured."})


@app.get("/api/screener")
def screener():
    catalog = get_catalog()
    return jsonify(screen_funds(request.args.to_dict(), catalog.get("funds", [])))


@app.post("/api/recommend")
def recommend():
    payload = request.get_json(force=True, silent=True) or {}
    catalog = get_catalog()
    result = recommend_funds(payload, catalog.get("funds", []))
    return jsonify(result)


@app.post("/api/picker")
def picker():
    payload = request.get_json(force=True, silent=True) or {}
    catalog = get_catalog()
    recommendations = recommend_funds(payload, catalog.get("funds", []))
    baskets = build_theme_baskets(catalog.get("funds", []))
    band = recommendations["profile"]["band"]
    aligned = [
        basket for basket in baskets
        if (band in {"Conservative", "Balanced"} and basket["risk"] in {"Low", "Moderate", "Moderate High"})
        or (band in {"Growth", "Aggressive"} and basket["risk"] in {"Moderate High", "High", "Very High"})
    ]
    return jsonify({**recommendations, "suggested_baskets": aligned[:3]})


@app.get("/api/baskets")
def baskets():
    catalog = get_catalog()
    return jsonify({"baskets": build_theme_baskets(catalog.get("funds", []))})


@app.post("/api/compare")
def compare():
    payload = request.get_json(force=True, silent=True) or {}
    codes = [str(code) for code in payload.get("scheme_codes", [])]
    catalog = get_catalog()
    return jsonify(compare_funds(codes, catalog.get("funds", [])))


@app.get("/api/history/<scheme_code>")
def history(scheme_code):
    months = int(request.args.get("months", 120))
    return jsonify(get_history(str(scheme_code), months=months))


@app.get("/api/rolling-return/<scheme_code>")
def rolling_return(scheme_code):
    period_months = int(request.args.get("period_months", 36))
    months = int(request.args.get("months", 120))
    history_result = get_history(str(scheme_code), months=months)
    return jsonify(calculate_rolling_returns(history_result, period_months=period_months))


@app.post("/api/sip")
def sip():
    payload = request.get_json(force=True, silent=True) or {}
    return jsonify(calculate_sip(payload))


@app.post("/api/planner")
def planner():
    payload = request.get_json(force=True, silent=True) or {}
    return jsonify(project_goal(payload))


@app.post("/api/portfolio")
def portfolio():
    payload = request.get_json(force=True, silent=True) or {}
    catalog = get_catalog()
    return jsonify(portfolio_snapshot(payload, catalog.get("funds", [])))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
