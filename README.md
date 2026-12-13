
# AI Airdrop Hunter Agent

An early-stage, read-only Web3 research dashboard for discovering public GitHub repositories and organizing project evidence.

## Project Overview

AI Airdrop Hunter Agent helps users discover potential Web3, airdrop, and testnet-related repositories. It organizes publicly available repository information and provides a dashboard for reviewing project evidence.

The goal is to make early-stage Web3 research more transparent and accessible.

## Core Features

- Discover public GitHub repositories using relevant keywords.
- Classify candidate projects using repository metadata.
- Track four evidence categories:
  - Official website
  - Official X account
  - Project documentation
  - Security review
- Separate manually verified, missing, and unverified evidence.
- Display project rankings and evidence summaries.
- Provide a dashboard with project statistics.
- Generate JSON research reports.
- Display Gno RPC connectivity information.

## Important Limitations

- Discovered repositories are candidates, not endorsements.
- GitHub stars indicate popularity, not project safety.
- Evidence completeness is not a security audit.
- A verified evidence item represents a human-entered review record, not independent verification by the application.
- Automated keyword matching may produce inaccurate classifications.
- Gno RPC connectivity does not prove that a project realm is deployed or that registry records exist.
- The current application is read-only and does not perform wallet transactions.

## Technology Stack

- Python
- Flask
- GitHub public repository search
- HTML and CSS
- Gno integration prototype

## Run Locally

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the application:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Application Routes

| Route | Purpose |
|---|---|
| `/` | Main dashboard |
| `/dapp` | Dashboard interface |
| `/health` | Basic application health |
| `/report` | Generate a JSON research report |

## Configuration

Optional environment variables:

- `GITHUB_TOKEN`: increases GitHub API request allowance.
- `GNO_RPC`: Gno RPC endpoint.
- `GNO_REALM`: Gno realm configuration.
- `REPORT_PATH`: optional report output path.

Keep all credentials private. Never commit API tokens or passwords.

## Testing

Run the Python tests:

```bash
python -m unittest discover -v
```

Compile Python files:

```bash
python -m compileall -q .
```

## Project Vision

Our vision is to improve transparency in Web3 project discovery through public data, organized evidence, and human review.

The project is being developed as an early-stage prototype, with future improvements planned for research automation, evidence tracking, and Gno ecosystem integration.

## Safety Notice

This application does not guarantee that any project is legitimate or safe.

Always conduct independent research before interacting with Web3 projects.

Never enter wallet recovery phrases, private keys, passwords, or payment information into this application.
