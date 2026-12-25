# PolicyPilot

Agentic RAG and knowledge-graph assistant for card-dispute rules (Reg E / Reg Z), on Azure.

## Where things are
- Plan and phase status: `docs/delivery/policypilot-delivery-plan.md`
- Requirements: `docs/product/initiative-policypilot/`
- Decisions: `docs/adr/` (append new ones; mark old ones superseded)
- Architecture: `docs/architecture/`
- Case study: `reference/p1-policypilot/` is read-only and gitignored. Never change it.

## Working rules
- Shivani configures every cloud service herself, guided one step at a time: dev in the portal, prod by running Terraform (ADR-024). Claude only runs read-only Azure checks.
- Claude handles git: branches, commits and pushes. Changes reach `main` through a pull request that Shivani merges.
- "Explain" or "tell me" means answer in chat, with no file edits.
- No secrets in the repo. Azure access uses managed identity and OIDC.
- Check library APIs in Context7 before using them.
- One epic at a time: stories, then a plan in `docs/engineering/plans/`, then test-first code, then review.
- Harborline is a fictional bank. Never use a real bank's branding (ADR-001).
