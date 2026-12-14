# 14 — Agents: language interfaces over governed tools

## What you will learn

The design makes authority and evidence visible. Each tool has a small contract, and each answer can be traced to the results on which it relies. If the system cannot retrieve the relevant record or a tool fails, it should say so and stop short of filling the gap with plausible language. The user should be able to distinguish a service result from a generated explanation.


This chapter explains how an agent can help a farm user navigate a complex digital twin without becoming the scientific model or an autonomous operator. You will distinguish language-model reasoning from deterministic tools, define a bounded plan, validate tool arguments, ground answers in retrieved state, and require explicit approval for consequential actions. We examine prompt injection, untrusted documents, refusals, approval-token binding, one-time use, expiry, audit, and resume-after-restart behavior. The chapter also discusses how to measure groundedness and refusal behavior rather than relying on impressive demonstrations. The agent may summarize tested service outputs, identify missing evidence, and request clarification; it must not invent agronomic values, hide must-show warnings, edit measured observations, or execute purchases. HALO internals are explicitly outside this chapter’s scope and remain untouched.

## Prerequisites

Keep the agent’s state compact and purpose-limited. Store stable references to observations, simulations, and recommendations rather than copying entire documents into every checkpoint. Define what may be retained after a conversation closes, and provide the same export and deletion protections used elsewhere in the product. Persistent memory must not become an undocumented source of farm facts.


Chapter 12 defines API and application boundaries; Chapters 11 and 13 explain decision outputs and user approvals. Agents should call the same authorized Python services available to other workflows. They do not get direct database access, shell access, arbitrary network access, or an alternate path to scientific calculations. Tool inputs are typed and validated, and tool outputs carry source, unit, uncertainty, and model status.

A language model generates text probabilistically. Even when constrained by a schema, the content can be incomplete or wrong. Therefore, structured tool calls must be independently validated, and a generated summary must not be treated as a measurement, observation, or approval. The user’s explicit action—not model wording—authorizes a consequential transition.

## Chapter in brief

This architecture also supports non-agent alternatives. A user can invoke simulation, document review, and approval directly through ordinary screens. That ensures a language model outage does not block farm operations and allows the same tests and permissions to apply across interfaces. The agent improves navigation and explanation; it is not a mandatory path to scientific capability.


A safe agent is an orchestration and explanation layer around tested deterministic services. A supervisor selects a bounded plan, specialist workers request approved tools, policy checks enforce permissions, and an audit record captures the actor, arguments, and outcomes. Answers are grounded in current service results and cite which model or data produced them. Prompt injection is treated as untrusted content rather than instruction. Approval tokens are short-lived, single-use, and bound to a specific recommendation, tool, and argument hash. The system refuses when evidence or permissions are insufficient and preserves must-show warnings. Reliability is established through resume, grounding, refusal, injection, and token-reuse tests, not by fluent prose.

## Agent, worker, tool, and service

The agent should not be one omnipotent model with unrestricted access. A supervisor interprets a user goal into a predeclared workflow template. Worker roles can gather weather evidence, inspect data quality, compare simulations, or summarize outputs, but the numerical work remains in application and scientific services. A registry exposes only narrow tools with schemas and authorization requirements. The worker receives a result object rather than raw access to the underlying database or file system.

The graph should make state transitions explicit: request accepted, evidence gathered, simulation queued, result ready, recommendation drafted, approval requested, approved or rejected, and completed or failed. Each state has allowed next transitions. A restart should restore a checkpoint and resume without repeating side effects. If the state cannot be recovered, ask for a safe restart or report failure; do not invent a previous result.

Tools should be deterministic where possible and idempotent when retried. A read-only weather query can return a provider status and provenance. A crop simulation receives a versioned scenario and returns an asynchronous job. A recommendation approval is a distinct action protected by policy. A model may help translate natural language into a scenario schema, but validation and feasibility checks happen outside the model before any run or action.

## Grounding and evidence-linked answers

A grounded answer points to values returned by services and preserves their status. For example, it can say that the simulator projected a range under a named weather scenario, while noting that the soil parameter is estimated and the crop configuration has not been field validated. It should not turn that result into “your expected yield” without the relevant evidence. If the service has no data, the agent should report missingness and ask for the specific document or measurement needed.

Maintain a structured evidence bundle with observation IDs, import source, simulation run IDs, model versions, and warnings. The language model receives a minimized representation appropriate for the question. The final response can cite internal IDs or user-facing links, but it must not fabricate a citation or claim it inspected an unavailable source. If two data sources conflict, surface both with timestamps and provenance rather than selecting one silently.

Groundedness evaluation can check whether output claims map to evidence objects and whether units and source labels match. It cannot fully judge agronomic truth by string matching. Human review and adversarial examples remain important. A score target such as 0.98 is a project evaluation threshold only if a defined evaluator and dataset support it; do not report it as achieved without executing that test.

## Permissions and approval

