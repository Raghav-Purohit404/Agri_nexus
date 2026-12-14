# 25 — A quantum-computing research programme

## What you will learn

Quantum computing is included as a research option, not as a promised capability or shortcut for generating agronomic truth. The chapter first establishes the probability model behind a measured circuit, then distinguishes generative circuits, tensor-network models and kernel methods. It emphasizes controlled comparisons because small-data experiments are particularly vulnerable to tuning noise, encoding choices and selective reporting. Free-tier access can make introductory experiments affordable, but access limits, billing and provider terms change. The scientific question remains whether a quantum method improves a specific, held-out farm decision after all costs are counted.

This chapter explains qubits, gates, measurement, the Born rule, quantum circuit Born machines (QCBMs), matrix-product-state (MPS) Born machines, and quantum kernels. It proposes a controlled research programme for asking whether these methods improve posterior calibration or downstream decisions on small agricultural datasets. Free cloud access is a constrained way to learn and run small experiments; it is not a source of scientifically grounded synthetic farm data.

## Prerequisites

The mathematical objects in this chapter are classical complex vectors and matrices as well as quantum states. A local statevector simulator stores amplitudes and therefore grows exponentially in qubit count; a simulation result says nothing by itself about device performance. Readers should understand that encoding continuous variables into bitstrings requires choices about scaling, discretization and missing data. These preprocessing choices can dominate a small experiment. A valid study should freeze them before test evaluation and compare with classical models given the same information and tuning budget.

Read Chapters 18, 23 and 24. You need vectors, matrices, probability, basic optimization and an understanding of classical baselines. Quantum results should be evaluated on the same synthetic and held-out cases as classical methods.

<!-- section note -->

The exercises are best approached with a conventional probabilistic baseline already implemented. Without that baseline, it is impossible to determine whether a circuit adds useful representation or merely reproduces a distribution that a simple model already captures.

## Labs in this chapter

Lab 25.1 constructs and samples a small quantum circuit Born distribution on a local statevector simulator. Lab 25.2 implements a low-bond-dimension MPS sampling baseline in NumPy. Lab 25.3 constructs a quantum-kernel Gram matrix and compares an OOD score with an RBF kernel. These are educational and algorithmic exercises; they do not call a quantum device, model a farm, produce validated synthetic weather or soil, or demonstrate a quantum advantage. Their synthetic distributions are explicitly chosen by the exercise author and have no claim to represent field processes.

Labs 25.1–25.3 implement a QCBM on a local statevector simulator, a NumPy MPS Born model, and a quantum-kernel Gram matrix compared with an RBF kernel for out-of-distribution detection. Local simulation is not quantum hardware evidence.

<!-- section note -->

Use the smallest circuits and bond dimensions that pass the exercise tests, then record machine and dependency versions. Increase model size only after checking normalization and runtime. No provider credentials are needed for the local labs, and no external call is part of their success criteria.

## Chapter in brief

A qubit is a normalized complex vector $|\psi\rangle=\alpha|0\rangle+\beta|1\rangle$; measurement in the computational basis yields 0 or 1 with probabilities $|\alpha|^2$ and $|\beta|^2$. Gates are unitary transformations, while measurement is stochastic. A QCBM parameterizes a circuit and uses measured bitstrings to fit a probability distribution. An MPS represents a many-qubit state through a chain of low-rank tensors and can be simulated classically when entanglement and bond dimension remain manageable. A quantum kernel estimates feature-state overlaps for a classical learner. None of these definitions implies an advantage for small farm data. Any claim must beat strong classical baselines under matched data, compute, tuning and evaluation.

<!-- section note -->

For an agricultural application, the data-generating assumptions are the primary scientific object. A quantum sampler may be a new computational representation, but it cannot repair an invalid prior, biased field sample or incorrect observation model. Keep domain assumptions explicit and comparable across all experimental arms.

## Qubits, gates and measurement

A circuit's ideal probability distribution can be calculated exactly for small systems, which makes local simulation useful for debugging normalization and gate order. Real devices introduce gate and readout errors, and transpilation changes the executed circuit. Consequently, a hardware experiment should retain both the submitted circuit and the compiled circuit, backend identity, calibration snapshot, shots and result counts. Compare observed frequencies to an ideal distribution with uncertainty intervals rather than declaring success from a single run. The physical unit of work is affected by queue and compilation time as well as execution time.

