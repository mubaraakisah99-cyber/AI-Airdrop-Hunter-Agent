"""Flask web interface for AI Airdrop Hunter Agent."""
import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, render_template

import main as agent
import gno_bridge

app = Flask(__name__)
ROOT = Path(__file__).resolve().parent
ACTIVITY_PATH = ROOT / "data" / "activity_history.json"
CACHE_TTL = 1800
RETRY_TTL = 120

_projects_cache = []
_cache_checked_at = 0.0
_cache_lock = threading.Lock()


def add_activity(event, details=""):
    """Append a small, non-sensitive activity record."""
    try:
        ACTIVITY_PATH.parent.mkdir(parents=True, exist_ok=True)
        try:
            records = json.loads(ACTIVITY_PATH.read_text(encoding="utf-8"))
            if not isinstance(records, list):
                records = []
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            records = []
        records.insert(0, {
            "time": datetime.now(timezone.utc).isoformat(),
            "event": str(event)[:100],
            "details": str(details)[:300],
        })
        ACTIVITY_PATH.write_text(
            json.dumps(records[:50], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return True
    except OSError as error:
        app.logger.warning("Activity history save failed: %s", error)
        return False


def get_activity():
    try:
        records = json.loads(ACTIVITY_PATH.read_text(encoding="utf-8"))
        return records[:50] if isinstance(records, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def get_cached_projects():
    global _projects_cache, _cache_checked_at
    with _cache_lock:
        now = time.monotonic()
        ttl = CACHE_TTL if _projects_cache else RETRY_TTL
        if _cache_checked_at and now - _cache_checked_at < ttl:
            return list(_projects_cache)

        try:
            fresh = agent.discover_projects()
            if fresh:
                _projects_cache = fresh
                add_activity("GitHub discovery completed",
                             f"{len(fresh)} candidate repositories found")
            elif not _projects_cache:
                add_activity("GitHub discovery returned no candidates",
                             "No results were available during the latest search")
        except Exception:
            app.logger.exception("Project discovery failed")
            add_activity("GitHub discovery error", "Discovery could not be completed")
        _cache_checked_at = time.monotonic()
        return list(_projects_cache)


def dashboard_data():
    source_projects = get_cached_projects()
    data = agent.build_dashboard(source_projects)

    try:
        network = gno_bridge.get_network_status()
    except Exception:
        app.logger.exception("Gno network status check failed")
        network = {"connected": False, "network": "Unavailable"}

    try:
        gno_count = gno_bridge.get_project_count()
    except Exception:
        app.logger.exception("Gno realm query failed")
        gno_count = None

    data["gno_project_count"] = gno_count
    data["gno_network_status"] = (
        "Connected" if network.get("connected") else "Not Connected"
    )
    data["gno_network"] = network.get("network", "Unavailable")
    if not network.get("connected"):
        data["gno_status"] = "RPC Not Connected"
    elif gno_count is None:
        data["gno_status"] = "Realm Not Found or Query Unavailable"
    else:
        data["gno_status"] = "Realm Available"
    data["activity"] = get_activity()
    data["discovery_source"] = "Public GitHub repository search"
    return data


@app.route("/")
@app.route("/dapp")
def home():
    return render_template("dashboard.html", data=dashboard_data())


@app.route("/health")
def health():
    return {
        "status": "ok",
        "service": "AI Airdrop Hunter Agent",
        "mode": "read-only public project discovery",
    }, 200


@app.route("/report")
def report():
    projects = get_cached_projects()
    destination = ROOT / "data" / "airdrop_report.json"
    if agent.save_report(projects, str(destination)):
        add_activity("Report generated", "JSON report saved locally")
        return {
            "status": "saved",
            "message": "Report generated successfully.",
            "file": "data/airdrop_report.json",
        }, 200
    return {"status": "error", "message": "Report could not be saved."}, 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