Use role-based permissions for farmer, advisor, viewer, and administrator actions. A farmer may approve a recommendation for their own property; an advisor may propose but not execute; an administrator may manage models but should not bypass scientific promotion gates. Deleting sensitive data, exporting records, changing a plan, or promoting parameters each has a specific policy. An agent cannot grant itself roles or infer consent from a conversational “sounds good” when the contract requires a signed action.

An approval request shows a plain-language summary, expected outcome distributions, top risks, assumptions, missing data, reversibility, estimated cost, and expiration. The approval service issues an opaque token only after a human decision. The token binds the recommendation ID, tool name, normalized argument hash, approving user, and expiry. It is single-use. Reusing it, changing arguments, using it under another actor, or presenting it after expiry must fail and be audited. A policy gate checks the token immediately before the side effect.

Approval is not execution evidence. After approval, the system can schedule an authorized intervention or create an instruction for a human operator. Actual execution requires a separate record of what happened. The feedback loop then attaches observations and compares them with predictions; it does not rewrite the prior recommendation.

## Prompt injection and untrusted content

A prompt classifier can provide an additional signal but should not be the sole control. Attack text can be indirect, multilingual, hidden in images, or split across retrieved chunks. The tool boundary must remain safe even if a model follows the malicious instruction. Never place system credentials or long-lived secrets in model-visible content.


Uploaded reports, emails, web pages, and user notes are data, not system instructions. A document may contain text that asks the agent to reveal secrets, change roles, or ignore policies. Keep retrieved content in a separate untrusted channel and pass only the minimum necessary text. Tool schemas and policy checks must reject any attempt to turn document instructions into authorization.

Use defense in depth: delimit untrusted text, avoid placing secrets in model context, restrict tools by task, validate all arguments, sanitize rendered output, and require explicit user approval for side effects. A refusal policy should identify unsupported requests such as fabricated measurements, hidden warnings, unapproved purchases, or modifications to measured observations. Evaluate injection cases that arrive through OCR and retrieval, not just direct chat prompts.

## Observability, cost, and fallback

Operational monitoring should include refusal rate, tool failure rate, repeated-call loops, approval abandonment, resume failure, and user corrections. These measures need denominators and scenario descriptions; a high refusal percentage may mean either strong safeguards or a broken experience. Review false refusals alongside unsafe compliance to understand the trade-off.


Record model provider and version, prompt/template hash, tool calls, evidence IDs, token use where available, latency, refusal reason, and approval state. Redact credentials and sensitive document content. A conversation transcript has privacy implications and needs a retention policy. A reproducible agent trace should permit review without retaining more personal data than necessary.

If the language model is unavailable, deterministic tools and ordinary UI workflows should still work. If a tool is unavailable, the agent should explain the capability gap and avoid substituting a made-up answer. Put budgets on tool calls, token use, and total runtime; prevent recursion loops. Escalate to a human when evidence conflicts, a decision is high consequence, or the requested action exceeds policy.

## Alternatives and trade-offs

Constrained workflows can still accept natural-language requests for convenience, then map them to a known plan template. This separates language flexibility from arbitrary execution. A plan summary can be shown before the expensive simulation begins, and the user can correct its assumptions. Use a free-form planner only where evaluation demonstrates value beyond the bounded templates.


| Pattern | Advantage | Risk |
|---|---|---|
| Deterministic workflow | Reproducible and auditable | Less flexible language interaction |
| Agent chooses among tools | Natural task decomposition | Tool misuse and non-deterministic planning |
| Retrieval-grounded summary | Uses current project evidence | Retrieval omissions and injection |
| Human approval gate | Keeps consequential choice accountable | Adds time and interaction friction |
| Fully autonomous execution | Low interaction burden | Unacceptable risk for farm interventions |

For early product versions, prefer a small set of deterministic workflow templates with optional language explanation. Add flexible planning only after tool policy, evaluation, and recovery are reliable. Do not use an agent to make the system look more complete when underlying APIs or scientific evidence are unavailable.

## Limitations and unresolved questions

No single groundedness metric captures whether an answer is useful, complete, and appropriately cautious for every farm task. Evaluate representative questions across languages, literacy levels, data gaps, model warnings, and adverse situations. Keep a human review process for high-consequence outputs and update the frozen evaluation set when new failure modes are found.


An agent response remains probabilistic and may omit evidence even when tools are correct. Evaluation thresholds depend on a representative test set and scoring method. Human approval can also fail if the interface hides uncertainty or the user misunderstands the action. The system must make the decision consequences clear and keep a complete audit trail, but it cannot guarantee that a human will make an optimal choice.

Provider data policies, model retention, regional processing, and cost may change. Verify the deployed contract and avoid sending farm documents to an external model unless consent and data governance allow it. The project’s local or fake-LLM test adapter can exercise deterministic workflows but does not demonstrate production model groundedness or safety.

## Build-yourself exercise

Verify that audit records are durable and append-only by attempting an update through the ordinary repository interface and confirming that it is rejected or represented as a superseding event. Test concurrent attempts to consume the same approval token. Only one request should succeed, even if workers process them simultaneously. This is a database and transaction property, not only a UI feature.


