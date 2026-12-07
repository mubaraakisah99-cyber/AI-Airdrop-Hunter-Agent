from flask import Flask, render_template_string
import main as agent
import threading
import time
import gno_bridge

app = Flask(__name__)
CACHE_TTL = 1800
RETRY_TTL = 120

_projects_cache = []
_cache_checked_at = 0.0
_cache_lock = threading.Lock()

PAGE = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Public GitHub repository discovery and preliminary evidence tracking.">
<title>AI Airdrop Hunter Agent</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#0b1220;color:#edf2ff;font-family:Arial,sans-serif}
main{max-width:1100px;margin:auto;padding:24px 16px}
header{padding:18px 0 22px}
h1{font-size:clamp(28px,5vw,42px);margin:12px 0}
h2{font-size:21px}
.muted{color:#aab6cc;line-height:1.55}
.pill{display:inline-block;padding:6px 10px;border-radius:20px;background:#23314c;color:#cfe0ff;font-size:12px}
.stats,.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:14px}
.stat,.card{background:#131f33;border:1px solid #293750;border-radius:14px;padding:16px;min-width:0}
.stat strong{display:block;font-size:27px;margin-top:8px;overflow-wrap:anywhere}
.cards{margin-top:14px}
.card h2{font-size:19px;margin:0 0 10px;overflow-wrap:anywhere}
.line{display:flex;justify-content:space-between;gap:12px;margin:10px 0;color:#c6d1e3}
.line span:last-child{text-align:right;overflow-wrap:anywhere}
.score{font-size:22px;font-weight:bold;color:#9ed5ff}
a{color:#8fcaff;text-decoration:none}
a:hover{text-decoration:underline}
.tag{display:inline-block;margin:4px 4px 4px 0;padding:4px 8px;border-radius:8px;background:#25344d;color:#d7e4f7;font-size:12px}
.warning{border-left:3px solid #d6a84c;padding:12px;margin-top:20px;background:#1b2638;color:#dce5f3;line-height:1.55}
footer{margin-top:26px;color:#93a3bd;font-size:13px;line-height:1.5}
.empty{padding:20px;background:#131f33;border-radius:12px;color:#c6d1e3}
</style>
</head>
<body><main>
<header>
<span class="pill">EARLY DEMO · PUBLIC DATA</span>
<h1>AI Airdrop Hunter Agent</h1>
<p class="muted">A preliminary repository-discovery and evidence-tracking dashboard. It organizes public GitHub information and manually recorded evidence. It does not certify projects as safe, legitimate, or eligible for rewards.</p>
</header>

<section class="stats">
<div class="stat">Repositories scanned<strong>{{ data.project_count }}</strong></div>
<div class="stat">Projects recorded in Gno<strong>{{ data.gno_project_count }}</strong></div>
<div class="stat">Gno Connection Status<strong>{{ data.gno_status }}</strong></div>
<div class="stat">Verified evidence records<strong>{{ data.verified_evidence }}</strong></div>
<div class="stat">Missing evidence records<strong>{{ data.missing_evidence }}</strong></div>
<div class="stat">Unverified evidence records<strong>{{ data.unverified_evidence }}</strong></div>
<div class="stat">Projects with unverified items<strong>{{ data.projects_with_unverified }}</strong></div>
</section>

<h2 style="margin-top:30px">Repository candidates</h2>
<p class="muted">Sorted by manually recorded evidence completeness. GitHub stars are shown only as popularity metadata and do not affect trust or safety.</p>

{% if data.projects %}
<section class="cards">
{% for p in data.projects %}
<article class="card">
<h2>{{ p.name }}</h2>
<p class="muted">{{ p.description }}</p>
<p><span class="tag">{{ p.discovery_status }}</span></p>
{% if p.bot_matches %}
<p class="muted"><strong>Automation terms detected:</strong> {{ p.bot_matches|join(", ") }}</p>
{% endif %}
{% if p.github_url %}
<p><a href="{{ p.github_url }}" target="_blank" rel="noopener noreferrer">View GitHub repository</a></p>
{% endif %}
{% if p.website_url %}
<p><a href="{{ p.website_url }}" target="_blank" rel="noopener noreferrer">Project website link</a></p>
{% endif %}
<div class="line"><span>Evidence completeness</span><span class="score">{{ p.score }}/100</span></div>
<div class="line"><span>Evidence records</span><span>{{ p.verified_count }} verified · {{ p.missing_count }} missing · {{ p.unverified_count }} unverified</span></div>
<div class="line"><span>GitHub stars</span><span>{{ p.stars }}</span></div>
<div class="line"><span>Evidence review status</span><span>{{ p.gap_level }}</span></div>
<div class="line"><span>Next-step label</span><span>{{ p.recommendation }}</span></div>
<p class="muted"><strong>Manually recorded missing items:</strong> {{ p.gaps|join(", ") if p.gaps else "None recorded" }}</p>
<p class="muted"><strong>Unverified items:</strong> {{ p.unverified_evidence|join(", ") if p.unverified_evidence else "None" }}</p>
</article>
{% endfor %}
</section>
{% else %}
<div class="empty">No GitHub results are available at the moment. The GitHub search API may be rate-limited or temporarily unavailable. Please try again later.</div>
{% endif %}

<div class="warning"><strong>Important limitations:</strong>
Evidence completeness is not a security score or audit. “Verified” means a human-reviewed record was entered with a source and timestamp; this app does not independently validate that review. A missing or unverified item does not prove fraud. GitHub stars do not establish trustworthiness. Never enter or share wallet recovery phrases, private keys, passwords, or payment details in this app.
</div>
<footer>AI Airdrop Hunter Agent · Early Beta · Source: public GitHub repository search · Results require independent human review.</footer>
</main></body></html>
"""

def get_cached_projects():
    global _projects_cache, _cache_checked_at
    with _cache_lock:
        now = time.monotonic()
        ttl = CACHE_TTL if _projects_cache else RETRY_TTL
        if _cache_checked_at and now - _cache_checked_at < ttl:
            return list(_projects_cache)

        fresh = agent.discover_projects()
        if fresh:
            _projects_cache = fresh
        _cache_checked_at = time.monotonic()
        return list(_projects_cache)

@app.route("/")
def home():
    source_projects = get_cached_projects()
    data = agent.build_dashboard(source_projects)
    gno_count = gno_bridge.get_project_count()
    data["gno_project_count"] = gno_count

    network = gno_bridge.get_network_status()
    data["gno_network_status"] = (
        "Connected" if network["connected"] else "Not Connected"
    )
    data["gno_network"] = network["network"]

    data["gno_status"] = (
        "Realm Available" if gno_count is not None else "Realm Not Found"
    )

    return render_template_string(PAGE, data=data)

@app.route("/dapp")
def dapp():
    source_projects = get_cached_projects()
    data = agent.build_dashboard(source_projects)
    gno_count = gno_bridge.get_project_count()
    data["gno_project_count"] = gno_count

    network = gno_bridge.get_network_status()
    data["gno_network_status"] = (
        "Connected" if network["connected"] else "Not Connected"
    )
    data["gno_network"] = network["network"]

    data["gno_status"] = (
        "Realm Available" if gno_count is not None else "Realm Not Found"
    )

    return render_template_string(
        open("templates/dashboard.html", encoding="utf-8").read(),
        data=data
    )

@app.route("/health")
def health():
    return {"status": "ok", "service": "AI Airdrop Hunter Agent"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
