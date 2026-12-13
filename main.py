"""AI Airdrop Hunter Agent: public repository discovery and evidence tracking.

Discovery results are candidates only. Evidence records are manually reviewed;
this application does not perform security audits or certify projects.
"""
import json
import os
import urllib.parse
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
REVIEW_HISTORY_PATH = DATA_DIR / "review_history.json"

EVIDENCE_CHECKS = {
    "official_website": "Official Website",
    "official_x": "Official X",
    "documentation": "Documentation",
    "security_review": "Security Review",
}

SEARCH_QUERIES = [
    '"crypto airdrop" blockchain',
    '"web3 airdrop" token',
    '"blockchain testnet rewards"',
    '"web3 points campaign"',
    '"token incentive" blockchain',
]

PROJECT_KEYWORDS = [
    "airdrop", "air drop", "testnet rewards", "testnet points",
    "crypto rewards", "web3 quest", "quest rewards", "token rewards",
    "points campaign", "incentivized testnet", "retroactive rewards",
    "incentive",
]

AUTOMATION_PHRASES = [
    "auto farm", "autofarm", "multi-account", "multi account",
    "farming script", "browser automation", "auto farming",
    "automated farming", "farm points", "airdrop farming bot",
    "points farming bot", "claimer bot", "airdrop bot",
]

CATEGORIES = [
    "Automation", "Tracker / Calendar", "Developer Tool", "Research",
    "AI Project", "DeFi Project", "General Airdrop Project",
]


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def load_review_history():
    empty = {"version": 1, "projects": {}}
    try:
        with REVIEW_HISTORY_PATH.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict) or not isinstance(data.get("projects"), dict):
            return empty
        return data
    except FileNotFoundError:
        return empty
    except (OSError, json.JSONDecodeError) as error:
        print("Review history could not be loaded:", error)
        return empty