For one qubit, $|\alpha|^2+|\beta|^2=1$. A Hadamard gate maps $|0\rangle$ to $(|0\rangle+|1\rangle)/\sqrt2$, so repeated measurement gives approximately balanced bits. A phase gate changes relative phase, which can affect later interference even though it does not change computational-basis probabilities immediately. Two-qubit entangling gates create joint distributions that cannot be represented as independent per-qubit probabilities.

For a state vector $|\psi_\phi\rangle=U_\phi|0\cdots0\rangle$, a QCBM defines $p_\phi(z)=|\langle z|\psi_\phi\rangle|^2$. The Born rule turns amplitudes into probabilities. Training can minimize a divergence or use a kernel-based objective, but finite shots add sampling noise and hardware noise changes the realized distribution. For a normalized state, probabilities sum to one; test this invariant in every simulator.

## QCBM and MPS Born machines

The QCBM and MPS models both define distributions over discrete outcomes, but their capacity and cost mechanisms differ. QCBM behavior depends on connectivity, depth, parameterization and noise; MPS behavior depends on chain structure and bond dimension. Compare parameter counts and inference cost as well as fit. For continuous targets, the encoding and decoding pipeline must be evaluated jointly with the model. A strong classical generative baseline can include mixtures, normalizing flows or other methods appropriate to the sample size; the exact set should be preregistered to avoid a weak baseline comparison.

A QCBM samples discrete outcomes directly. To model continuous agricultural variables, a separate encoding or dequantization step is required; that step can discard precision or impose arbitrary bins. Model evaluation should compare distributional fit, calibration and downstream utility, not just a training divergence. The number of qubits, circuit depth, parameter count, shots, compilation and hardware queue are all part of the compute budget.

An MPS state has the form $\psi(i_1,\ldots,i_n)=A^{[1]i_1}A^{[2]i_2}\cdots A^{[n]i_n}$ with internal bond dimension controlling representational capacity. Sequential contraction can sample outcomes and compute probabilities without representing an exponential-size vector explicitly. A classical MPS baseline is important: if it matches a small QCBM, hardware execution alone does not show a computational advantage.

## Quantum kernels

Kernel quality is a property of the complete feature map and estimation procedure. Shot noise can perturb similarity estimates, while kernel centering, regularization and threshold selection can influence downstream performance. Report the spectrum of the estimated Gram matrix and every correction applied to it. If the quantum kernel is evaluated for OOD detection, include both in-distribution calibration and multiple types of shift, with season or field blocks held out. A score improvement on one synthetic shift may reflect a chosen generator rather than a general detection capability.

A feature map $U(x)$ embeds a classical input into a quantum state. A fidelity kernel can be defined $K(x,x')=|\langle0|U(x)^\dagger U(x')|0\rangle|^2$. A classical support-vector machine or kernel method then uses the estimated Gram matrix. The experimental question is not whether the circuit produces a matrix, but whether it improves held-out prediction, calibration or an out-of-distribution gate compared with RBF and other classical kernels under matched tuning.

Kernel matrices estimated from finite shots may fail to be exactly positive semidefinite. Record symmetrization, diagonal handling, shot count and any eigenvalue correction. An OOD gate needs a threshold chosen on training/validation data and evaluated on held-out seasons; selecting it after observing test labels is leakage. A quantum kernel may simply be a complicated classical feature map on small instances.

## Free tiers and limits checked 14 December 2026

IBM's official plan documentation described the Open Plan as allowing up to 10 minutes of quantum processing time per 28-day rolling window. IBM also reported a time-limited additional allocation for some active users; eligibility and allocation change, so verify the live account and current plan documentation before scheduling. [IBM Quantum plans](https://eu-de.quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) and [IBM instances guide](https://qiskit.qotlabs.org/docs/guides/instances)

