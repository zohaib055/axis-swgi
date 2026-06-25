# Axis SWGI Google Marketplace SaaS Fulfillment

Commercial Marketplace product:

```text
axis-swgi-saas.endpoints.axissystems-public.cloud.goog
```

Parked Kubernetes deployment-package draft:

```text
axis-swgi-k8s.endpoints.axissystems-public.cloud.goog
```

## Implemented Backend Surface

- Public activation landing:
  `GET /marketplace/google/activate`
- Public Marketplace token capture:
  `POST /marketplace/google/activate`
- Authenticated Axis account linking / approval:
  `POST /v1/marketplace/google/activate`
- Pub/Sub entitlement event push receiver:
  `POST /v1/marketplace/google/pubsub`
- Account visibility:
  `GET /v1/marketplace/google/accounts`
- Entitlement visibility:
  `GET /v1/marketplace/google/entitlements`

## Required Environment

```text
GOOGLE_MARKETPLACE_PRODUCT_MODE=integrated_saas
GOOGLE_MARKETPLACE_SAAS_SERVICE_NAME=axis-swgi-saas.endpoints.axissystems-public.cloud.goog
GOOGLE_MARKETPLACE_ACTIVATION_URL=https://swgi-command-center-514380078124.us-central1.run.app/marketplace/google/activate
GOOGLE_MARKETPLACE_PROVIDER_ID=<Producer Portal provider ID>
GOOGLE_MARKETPLACE_JWT_AUDIENCE=axissystems.io
GOOGLE_MARKETPLACE_PROCUREMENT_ENABLED=true
GOOGLE_MARKETPLACE_PUBSUB_TOKEN=<shared push token unless Pub/Sub OIDC is enforced upstream>
```

When `GOOGLE_MARKETPLACE_PROCUREMENT_ENABLED=false`, Command Center still stores
activation, account, entitlement, and Pub/Sub event state, but external Partner
Procurement API calls are skipped.

## SaaS Metrics

Billing rail:

- Google Cloud Marketplace handles customer purchase, subscription billing,
  private offers, plan selection, entitlement state, and usage-metered billing.
- Axis does not separately invoice Marketplace customers for the public
  subscription or public usage component.
- Enterprise Authority Domain License transactions should route through Google
  Cloud Marketplace Private Offers where appropriate.

Public Marketplace plan:

- Plan: Annual Platform Subscription.
- Pricing model: flat fee with usage.
- Monthly: $100,000/month.
- One year: $90,000/month.
- Two years: $90,000/month.
- Three years: $90,000/month.

Public usage metric:

- Metric ID: `trust_receipts`.
- Display name: Trust Receipts.
- Reporting unit: count.
- Google display unit: API Request.
- Integer reporting: yes.
- Price: $0.10 per 1,000 API Requests.
- Actual unit meaning: $0.00010 per Trust Receipt / governed allow-deny
  decision.

Billing rule:

```text
1 governed allow/deny action = 1 Trust Receipt = 1 billable event.
```

Trust Receipts are not included in the base subscription. They are always
metered unless explicitly modified in a negotiated private offer. Command Center
queues one metadata-only `trust_receipts` Marketplace usage event per Trust
Receipt using the active entitlement `usageReportingId` when available. Customer
workload payloads remain in the customer environment.

Usage reporting:

- Entitlement Pub/Sub events store the Google `usageReportingId`.
- Pending `trust_receipts` events are exposed as Service Control Operations at
  `GET /v1/marketplace/google/service-control-operations`.
- `scripts/google_marketplace_reporter.py` calls `services.check`, then
  `services.report`, and marks each usage event as `reported` or `failed`.
- Production scheduling is handled by Cloud Scheduler and Cloud Run Jobs:
  - Cloud Run Job: `swgi-marketplace-usage-reporter`.
  - Cloud Scheduler Job: `swgi-marketplace-usage-reporter-every-15m`.
  - Schedule: every 15 minutes, UTC, `*/15 * * * *`.
  - Runtime service account:
    `swgi-cloud-run@axissystems-public.iam.gserviceaccount.com`.
  - Scheduler caller service account:
    `swgi-marketplace-scheduler@axissystems-public.iam.gserviceaccount.com`.
- The reporter service account must have access to Service Control for the SaaS
  service name:
  `axis-swgi-saas.endpoints.axissystems-public.cloud.goog`.
- The Service Control operation uses:
  - `consumerId`: raw Google `usageReportingId`.
  - `metricName`: `axis-swgi-saas.endpoints.axissystems-public.cloud.goog/trust_receipts`.
  - `userLabels`: SWGI metadata-only attribution labels.

## Authority Domain Licensing

Authority Domain License is not exposed as a public plan. It remains a
negotiated Private Offer component and is a one-time upfront / prepaid
commercial component.

Pilot path:

- Authority Validation Deployment.
- Price: $50,000.
- Duration: 30 days.
- Validates deployment, enforcement behavior, allow/deny governance, and Trust
  Receipt generation.
- Does not unlock production authority-domain rights.
- Production authority-domain activation only happens after Private Offer
  approval.

Authority states:

- `PILOT_VALIDATION`
- `APPROVED_FOR_AUTHORITY_DOMAIN`
- `ACTIVE_PRODUCTION_DOMAIN`
- `EXPIRED`
- `DENIED`

Rule:

```text
Pilot validates authority. Private Offer grants authority.
```

## Deployment Assets

The Terraform module, Helm chart, and Artifact Registry images are preserved as
post-subscription customer deployment assets. They should be made available only
after SaaS entitlement activation.
