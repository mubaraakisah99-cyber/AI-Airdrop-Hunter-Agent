
import json
import os
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime, timezone


# 1. SAMPLE PROJECTS
# Demo data only; not verified real projects.

projects = [
    {
        "name": "Alpha",
        "stars": 1200,
        "safety_score": 85,
        "official_website": True,
        "website_url": "",
        "official_x": True,
        "documentation": True,
        "security_review": False
    },
    {
        "name": "Beta",
        "stars": 850,
        "safety_score": 60,
        "official_website": False,
        "website_url": "",
        "official_x": True,
        "documentation": False,
        "security_review": False
    },
    {
        "name": "Gamma",
        "stars": 25000,
        "safety_score": 90,
        "official_website": True,
        "website_url": "",
        "official_x": True,
        "documentation": True,
        "security_review": True
    },
    {
        "name": "Delta",
        "stars": 5000,
        "safety_score": 95,
        "official_website": True,
        "website_url": "",
        "official_x": False,
        "documentation": True,
        "security_review": False
    }
]


# 2. EVIDENCE DEFINITIONS

EVIDENCE_CHECKS = {
    "official_website": "Official Website",
    "official_x": "Official X",
    "documentation": "Documentation",
    "security_review": "Security Review"
}


# 3. DISCOVER PROJECTS FROM GITHUB




def discover_projects():
    """Find public GitHub repositories related to crypto airdrops."""

    queries = [
        '"crypto airdrop" blockchain',
        '"web3 airdrop" token',
        '"blockchain testnet rewards"',
        '"web3 points campaign"',
        '"token incentive" blockchain'
    ]

    new_projects = []
    seen = set()
    successful_queries = 0
    failed_queries = 0

    keywords = [
        "airdrop", "air drop", "testnet rewards",
        "testnet points", "crypto rewards", "web3 quest",
        "quest rewards", "token rewards", "points campaign",
        "incentivized testnet", "retroactive rewards",
        "incentive"
    ]

    for query in queries:
        try:
            params = urllib.parse.urlencode({
                "q": query + " is:public fork:false",
                "sort": "updated",
                "order": "desc",
                "per_page": 30
            })

            url = "https://api.github.com/search/repositories?" + params

            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "AI-Airdrop-Hunter-Agent",
                    "Accept": "application/vnd.github+json"
                }
            )

            with urllib.request.urlopen(request, timeout=20) as response:
                data = json.loads(response.read().decode("utf-8"))

            successful_queries += 1
            items = data.get("items", [])

            print("Query:", query, "| Results:", len(items))

            for item in items:
                name = item.get("full_name", "Unknown")

                if name in seen:
                    continue

                description = item.get("description") or ""
                topics = item.get("topics", [])

                searchable = (
                    name + " " + description + " " +
                    " ".join(topics)
                ).lower()

                matches = [
                    word for word in keywords
                    if word in searchable
                ]

                if not matches:
                    continue

                seen.add(name)

                new_projects.append({
                    "name": name,
                    "stars": item.get("stargazers_count", 0),
                    "safety_score": 0,
                    "official_website": None,
                    "website_url": item.get("homepage") or "",
                    "official_x": None,
                    "documentation": None,
                    "security_review": None,
                    "github_url": item.get("html_url", ""),
                    "description": description,
                    "topics": topics,
                    "discovery_matches": matches,
                    "discovery_status": "Potential Match - Needs Review"
                })

        except Exception as error:
            failed_queries += 1
            print(
                "GitHub query failed:",
                query,
                "| Error:",
                str(error)
            )
            continue

    print("Successful queries:", successful_queries)
    print("Failed queries:", failed_queries)
    print("Projects discovered:", len(new_projects))

    return new_projects[:30]





# 4. VERIFY EVIDENCE


def verify_project(project):

    details = get_evidence_details(project)

    verified_count = sum(
        1 for item in details.values()
        if item["status"] == "Verified"
    )

    score = int(
        verified_count / len(EVIDENCE_CHECKS) * 100
    ) if EVIDENCE_CHECKS else 0

    if verified_count:
        status = "Evidence Found - Review Required"
    else:
        status = "No Verified Evidence Yet"

    return score, status



# 5. EVIDENCE DETAILS

def get_evidence_details(project):

    results = {}
    evidence_data = project.get("evidence", {})

    for key, label in EVIDENCE_CHECKS.items():

        record = evidence_data.get(key, {})

        if not isinstance(record, dict):
            record = {}

        status = record.get("status", "Unverified")
        source_url = record.get("source_url")
        checked_at = record.get("checked_at")

        if status == "Verified" and source_url and checked_at:
            final_status = "Verified"

        elif status == "Missing" and checked_at:
            final_status = "Missing"

        else:
            final_status = "Unverified"

        results[key] = {
            "label": label,
            "status": final_status,
            "source_url": source_url,
            "checked_at": checked_at,
            "notes": record.get("notes", "")
        }

    return results


def get_evidence_status(project):

    details = get_evidence_details(project)

    return {
        item["label"]: item["status"]
        for item in details.values()
    }


# 6. DETECT CONFIRMED EVIDENCE GAPS

def detect_risk(project):

    risks = []

    for key, label in EVIDENCE_CHECKS.items():

        if project.get(key) is False:
            risks.append("Missing " + label)

    return risks


# 7. FIND UNVERIFIED EVIDENCE

def get_unverified_evidence(project):

    return [
        label
        for key, label in EVIDENCE_CHECKS.items()
        if project.get(key) is None
    ]


# 8. EVIDENCE GAP LEVEL


