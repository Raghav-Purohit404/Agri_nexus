# Secret rotation runbook

1. Identify the secret, consumers, owner, and rotation window. Check logs and recent access for signs of exposure.
2. Generate a new value using the deployment secret manager. Do not paste it into tickets, source files, shell history, or chat.
3. Update the secret-manager entry and roll the dependent service through its supported deployment mechanism. For provider credentials, update only the corresponding provider environment key.
4. Verify health and an authorized, non-sensitive request. Confirm the service uses the new credential without printing it.
5. Revoke the old value after all consumers have moved. If compromise is suspected, revoke immediately and accept temporary interruption if needed.
6. Record the secret name, rotation time, affected services, verifier, and outcome. Never record the value itself.

Local development can use a private, ignored `.env` file copied from `.env.example`. The example file intentionally contains empty secret values. Compose currently includes a local-only PostGIS password; replace it through deployment secret configuration before exposing the database beyond a trusted development network.
