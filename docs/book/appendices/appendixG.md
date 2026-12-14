# Appendix G — FAQ and common misconceptions

## Questions students and reviewers often ask

### Can I treat a model output as a measurement?

No. Preserve the model-predicted provenance category and uncertainty. Source imagery or a weather provider measurement may be measured/imported, while a plot cover estimate derived from them remains an estimate or model prediction according to its method.

### Does passing the golden wheat fixture validate all crops?

No. It validates a named implementation path against a specific wheat fixture, initial condition, weather and tolerance. Other crop parameterizations need their own evidence. Placeholder crop parameters should remain visibly unvalidated.

### Does a calibrated posterior prove the crop simulator is right?

No. SBC checks an inference procedure under its own prior and simulator. Independent field observations are needed to evaluate whether the model represents reality.

### Can I use a free quantum cloud plan to generate realistic farm examples?

It can run small circuits and teach measurement behavior. It does not encode agricultural realism. Only a validated, documented data-generating process can support claims about synthetic farm data.

### Why not replace slow simulation with an emulator immediately?

An emulator is an approximation and must pass a support-aware promotion gate against the reference engine on independent blocks. The current project status is NOT PROMOTED.

### What does a project status of tested mean?

It means the named tests actually ran and passed. It does not imply database integration, external validation, experimental validation, or deployment readiness. Always read the evidence note and date.

### Why are plots smaller than pixels a special case?

A pixel may mix the plot with neighboring cover and sensor response. Plot geometry, georegistration and mixture uncertainty must be modeled; screen location is not a geographic coordinate.

### When should the system abstain?

When evidence is missing, support checks fail, a model is not validated for the intended use, or uncertainty makes the decision unsafe. An abstention is preferable to a fabricated point recommendation.

### What is the safest way to compare architectures?

Use the same frozen cohort, preprocessing, tuning budget, blocked splits, metrics and resource accounting. Include simple baselines and negative controls.

### Which current limits should be checked before using a cloud service?

Re-read the provider's official pricing and plan pages, check the account allowance and region, and set budget controls. Limits can change after this edition's date.

## Reviewer prompt

For any proposed claim, ask: what evidence was measured, which unit is independent, what was held out, what assumptions remain, how is provenance recorded, and what result would falsify the claim? If these answers are missing, narrow the claim and document the gap.