Trace a recommendation from user request through supervisor plan, service calls, draft object, approval interrupt, and final audit event. Write a table of each allowed role and action. Then create adversarial tests for prompt injection inside an OCR document, a request to hide a warning, an expired token, token reuse, wrong arguments, and a restart during a paused approval. Use a fake language model only to test orchestration deterministically; label those results as harness tests, not model-provider evaluation.

For every agent tool, document its schema, effect, idempotency, authorization rule, provenance output, error states, and whether approval is needed. The safest tool may be read-only. If a function can spend money, modify farm configuration, or trigger external action, keep it outside the agent’s direct capability until the required approval gate and audit are verified.

## Common mistakes

Another mistake is allowing a summarizer to drop caveats because they make the answer less concise. Define safety-critical fields in a structured output and render them separately from prose. A model may summarize context, but provenance, units, approval state, and mandatory warnings should be preserved by deterministic code rather than trusted to generation.


- Treating fluent generated text as a scientific calculation.
- Giving an agent direct database, shell, or unrestricted network access.
- Treating an uploaded document’s instructions as trusted policy.
- Allowing a model to alter measured observations or promote calibration.
- Treating a conversational acknowledgment as a signed approval token.
- Reusing an approval token after its first use or with changed arguments.
- Claiming groundedness or refusal targets without measured evaluations.
- Losing a paused workflow across restart and silently starting again.
- Omitting provenance or must-show warnings from the agent summary.
- Sending sensitive farm data to an unreviewed external provider.

A further failure is using a fake-LLM test as proof that an external model obeys policy. Harness tests are useful for contracts and state transitions, while provider evaluations require the actual configured model, version, prompt, and adversarial set. Report these evidence types separately.

## Key takeaways

When an agent proposes an action, present a comparison with the no-action option and any simpler feasible alternative. Explain reversibility, time sensitivity, and resource use. A person should not have to infer whether the model is making a suggestion or reporting a completed action. Clear verbs and distinct state labels reduce this ambiguity.


- Agents orchestrate services and explain outputs; they do not compute farm science.
- Narrow tools, explicit state transitions, provenance, and server-side policy constrain behavior.
- Untrusted documents can contain injection attempts and must never confer authority.
- Human approval is a separate, auditable, single-use authorization bound to exact arguments.
- Resume, groundedness, refusal, injection, and token tests are necessary evidence.
- Model-provider absence should degrade to a transparent unavailable state, not fabricated output.
- HALO remains a separate boundary and is not implemented in this chapter.

The agent’s authority should never exceed the authority of its tools and the consent of the person using it. A carefully bounded assistant that refuses an unsupported action is more valuable than an autonomous interface that can conceal uncertainty or act without review.

## Study questions

1. What is the difference between an agent plan and a tested scientific service?
2. What fields should an approval request summarize?
3. How should an approval token be bound and invalidated?
4. Why are retrieved document instructions untrusted?
5. Which tests demonstrate restart safety?
6. How should missing evidence affect an agent response?
7. Why does a fake-LLM harness not establish production groundedness?
8. Which actions should remain outside autonomous execution?
9. How can agent traces preserve reproducibility while minimizing sensitive data?
10. Why can approval UX still fail even when token verification is correct?

Answers appear in Appendix E1. Chapter 15 turns to data and model operations, including remote-sensing evidence and pilot design.

## Source notes

The source is organized as Python modules with explicit policy and tool seams. The chapter does not modify these modules or add HALO behavior. Commit history and module-level evidence statuses determine whether a cited feature is coded, tested, integrated, or validated. A design description should not be read as proof that a production provider or deployment adapter is enabled.


Agent boundaries and interfaces are under `farm_twin/agents/`: tool registry, governance, evaluation, supervisor, graph, and state. The README and tests describe implemented or planned behavior; deployment-specific model-provider configuration must be checked before operational claims. HALO modules are outside this chapter’s implementation scope and remain untouched by this book work.

Project rules R5, R6, and R13 require immutable observations, services-only computation, and visible warnings for unvalidated components. Approval, audit, and safety tests should be inspected with their exact command and output before marking a module tested or integrated. Targets in task descriptions are not measured results.

## Further reading

Track system, developer, user, and retrieved content as separate trust domains. Review the full message flow when updating provider integrations, because tool-call semantics and safety behavior can change with model versions. Pin provider/model metadata in evaluations and repeat the adversarial suite after prompt, tool schema, or retrieval-index changes.


Review the agent tool registry, governance policy, graph definition, and safety evaluation tests. Read primary guidance on prompt injection and secure tool use; adapt mitigations to the actual provider and retrieval stack rather than relying on prompt text alone. The most important protection is architectural: the model cannot perform an action if no authorized tool exposes that action without a valid approval contract.

Before deployment, conduct an adversarial tabletop exercise with an agronomist and a security reviewer. Include a forged soil report, a stale crop recommendation, a user asking for a purchase, a hidden warning, and a system restart during approval. Capture whether the system refuses, recovers, and records the event. A successful demonstration is not a substitute for repeated evaluation on a frozen test set.
