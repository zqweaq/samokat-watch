# Samokat Watch

Target: **Eikosha Spirit Refill Squash**. Intended check interval: once per hour. This repository contains a read-only MCP checker and a GitHub Actions schedule.

## Current status: OAuth blocks unattended execution

The official Samokat MCP uses OAuth 2.1 and its documented setup is an interactive login in a supported agent. I could verify the server URL, but could not verify a supported headless OAuth client-registration and refresh-token flow for GitHub Actions.

**Do not paste Samokat passwords, SMS codes, access tokens, or refresh tokens into chat or commit them to this repository.** A short-lived access token is not a reliable hourly credential, and this repository does not attempt to extract credentials from another app.

Until Samokat documents/supports a non-interactive OAuth flow (or provides a supported service credential), scheduled runs will stop with a clear missing-credential error. The workflow is scaffolded, not yet a working authenticated monitor.

## What is in the repo

- `.github/workflows/hourly.yml` — hourly GitHub Actions schedule and manual trigger.
- `monitor.py` — read-only MCP client. It discovers tools and calls only a product-search tool; it will not touch addresses, cart, checkout, or payment.
- `requirements.txt` — Python dependency.

## Coverage limits

MCP product search is scoped to the account's current storefront/address unless the server explicitly exposes broader search. There is no verified API here for enumerating every Kazan darkstore, so this project must not claim citywide stock coverage.

## References

- Official MCP endpoint: https://ai.samokat.ru/mcp
- Samokat MCP uses OAuth 2.1 and requires an interactive authorization step in supported agents. See the Samokat instructions at https://ai.samokat.ru.
