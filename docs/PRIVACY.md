# Privacy and data handling

This document describes the current repository behavior. It does not establish a legal retention period or substitute for an organization-specific privacy notice.

## Data and consent

Farm, plot, questionnaire, photo, and observation inputs can contain personal or commercially sensitive information. Collect only fields needed for the requested workflow. The document workflow requires explicit consent recorded in PostgreSQL before upload. Consent and withdrawal events are retained in the audit history; this is an application record, not a determination of legal sufficiency.

## Export and deletion

The authenticated API provides a durable workspace export and deletion workflow. Export includes the user's property and plot records, observations, uploaded document metadata and original bytes, consent records, and deletion state. Deletion removes documents and user payload. Properties without observations are removed; properties and plots referenced by append-only observations are retained as tombstones with location geometry and area scrubbed. Audit and consent history remain append-only. The UI explains that history remains after deletion.

## Retention and backups

No product retention period is configured in this repository. The organization deploying the system must set and publish one before collecting production data. Database backups can contain personal data; restrict access, encrypt them in transit and at rest, and apply the same approved retention and deletion schedule. Restore operations should use an isolated database and protect the dump file.

## External services and telemetry

External weather, market, and imagery providers may receive query parameters needed to fetch data. Do not send names, contact details, or raw farm records unless the provider and data flow have been reviewed. Application logs should use request IDs and avoid recording secrets, full uploaded content, or unnecessary personal data.

## Current limitations

- Append-only observations, consent history, and audit events survive deletion requests; include this behavior in applicable product notices.
- The current application stores uploaded document bytes in PostgreSQL. It does not purge backups, operating-system logs, or copies held by external providers; deployment retention and backup expiry are separate operational controls.
- Scanned PDF rasterization is unavailable. Image OCR returns low-confidence candidates requiring confirmation. Parsed values are not observations until a separately implemented, validated import workflow accepts them.
- Operational deployments must document their database, file storage, provider, and backup retention behavior and verify identity/scope before export or deletion.
