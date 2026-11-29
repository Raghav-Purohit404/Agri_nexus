# Privacy and data handling

This document describes the current repository behavior. It does not establish a legal retention period or substitute for an organization-specific privacy notice.

## Data and consent

Farm, plot, questionnaire, photo, and observation inputs can contain personal or commercially sensitive information. Collect only fields needed for the requested workflow. The coach consent interface records consent state in process memory; it is not durable and must not be represented as a persistent legal record.

## Export and deletion

The current repository does not provide a complete, durable user data export or deletion workflow. Operators must handle requests against the actual database, object storage, backups, and external services using approved procedures. Verify identity and scope before export or deletion, record the request, and confirm completion through the organization’s established channel.

## Retention and backups

No product retention period is configured in this repository. The organization deploying the system must set and publish one before collecting production data. Database backups can contain personal data; restrict access, encrypt them in transit and at rest, and apply the same approved retention and deletion schedule. Restore operations should use an isolated database and protect the dump file.

## External services and telemetry

External weather, market, and imagery providers may receive query parameters needed to fetch data. Do not send names, contact details, or raw farm records unless the provider and data flow have been reviewed. Application logs should use request IDs and avoid recording secrets, full uploaded content, or unnecessary personal data.

## Current limitations

- Consent and offline queue state are in-memory in the coach module.
- Durable export/delete and retention enforcement are not implemented end to end.
- Operational deployments must document their database, object storage, provider, and backup retention behavior.
