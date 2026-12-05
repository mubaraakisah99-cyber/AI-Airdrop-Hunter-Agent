# AI Airdrop Hunter Agent

An educational tool for discovering public blockchain project information and organizing evidence for human review.

## Overview

AI Airdrop Hunter Agent collects publicly available project information and highlights evidence gaps and potential risk indicators.

It does not guarantee that a project is safe, legitimate, or eligible for an airdrop.

## Gno.land Integration

This repository includes a Gno Realm:

`gno.land/r/dev/airdropregistry`

### Stored information
- Project name
- Public website
- Evidence notes

### Available functions
- `AddProject`: records public project information.
- `GetProjectCount`: returns the number of recorded projects.
- `Render`: displays the registry contents.

## Development

Run from the realm directory:

```bash
gno fmt ./...
gno lint ./...
gno test ./...
```
## Safety

- No wallet connection is required.
- No private keys or recovery phrases are collected.
- No token transfers or financial transactions are performed.
- All evidence requires human review.

## Project Status

This is an educational development project. Local tests passing does not mean the realm has been deployed to Gno.land testnet.

## License

MIT License. See the `LICENSE` file.
