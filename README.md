# Samokat Watch

Target: **Eikosha Spirit Refill Squash**. Intended check interval: once per hour. This repository contains a read-only MCP checker and a GitHub Actions schedule.

## Current status: OAuth flow identified; user authorization still required

A no-credential discovery probe against the live Samokat endpoints succeeded on 2026-12-09. It confirmed:

- MCP resource: `https://ai.samokat.ru/mcp`
- Authorization server: `https://auth.samokat.ru`
- Protected-resource metadata advertises the four Samokat scopes, including showcase read access.
- Authorization-server metadata advertises `authorization_code` and `refresh_token` grant types.
- PKCE method `S256` is supported.
- Token endpoint authentication method `none` is supported (public client).
- `client_id_metadata_document_supported: true` is advertised.

This is promising, but it does **not** prove that an actual authorization will issue a refresh token, that refresh tokens remain valid indefinitely, or that a GitHub Actions client can complete the user's interactive login. No user authorization has been performed and no Samokat credentials are stored.

**Never paste Samokat passwords, SMS codes, access tokens, or refresh tokens into chat or commit them to this repository.** Any eventual credential must be stored only in GitHub Actions Secrets, if the supported flow permits it.

## Next implementation step

Build a minimal public OAuth client metadata document and a PKCE authorization/callback flow, then test an actual user-approved authorization. Only after confirming the token response (without exposing token values) should the hourly workflow be wired to secure secret storage and refresh handling.

## What is in the repo

- `.github/workflows/hourly.yml` — hourly GitHub Actions schedule and manual trigger.
- `monitor.py` — read-only MCP client scaffold. Its MCP protocol/tool argument handling still needs validation against an authenticated session.
- `oauth_probe.py` — no-credential OAuth discovery probe.
- `.github/workflows/oauth-probe.yml` — runs discovery and prints public metadata in the Actions log.

## Coverage limits

MCP product search is scoped to the account's current storefront/address unless the server explicitly exposes broader search. There is no verified API here for enumerating every Kazan darkstore, so this project must not claim citywide stock coverage.

## References

- MCP endpoint: https://ai.samokat.ru/mcp
- OAuth metadata endpoint: https://auth.samokat.ru/.well-known/oauth-authorization-server
- OAuth Client ID Metadata Documents: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03