AWS's current Braket getting-started page described one hour per month of on-demand simulator time for the Free Tier, while the local SDK simulator runs on the user's own machine. Cloud services can create charges outside included allowances. Check the current pricing page, region, expiration conditions and account billing configuration before a job. [Amazon Braket getting started](https://aws.amazon.com/tr/braket/getting-started/) and [Braket pricing](https://aws.amazon.com/braket/pricing/)

These services are useful for education and small circuit experiments, with queue time, device availability, shot budgets, account conditions and pricing as constraints. Hardware access does not make a synthetic dataset scientifically valid. Do not use a quantum circuit to generate “realistic” crop, soil or weather training data unless a generative model has been specified, validated and documented; the circuit only samples the distribution encoded by its parameters.

## A–H controlled experiment design

Preregister the research question, metrics, data splits, simulator seeds and resource cap before running hardware experiments. Use the same small synthetic target for debugging, then a frozen set of real or independently generated cases only if available. All synthetic results remain labeled synthetic. Use season-blocked splits for any real observations and do not tune on test seasons.

| Arm | Method | Purpose |
|---|---|---|
| A | Empirical or Gaussian baseline | Minimum statistical reference |
| B | RBF-kernel classical model | Strong simple kernel baseline |
| C | Classical MPS Born machine | Tensor-network comparison |
| D | QCBM on local statevector | Validate circuit implementation without hardware noise |
| E | QCBM with sampled noise model | Estimate finite-shot/noise effects |
| F | Quantum hardware QCBM, if accessible within cap | Measure real execution behavior |
| G | Quantum feature-map kernel | Test kernel representation against RBF |
| H | Ablation and shuffled-label negative control | Detect leakage and spurious apparent gains |

Primary metrics should reflect the scientific target: held-out log score or proper score, calibration, interval coverage and width, OOD refusal behavior, and decision regret when a decision utility is specified. Report wall-clock time, shots, queue time, circuit depth, number of parameters, simulator time, classical optimization and all failed runs. A negative control should eliminate the apparent signal; if shuffled labels still score well, investigate leakage.

## Five proposed papers, not completed results

Each proposed study needs a decision gate before running. For example, a quantum model might need to beat a fixed classical baseline by a predeclared margin while maintaining calibration and staying within a resource cap. Report all attempted seeds and failed circuits, not only the best. Use independent dataset blocks when estimating uncertainty; repeated shots on one circuit are not independent farm observations. A paper title or experiment matrix does not imply results. If no advantage is found, a reproducible negative result with a clear domain and resource accounting remains scientifically useful.

1. **Benchmark study:** compare A–H on small calibrated distributions with matched tuning and data.
2. **Tiny-data and hardware noise:** quantify when finite-shot noise overwhelms any representational gain.
3. **Compound extremes and CVaR:** test whether a generative model improves tail-risk estimation, not only mean fit.
4. **Kernel typicality gate:** assess whether quantum kernels improve held-out OOD rejection and calibrated abstention.
5. **Reproducibility harness:** package seeds, circuits, data hashes, runtime, licence and device metadata for repeatable evaluation.

These are proposed studies. No paper result is supplied by the existence of a lab, account or simulator. Statistical analysis should include paired bootstrap intervals at the independent case/season level and a predeclared multiplicity plan. Do not select one favorable arm from eight and report it without adjustment.

## Honest expectations

A compelling advantage would require more than a lower training loss or one favorable test score. The evidence should show robust benefit over strong classical baselines across independent cases, with matched access to data and tuning, reliable uncertainty, and a practical compute or decision benefit. For farm decisions, measure downstream regret or another declared utility, not only model likelihood. Account for data encoding, hardware access, maintenance and cloud costs. Until such evidence exists, conventional CPU methods are the appropriate default for this project.

Small agricultural datasets, low qubit counts and noisy hardware make a practical quantum advantage unlikely without strong contrary evidence. Classical baselines are cheap, reproducible and often highly competitive on tabular tasks. A useful outcome can be a negative result showing that local simulation or hardware noise erases gains. The project should adopt a quantum method only if it delivers a measurable, reproducible improvement in a decision-relevant metric after paying for data encoding, shots, queue time, noise mitigation and maintenance.

## Common mistakes

Do not call synthetic samples realistic without a specified and validated target distribution. Do not claim hardware validation from local simulation or advantage from a single small benchmark. Compare against strong baselines, freeze encoding choices and retain negative controls. Record all seeds, failed runs, shots and resource use; verify current provider conditions before spending.

<!-- section note -->

Do not conflate probabilistic sampling with causal simulation. A sampler that reproduces a fitted histogram does not model the effects of irrigation, fertilizer or crop rotation unless those mechanisms and conditional variables are represented and validated. Keep decision interventions outside unsupported generative claims.

<!-- section note -->

Do not conflate probabilistic sampling with causal simulation. A sampler that reproduces a fitted histogram does not model the effects of irrigation, fertilizer or crop rotation unless those mechanisms and conditional variables are represented and validated. Keep decision interventions outside unsupported generative claims.

<!-- section note 2 -->

Also distinguish simulator complexity from quantum hardware complexity. A statevector simulator can become expensive because its memory scales exponentially, even though it executes no quantum operation. Conversely, a small hardware circuit may still be statistically uninformative because the number of shots is limited. Report the actual resource bottleneck for each arm.

## Key takeaways

The Born rule defines measured outcome probabilities, while QCBM, MPS and quantum kernels implement distinct statistical constructions. Local simulation supports algorithm development but does not validate hardware performance. Free cloud access is suitable for small experiments under a verified resource cap. Quantum-generated data inherit the assumptions of the programmed distribution and are not automatically agronomic. Adoption requires a preregistered, matched comparison against strong classical methods and a decision-relevant benefit; this project currently makes no quantum advantage claim.

- The Born rule converts quantum amplitudes into outcome probabilities.
- QCBM, MPS Born models and quantum kernels are different statistical constructions.
- Local simulation is not hardware validation or evidence of quantum advantage.
- Free-tier limits are time-sensitive and must be rechecked before use.
- Quantum-generated samples are only as meaningful as their specified and validated distribution.
- Compare against RBF and classical MPS baselines under matched evaluation.
- No quantum advantage is claimed for the Farm Twin.

<!-- section note -->

A negative result can close an expensive research direction and protect engineering time. Plan the smallest experiment that could reveal a failure, and stop if data encoding or resource use makes the intended comparison infeasible. This is a research prioritization tool, not a commitment to quantum deployment.

## Study questions

Write a minimal controlled study that could falsify a claimed benefit. Define data, encoding, classical baselines, split unit, primary metric, resource cap and negative control. Explain how many independent farm or synthetic blocks exist and how shot uncertainty differs from between-season uncertainty. Identify which device metadata would be necessary for replication and how a null result would be reported. Finally, state what evidence would be required before any quantum-generated samples could be considered useful for an agricultural model.

1. How does the Born rule define measurement probabilities?
2. Why can a phase gate matter even when it initially leaves basis probabilities unchanged?
3. What distribution does a QCBM define?
4. How does MPS bond dimension affect model capacity and simulation cost?
5. Define a fidelity quantum kernel.
6. Why compare a quantum kernel with RBF?
7. What can free cloud tiers help test, and what can they not validate?
8. Why should a quantum-generated dataset not automatically be called realistic?
9. Which negative control belongs in the A–H design?
10. What outcome would justify adopting a quantum method?

Answers are in Appendix E2. Appendices F–H provide references, common questions and lab setup.

## Source notes

Provider allocation statements are date-stamped observations from the official documentation linked in this chapter, not permanent guarantees. Recheck terms and pricing immediately before submitting a job. The proposed paper topics are research ideas, not literature findings or completed experiments. No quantum provider call or hardware run is reported by this edition.

Quantum access limits were checked against official provider documentation on 14 December 2026 and should be rechecked before use. The five study ideas are proposals, not completed publications or evidence of advantage. Project HALO contains no quantum internals.

<!-- section note -->

The links are official provider pages as checked on the date stated in the chapter. Free tiers, regional availability, account eligibility and pricing may change. Local simulator results should be reported separately from any later cloud experiment.

<!-- section note -->

The links are official provider pages as checked on the date stated in the chapter. Free tiers, regional availability, account eligibility and pricing may change. Local simulator results should be reported separately from any later cloud experiment.
