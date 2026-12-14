# Appendix E1 — Study-question answers

## Answers and reasoning

### Chapter 1

A digital twin couples a maintained state representation to evidence, models and interventions. It differs from a report because state transitions and provenance are explicit. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 2

Hierarchical calibration separates generic assumptions from regional, farm and plot evidence. A more specific level should not overwrite the generic prior without recording evidence and uncertainty. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 3

Domain entities define identity and relationships; validation rejects invalid values and missing units at boundaries. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 4

Water balance accounts for inputs, outputs and storage change. ET0 is reference atmospheric demand, while actual crop evapotranspiration depends on crop and stress. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 5

Provenance differentiates measured, imported, estimated, model-predicted and missing values. Predictions are stored separately from observations. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 6

Uncertainty should represent evidence and model variability. An interval's calibration depends on evaluation design and does not prove model correctness. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 7

Calibration updates parameters against evidence under a specified model; validation evaluates predictions against independent observations. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 8

An EnKF updates an ensemble using an approximate Kalman gain; it can fail under nonlinear/non-Gaussian assumptions or small ensembles. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 9

FastTwin is a surrogate for a simulator, not automatically a valid crop model. It needs support guards and independent promotion evidence. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 10

Season-blocked tests prevent shared seasonal conditions from leaking between training and evaluation; metrics include error, coverage and proper scores. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 11

Risk-sensitive decisions can use CVaR and value of information, but inputs, utilities and costs must be versioned and sourced. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 12

The API persists domain records through explicit repositories, validation and migrations. Integration tests exercise real database behavior. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 13

The client presents and edits data through contracts; scientific calculations stay in tested Python services. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 14

Agents may call allowlisted tools but must not compute science. Approval, audit, refusal and prompt-injection tests constrain actions. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 15

MLOps binds datasets, model artifacts, evaluation gates and provenance. Remote-sensing claims must respect pixel support and validation labels. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 16

Test results, type checks and coverage are engineering signals; they differ from integration and scientific validation. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

### Chapter 17

The commit catalogue records source changes and contemporaneous verification; it supports review, not scientific correctness. A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.

## How to use these answers

Use the answers to check the central reasoning, then compare them with the derivations and source evidence in the chapters. They are not exhaustive marking schemes. A technically correct answer can state a different implementation choice if it preserves the physical/statistical contract, provenance, reproducibility and validation requirement. Cite a source path or named reference for claims that go beyond these summaries. The questions are designed to test whether you can distinguish algorithms, evidence levels, assumptions and deployment decisions rather than recall terminology alone.