def get_risk_level(project):

    risks = detect_risk(project)
    unverified = get_unverified_evidence(project)

    if len(risks) >= 3:
        return "Many Evidence Gaps"

    elif len(risks) >= 1:
        return "Some Evidence Gaps"

    elif len(unverified) > 0:
        return "Unverified - Needs Review"

    return "No Confirmed Evidence Gaps"



# 9. RECOMMENDATION

def recommend_project(project):

    evidence, status = verify_project(project)

    # A candidate is only eligible for further research.
    # This is NOT proof that a project is safe.

    if evidence >= 75:
        return "Candidate for Further Review"

    return "Not Recommended Yet"


# 10. WEBSITE URL CHECK

def check_website(project):

    url = project.get("website_url", "")

    if not url:
        return "No Website URL Provided"

    try:
        parsed = urllib.parse.urlparse(url)

        if parsed.scheme != "https" or not parsed.hostname:
            return "Invalid Website URL"

        return "URL Format Valid - Not Independently Verified"

    except Exception:
        return "Invalid Website URL"


# 11. FINAL REPORT

def generate_report(project):

    evidence, status = verify_project(project)

    risks = detect_risk(project)
    unverified = get_unverified_evidence(project)

    print("\n========== PROJECT REPORT ==========")

    print("Project:", project.get("name", "Unknown"))
    print("GitHub Stars:", project.get("stars", 0))
    print("Evidence Score:", evidence)
    print("Evidence Status:", status)
    print("Website Status:", check_website(project))

    show_evidence_details(project)

    print("Confirmed Gaps:", risks)
    print("Unverified Items:", unverified)
    print("Gap Level:", get_risk_level(project))
    print("Recommendation:", recommend_project(project))

    print("====================================")


# 12. SAVE REPORT

def save_report(project_list):

    reports = []

    for project in project_list:

        evidence, status = verify_project(project)

        reports.append({
            "name": project.get("name", "Unknown"),
            "stars": project.get("stars", 0),
            "evidence_score": evidence,
            "evidence_status": status,
            "confirmed_gaps": detect_risk(project),
            "unverified_evidence": get_unverified_evidence(project),
            "gap_level": get_risk_level(project),
            "recommendation": recommend_project(project),
            "website_status": check_website(project)
        })

    report_path = os.environ.get(
        "REPORT_PATH",
        "/tmp/airdrop_report.json"
    )

    try:
        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(reports, file, indent=4)

        print("\nReports saved successfully!")

    except OSError as error:
        print("Report Save Error:", error)


# 13. READ REPORT

def read_report():

    report_path = os.environ.get(
        "REPORT_PATH",
        "/tmp/airdrop_report.json"
    )

    try:
        with open(report_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        print("\nSAVED REPORT")
        print("============")

        for project in data:
            print("Project:", project["name"])
            print("Evidence Score:", project["evidence_score"])
            print("Gap Level:", project["gap_level"])
            print("Unverified:", project["unverified_evidence"])
            print("Recommendation:", project["recommendation"])
            print("----------------")

    except (OSError, json.JSONDecodeError) as error:
        print("Report Read Error:", error)


# 14. DASHBOARD


def show_dashboard(project_list):

    no_gaps = 0
    some_gaps = 0
    many_gaps = 0
    unverified = 0
    candidates = 0

    for project in project_list:

        gap = get_risk_level(project)

        if gap == "No Confirmed Evidence Gaps":
            no_gaps += 1
        elif gap == "Some Evidence Gaps":
            some_gaps += 1
        elif gap == "Many Evidence Gaps":
            many_gaps += 1

        if get_unverified_evidence(project):
            unverified += 1

        if recommend_project(project) == "Candidate for Further Review":
            candidates += 1

    print("\\nAI AIRDROP HUNTER DASHBOARD")
    print("===========================")
    print("Total Projects:", len(project_list))
    print("No Confirmed Gaps:", no_gaps)
    print("Some Evidence Gaps:", some_gaps)
    print("Many Evidence Gaps:", many_gaps)
    print("Projects With Unverified Evidence:", unverified)
    print("Candidates for Further Review:", candidates)



# 15. PROJECT RANKING

def rank_projects(project_list):

    return sorted(
        project_list,
        key=lambda project: (
            verify_project(project)[0],
            project.get("stars", 0)
        ),
        reverse=True
    )


def show_ranking(project_list):

    ranked = rank_projects(project_list)

    print("\nAI AIRDROP PROJECT RANKING")
    print("==========================")

    for number, project in enumerate(ranked[:5], start=1):

        score, status = verify_project(project)

        print(
            number,
            project.get("name", "Unknown"),
            "- Evidence:",
            score,
            "- Stars:",
            project.get("stars", 0)
        )

    if ranked:
        print("\nTOP EVIDENCE SCORE:", ranked[0]["name"])


# 16. MAIN ANALYSIS

def analyze_projects(project_list):

    print("\nAI AIRDROP HUNTER AGENT")
    print("=======================")

    print("Total Projects:", len(project_list))

    ranked = rank_projects(project_list)

    for project in ranked:

        print("\nProject:", project.get("name", "Unknown"))
        print("Stars:", project.get("stars", 0))

        evidence, status = verify_project(project)

        print("Evidence Score:", evidence)
        print("Evidence Status:", status)
        print("Recommendation:", recommend_project(project))
        print("Confirmed Gaps:", detect_risk(project))
        print("Unverified:", get_unverified_evidence(project))

        generate_report(project)

    save_report(project_list)


# 17. START AGENT

if __name__ == "__main__":

    discovered_projects = discover_projects()

    analyze_projects(discovered_projects)

    show_ranking(discovered_projects)

    read_report()

    show_dashboard(discovered_projects)
