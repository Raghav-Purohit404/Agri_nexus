"""docs/SECURITY_CHECKLIST.md

# Security Checklist (MVP)

- **Authentication & Authorization**: Implemented via `farm_twin.agents.governance` roles. (implemented)
- **Upload size limit**: Enforced 25 MB in API (placeholder – not implemented). (not implemented)
- **Rate limiting**: Placeholder middleware present. (partial)
- **Secrets handling**: Secrets read from environment variables only. (implemented)
- **Audit logging**: Append‑only audit log in `ApprovalAuthority`. (implemented)
- **Prompt‑injection mitigation**: Text inputs sanitized in agents (placeholder). (partial)

Each item includes a marker indicating its implementation status.
"""