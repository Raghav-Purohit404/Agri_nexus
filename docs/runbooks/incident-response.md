# Incident response runbook

## Triage

1. Create an incident record with start time, reporter, affected service/model/data window, and observed impact. Avoid copying credentials or personal data into the record.
2. Assign an incident lead and a technical owner. Classify operational, security/privacy, data integrity, or model-quality impact.
3. Preserve request IDs, application logs, model/data manifests, and relevant database state. Restrict access to the evidence.

## Contain

1. For unsafe advice or model drift, disable recommendations or route to the last approved model/manual review; follow [rollback-model.md](rollback-model.md).
2. For suspected credential exposure, revoke the affected credential and follow [rotate-secrets.md](rotate-secrets.md).
3. For suspected data exposure, restrict affected access, preserve evidence, and follow the organization’s privacy/security escalation process.
4. Do not delete or rewrite evidence during containment.

## Recover and close

1. Restore only from a verified backup using [restore.md](restore.md) into an isolated target first.
2. Validate service health, data integrity, model identity, and monitoring before reopening traffic.
3. Document timeline, scope, root cause, customer/data impact, actions, and follow-up owners. Link evidence by request ID or immutable digest.
4. Reopen affected model or data workflows only after the responsible reviewer approves.

This repository does not define an on-call roster, notification obligations, or a production incident system; deployments must supply those contacts and procedures.
