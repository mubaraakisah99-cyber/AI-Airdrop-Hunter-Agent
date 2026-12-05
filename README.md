# AI Airdrop Hunter Agent

An early-stage public-data discovery and evidence-tracking dashboard.

## What it does
- Searches public GitHub repositories using the GitHub Search API.
- Identifies repositories that contain airdrop, testnet, rewards, or Web3 quest terms.
- Labels repositories with certain automation/farming phrases for human review.
- Tracks four evidence categories: official website, official X account, documentation, and security review.
- Shows verified, missing, and unverified evidence records separately.
- Caches GitHub search results in memory to reduce repeated API calls.

## Important limitations
- A repository match is only a candidate, not proof that a live airdrop exists.
- Automation keyword detection is a rough label and can produce false positives or false negatives.
- Evidence records are manually supplied. The app does not independently verify ownership, authenticity, or security.
- Evidence completeness is not a security audit, and this app does not certify a project as safe or legitimate.
- GitHub stars indicate popularity only; they are not used as a trust or safety measure.
- The cache is in memory and may reset when the hosting service restarts.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000`.

## Render deployment
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

An optional `GITHUB_TOKEN` environment variable can be set in the hosting dashboard to increase GitHub API request limits. Keep the token private; never commit it to the repository.

## Safety
Do not enter wallet recovery phrases, private keys, passwords, or payment information. This project only organizes public repository information and manually entered evidence.
## Gno Registry

The project includes a Gno-based registry for recording public project information.

### Registry features
- Add public project records.
- Prevent duplicate project names.
- Retrieve a project by index.
- Count recorded projects.
- Render saved records as Markdown.

### Local Gno tests

Run these commands from the `gno/airdropregistry` directory:

```bash
gno fmt ./...
gno lint ./...
gno test ./...
```
