# Model rollback runbook

Use this procedure when a promoted model violates a monitored quality, safety, or calibration gate. Do not silently replace prediction history: preserve model IDs, input/data hashes, and the incident window.

1. Record the incident time, affected model/version, deployment, metric, and evidence in the incident record.
2. Stop promotion and route new predictions to the last approved model. If no approved model is available, disable model-backed recommendations and use the documented safe fallback/manual review.
3. Revert the deployment reference to the prior immutable artifact digest. Do not rebuild an old version from mutable source or a moving tag.
4. Confirm the serving process reports the prior artifact digest and that a known non-sensitive smoke request returns the expected model ID.
5. Compare recent outputs against the previous version and check error rates, calibration, and data freshness. Keep affected outputs marked for review; do not rewrite past recommendations.
6. Preserve logs, manifests, predictions, and feedback needed for investigation. Re-open promotion only after the promotion gates pass and a reviewer signs off.

Current limitation: this repository supplies gate and manifest primitives, but does not implement a production model registry, traffic router, or durable rollback controller. Apply steps through the deployment platform and record evidence externally.
