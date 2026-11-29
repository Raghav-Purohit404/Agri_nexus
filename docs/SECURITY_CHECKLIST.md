# Security checklist

Status reflects code present in this repository as of 2026-11-29. “Partial” means a seam or local safeguard exists, but production controls still require deployment configuration or durable storage.

| Control | Status | Evidence and limitation |
|---|---|---|
| Authentication | Partial | API service authentication is injected through `FARM_TWIN_SERVICE_FACTORY`; the default runtime is not a production identity provider. Agent role checks live in `farm_twin/agents/governance.py`. |
| Authorization and approvals | Partial | Tool policy and approval gates exist in `farm_twin/agents`; approval persistence/secret configuration must be supplied by deployment. |
| Upload validation | Partial | API checks request size (25 MB), content type, PDF signature and text encoding. Malware scanning is an injected hook, not a bundled scanner. |
| Rate limiting | Partial | Middleware enforces a process-local request limit. It is not shared across workers or instances and needs a gateway/shared store for production. |
| Secrets | Partial | `.env.example` contains empty values. Runtime reads secrets from environment; operators must provide a secret manager, rotate credentials and avoid committing `.env` files. |
| Audit trail | Partial | Agent approval/audit records are represented in application code but storage is process-local; durable append-only retention is not configured. |
| Prompt injection | Partial | Untrusted inputs are separated and safety checks exist in agent tools; this is not a guarantee against prompt injection. Keep tools allowlisted and review every consequential output. |
| CORS | Partial | Origins are configurable through `FARM_TWIN_CORS_ORIGINS`; production must set an explicit allowlist. |
| Request correlation | Implemented | API middleware assigns/propagates request IDs for structured diagnostics. |
| Data privacy and retention | Not configured | See [PRIVACY.md](PRIVACY.md). Consent/export/delete and retention need a deployment policy and durable implementation. |

Before public deployment, close the partial controls with production identity, shared rate limiting, durable audit storage, secret-manager integration, malware scanning, and a reviewed retention schedule. HALO remains a stub and is not included as an operational service.
