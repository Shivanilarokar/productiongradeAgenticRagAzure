# ADR-017: Interface: React web app with Entra External ID

- **Status:** Accepted
- **Date:** 2026-12-22

## Context
Analysts need a usable UI with an as-of date picker and visible citations, and access must be authenticated.

## Decision
- **Hosting:** a React (Vite) app on a Storage account **static website**, served through **Azure Front Door Standard** with a WAF policy (custom rules and rate limiting). Front Door routes `/*` to the static site and `/api/*` to the API container app.
- **Login:** **Microsoft Entra External ID** (an external tenant) through MSAL in React. FastAPI validates the JWT against the tenant's signing keys.
- **Locked-down API:** the API accepts only traffic from our Front Door profile, by checking the `X-Azure-FDID` header.

## Alternatives considered
Azure AD B2C: no longer sold to new customers since 1 May 2025. Azure Static Web Apps: a good fit for the UI, but Front Door is still needed for the API and the WAF. Front Door Premium: managed WAF rule sets and Private Link to the API, but about $330/month against about $35/month for Standard, so it's documented as the production upgrade.

## Consequences
Looks like a real product. The External ID tenant is created once in the Microsoft Entra admin center, because there's no Terraform or CLI support for creating it. The app registrations inside it can be managed with Terraform's `azuread` provider.
