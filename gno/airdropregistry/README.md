# AI Airdrop Hunter Agent

An educational tool for discovering public blockchain project information and organizing evidence for human review.

## Overview

AI Airdrop Hunter Agent collects publicly available project information and highlights evidence gaps and potential risk indicators.

It does not guarantee that a project is safe, legitimate, or eligible for an airdrop.

## Gno.land Integration

Realm module:

`gno.land/r/dev/airdropregistry`

Target network:

`Gno Onyx Testnet (onyx-1)`

### Stored Information

- Project name
- Public website
- Evidence notes

### Available Functions

- `AddProject`: records public project information.
- `GetProjectCount`: returns the number of recorded projects.
- `GetProject`: retrieves a project by index.
- `Render`: displays registry contents.

## Development

Run from the realm directory:

```bash
gno fmt ./...
gno lint ./...
gno test ./...

```

## Safety

- No wallet passwords or recovery phrases are collected.
- Project evidence requires human review.
- A project listing does not establish legitimacy or safety.

## Project Status

The Gno package has passed local tests.

Onyx deployment has not yet been verified. Local tests do not prove that a Realm exists on the testnet.

## License

MIT License. See the `LICENSE` file.

## Project Lookup

The registry supports searching for projects by name.

### GetProjectByName

Returns a project when its name matches the requested name.

If no matching project exists, it returns an empty Project.

Example:

```go
project := GetProjectByName("Alpha")
