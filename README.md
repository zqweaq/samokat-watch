# Samokat Watch

Hourly, read-only stock checker for **Eikosha Spirit Refill Squash** via the official Samokat MCP endpoint.

## Status

The GitHub Actions schedule is configured for once per hour. The checker is deliberately fail-closed:
- It only calls the official MCP endpoint `https://ai.samokat.ru/mcp`.
- It only invokes a product-search tool discovered from `tools/list`.
- It never edits the cart, changes addresses, places orders, or pays.
- It does not claim to scan every darkstore. MCP availability is scoped to the addresses/storefronts the account can query.

## One-time setup

1. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
2. Add `SAMOKAT_ACCESS_TOKEN` with an OAuth access token obtained through an interactive Samokat MCP login. Never commit tokens or send them in chat.
3. Run **Actions → Samokat hourly stock check → Run workflow** once to test.

**Important:** OAuth access tokens expire. This first version does not attempt to refresh tokens because Samokat's public refresh-token contract/client registration is not documented here. When the token expires, the run will fail clearly; do not paste a refresh token into the access-token secret.

## What it checks

The script discovers the MCP tools and their input schema, then tries a read-only product search using the configured query. It records the raw result as an Actions artifact and prints a concise status. If the server's tool schema does not expose a recognizable search argument, it stops rather than guessing.

## Local settings

Edit `PRODUCT_QUERY` in the workflow if the product name changes. Current target: `Eikosha Spirit Refill Squash`.

## Limits

This is a scheduled runner, not an always-on phone app. GitHub Actions may delay scheduled jobs. It cannot guarantee discovery across every Kazan darkstore unless Samokat exposes an explicit all-store search/address enumeration API.
