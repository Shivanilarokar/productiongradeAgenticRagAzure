# ADR-015: Compute: Azure Container Apps

- **Status:** Accepted
- **Date:** 2026-12-22

## Context
The API runs long agent loops, and ingestion jobs are heavy and bursty.

## Decision
One Container Apps environment (workload profiles, Consumption profile) in a VNet subnet (`/23`, delegated to `Microsoft.App/environments`).
- **API:** a container app with HTTPS ingress and HTTP scale rules, scaling to zero in dev.
- **Ingest and change releases:** an **event-driven Container Apps job**. Blob created → Event Grid → Storage queue, and a KEDA `azure-queue` scale rule starts one execution per message.
- **Releases:** multiple-revision mode with traffic splitting gives blue/green deploys and instant rollback.

## Alternatives considered
AKS: cluster to operate, far more setup. App Service: no event-driven jobs. Azure Functions: execution-time limits for agent loops on the cheaper plans.

## Consequences
No cluster or load balancer to manage. Images stay portable to AKS later. Choosing workload profiles now keeps Private Link to Front Door Premium possible later.