def save_review_history(history):
    """Persist review records safely using a temporary file and atomic replace."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        temporary = REVIEW_HISTORY_PATH.with_suffix(".json.tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(history, handle, indent=2, ensure_ascii=False)
        os.replace(temporary, REVIEW_HISTORY_PATH)
        return True
    except (OSError, TypeError, ValueError) as error:
        print("Review history could not be saved:", error)
        return False


def merge_review_history(project_list):
    history = load_review_history()
    saved_projects = history["projects"]
    for project in project_list:
        github_url = (project.get("github_url") or "").strip()
        saved = saved_projects.get(github_url) if github_url else None
        if isinstance(saved, dict) and isinstance(saved.get("evidence"), dict):
            project["evidence"] = saved["evidence"]
    return project_list


def record_evidence_review(github_url, evidence_key, status, source_url="", notes=""):
    """Save one human-entered evidence review record.

    This helper does not verify the source. The reviewer is responsible for
    checking it before recording a Verified or Missing status.
    """
    if evidence_key not in EVIDENCE_CHECKS:
        return False
    if not isinstance(github_url, str) or not github_url.startswith("https://github.com/"):
        return False
    normalized = str(status).strip().lower()
    if normalized not in {"verified", "missing", "unverified"}:
        return False
    if normalized == "verified" and not source_url:
        return False

    history = load_review_history()
    project = history["projects"].setdefault(github_url, {"evidence": {}})
    evidence = project.setdefault("evidence", {})
    evidence[evidence_key] = {
        "status": normalized.title(),
        "source_url": source_url.strip(),
        "checked_at": utc_now(),
        "notes": str(notes).strip(),
    }
    return save_review_history(history)


def _github_request(query, per_page=30):
    params = urllib.parse.urlencode({
        "q": query + " is:public fork:false",
        "sort": "updated",
        "order": "desc",
        "per_page": max(1, min(int(per_page), 100)),
    })
    url = "https://api.github.com/search/repositories?" + params
    headers = {
        "User-Agent": "AI-Airdrop-Hunter-Agent",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.loads(response.read().decode("utf-8"))


def classify_project_type(name, description, topics):
    text = " ".join([name or "", description or "", " ".join(topics or [])]).lower()
    rules = {
        "Tracker / Calendar": [
            "calendar", "tracker", "dashboard", "monitoring dashboard",
            "eligibility checker",
        ],
        "Research": [
            "research", "analysis", "academic study", "research paper",
            "scientific study",
        ],
        "AI Project": [
            "artificial intelligence", "ai agent", "machine learning",
            "deep learning", "large language model", "llm", "gpt",
            "autonomous ai",
        ],
        "DeFi Project": [
            "decentralized finance", "defi", "liquidity pool", "yield farming",
            "decentralized exchange", "dex",
        ],
        "Automation": [
            "autofarm", "auto farm", "multi-account", "farming bot",
            "claimer bot", "automated farming", "automation bot",
            "automation", "automated",
        ],
        "Developer Tool": ["toolkit", "utility", "sdk", "developer library"],
    }
    categories = [
        category for category, keywords in rules.items()
        if any(word in text for word in keywords)
    ]
    return categories or ["General Airdrop Project"]


def classify_repository(name, description, topics):
    searchable = " ".join([name or "", description or "", " ".join(topics or [])]).lower()
    matches = [word for word in PROJECT_KEYWORDS if word in searchable]
    bot_matches = [phrase for phrase in AUTOMATION_PHRASES if phrase in searchable]
    if bot_matches:
        status = "Possible Farming Automation - Needs Review"
    elif matches:
        status = "Potential Airdrop-Related Repository"
    else:
        status = "Needs Review"
    return matches, bot_matches, status


def discover_projects():
    """Search public GitHub repositories; results are not endorsements."""
    found, seen = [], set()
    successful_queries = failed_queries = 0
    for query in SEARCH_QUERIES:
        try:
            data = _github_request(query)
            successful_queries += 1
            for item in data.get("items", []):
                name = item.get("full_name") or "Unknown"
                if name in seen:
                    continue
                description = item.get("description") or ""
                topics = item.get("topics") or []
                matches, bot_matches, status = classify_repository(
                    name, description, topics
                )
                if not matches:
                    continue
                seen.add(name)
                found.append({
                    "name": name,
                    "stars": max(0, int(item.get("stargazers_count") or 0)),
                    "evidence": {},
                    "website_url": item.get("homepage") or "",
                    "github_url": item.get("html_url") or "",
                    "description": description,
                    "topics": topics,
                    "discovery_matches": matches,
                    "discovery_status": status,
                    "project_type": classify_project_type(name, description, topics),
                    "bot_matches": bot_matches,
                    "updated_at": item.get("updated_at") or "",
                    "source": "GitHub public repository search",
                })
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
                json.JSONDecodeError, ValueError) as error:
            failed_queries += 1
            print("GitHub search failed:", query, str(error))
        except Exception as error:
            failed_queries += 1
            print("Unexpected discovery error:", query, str(error))
    print("GitHub queries successful:", successful_queries)
    print("GitHub queries failed:", failed_queries)
    print("Candidate repositories found:", len(found))
    return merge_review_history(found[:30])


def get_evidence_details(project):
    evidence_data = project.get("evidence", {})
    if not isinstance(evidence_data, dict):
        evidence_data = {}
    results = {}
    for key, label in EVIDENCE_CHECKS.items():
        record = evidence_data.get(key, {})
        if not isinstance(record, dict):
            record = {}
        raw_status = str(record.get("status", "Unverified")).strip().lower()
        source_url = str(record.get("source_url") or "").strip()
        checked_at = str(record.get("checked_at") or "").strip()
        if raw_status == "verified" and source_url and checked_at:
            status = "Verified (manual review)"
        elif raw_status == "missing" and checked_at:
            status = "Missing (manual review)"
        else:
            status = "Unverified"
        results[key] = {
            "label": label, "status": status, "source_url": source_url,
            "checked_at": checked_at, "notes": record.get("notes") or "",
        }
    return results


def get_evidence_counts(project):
    details = get_evidence_details(project)
    verified = sum(x["status"] == "Verified (manual review)" for x in details.values())
    missing = sum(x["status"] == "Missing (manual review)" for x in details.values())
    unverified = sum(x["status"] == "Unverified" for x in details.values())
    return {"verified": verified, "missing": missing,
            "unverified": unverified, "total": len(EVIDENCE_CHECKS)}


def verify_project(project):
    counts = get_evidence_counts(project)
    score = round(counts["verified"] / counts["total"] * 100) if counts["total"] else 0
    status = (
        "Some evidence manually recorded; independent review still required"
        if counts["verified"] else "No manually verified evidence recorded"
    )
    return score, status


def get_evidence_status(project):
    return {item["label"]: item["status"] for item in get_evidence_details(project).values()}


def detect_risk(project):
    return [
        "Missing " + item["label"]
        for item in get_evidence_details(project).values()
        if item["status"] == "Missing (manual review)"
    ]


def get_unverified_evidence(project):
    return [
        item["label"] for item in get_evidence_details(project).values()
        if item["status"] == "Unverified"
    ]


def get_risk_level(project):
    counts = get_evidence_counts(project)
    if counts["missing"] >= 3:
        return "Many Manually Reported Gaps"
    if counts["missing"]:
        return "Some Manually Reported Gaps"
    if counts["unverified"]:
        return "Unverified - Needs Review"
    return "No Manually Reported Gaps"


def recommend_project(project):
    counts = get_evidence_counts(project)
    if counts["verified"] == counts["total"] and counts["total"]:
        return "Evidence Complete - Independent Review Required"
    return "Insufficient Evidence - Do Not Rely on This Result"


def check_website(project):
    url = (project.get("website_url") or "").strip()
    if not url:
        return "No website URL supplied"
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            return "URL format invalid"
        if any(char.isspace() for char in url):
            return "URL format invalid"
        return "HTTPS URL format only - ownership not verified"
    except ValueError:
        return "URL format invalid"


def rank_projects(project_list):
    # Stable, transparent ordering; stars do not influence trust ranking.
    return sorted(
        project_list,
        key=lambda p: (
            -get_evidence_counts(p)["verified"],
            get_evidence_counts(p)["unverified"],
            (p.get("name") or "").lower(),
        ),
    )


def build_dashboard(project_list):
    project_list = merge_review_history(project_list)
    totals = {"verified": 0, "missing": 0, "unverified": 0}
    projects_with_unverified = 0
    rows = []
    for project in rank_projects(project_list):
        counts = get_evidence_counts(project)
        for key in totals:
            totals[key] += counts[key]
        projects_with_unverified += bool(counts["unverified"])
        score, status = verify_project(project)
        project_types = project.get("project_type") or ["Unknown"]
        rows.append({
            "name": project.get("name", "Unknown"),
            "description": project.get("description") or "No description available.",
            "stars": max(0, int(project.get("stars") or 0)),
            "score": score, "evidence_status": status,
            "verified_count": counts["verified"], "missing_count": counts["missing"],
            "unverified_count": counts["unverified"], "evidence_total": counts["total"],
            "gaps": detect_risk(project),
            "unverified_evidence": get_unverified_evidence(project),
            "gap_level": get_risk_level(project),
            "recommendation": recommend_project(project),
            "github_url": project.get("github_url") or "",
            "website_url": project.get("website_url") or "",
            "website_check": check_website(project),
            "discovery_status": project.get("discovery_status", "Needs Review"),
            "project_types": project_types,
            "project_type": ", ".join(project_types),
            "discovery_matches": project.get("discovery_matches") or [],
            "bot_matches": project.get("bot_matches") or [],
            "updated_at": project.get("updated_at") or "",
        })
    category_counts = {
        category: sum(category in row["project_types"] for row in rows)
        for category in CATEGORIES
    }
    return {
        "projects": rows, "category_counts": category_counts,
        "project_count": len(rows), "verified_evidence": totals["verified"],
        "missing_evidence": totals["missing"],
        "unverified_evidence": totals["unverified"],
        "projects_with_unverified": projects_with_unverified,
    }


def save_report(project_list, path=None):
    path = path or os.environ.get("REPORT_PATH", str(ROOT / "data" / "airdrop_report.json"))
    report = {
        "generated_at": utc_now(),
        "notice": "Evidence records are manually supplied and are not a security audit.",
        "projects": [],
    }
    for project in project_list:
        counts = get_evidence_counts(project)
        report["projects"].append({
            "name": project.get("name", "Unknown"),
            "github_url": project.get("github_url", ""),
            "stars": project.get("stars", 0),
            "evidence_counts": counts,
            "evidence_details": get_evidence_details(project),
            "gap_level": get_risk_level(project),
            "recommendation": recommend_project(project),
        })
    try:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, ensure_ascii=False)
        return True
    except (OSError, TypeError, ValueError) as error:
        print("Report save error:", error)
        return False
