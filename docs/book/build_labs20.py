"""Create the eight generic Chapter 20 milestone exercises and private checks.

All exercises are isolated in docs/book/labs. Private solutions and mutants are
written beneath the gitignored _reference directory and are never published.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LABS = ROOT / "docs/book/labs"
PRIVATE = LABS / "_reference"

CASES = {
"m0_prior_observation": {
"title":"Prior sampler and noisy observation process", "hours":"1–2 hours", "section":"§20.2 M0; Chapter 18, forward simulation",
"sig":"sample_prior_observations(n: int, rng: np.random.Generator, prior_sd: float = 1.0, noise_sd: float = 0.5) -> tuple[np.ndarray, np.ndarray]",
"shape":"returns theta and y arrays, each `(n,)`; theta ~ Normal(0, prior_sd²), y = theta + epsilon, epsilon ~ Normal(0, noise_sd²).",
"steps":"1. Validate n and positive finite scales. 2. Draw latent theta from the prior. 3. Draw independent measurement noise from the same explicit Generator. 4. Form y without changing the latent theta array. 5. Check seeded repeatability and empirical moments over a large fixed-seed sample.",
"checks":"Shape and reproducibility; invalid sizes/scales raise ValueError; with seed 410 and n=20,000, sample means are within 0.03 of zero and empirical variances are within 0.06 of 1.0 and 1.25 respectively. These are broad Monte Carlo checks, not scientific parameter estimates.",
"pitfalls":"Using global `np.random`; using one noise value for every theta; returning y in place of theta; confusing standard deviation with variance.","link":"`farm_twin/halo/prior.py::sample_hyperprior` and `farm_twin/halo/obs_process.py::simulate_observation_noise` (the toy API is not the HALO API).",
"starter":"""import numpy as np\ndef sample_prior_observations(n: int, rng: np.random.Generator, prior_sd: float = 1.0, noise_sd: float = 0.5) -> tuple[np.ndarray, np.ndarray]:\n    \"\"\"Return latent theta and noisy y, both float arrays of shape (n,).\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\ndef sample_prior_observations(n,rng,prior_sd=1.,noise_sd=.5):\n if not isinstance(n,int) or n<=0 or not np.isfinite([prior_sd,noise_sd]).all() or prior_sd<=0 or noise_sd<=0: raise ValueError('invalid prior or noise')\n theta=rng.normal(0,prior_sd,n);epsilon=rng.normal(0,noise_sd,n);return theta,theta+epsilon\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import sample_prior_observations\ndef test_seeded_shapes_and_moments():\n a=sample_prior_observations(20000,np.random.default_rng(410)); b=sample_prior_observations(20000,np.random.default_rng(410)); assert all(x.shape==(20000,) for x in a); assert all(np.array_equal(x,y) for x,y in zip(a,b)); theta,y=a; assert abs(theta.mean())<.03 and abs(theta.var()-1)<.06 and abs(y.var()-1.25)<.06\ndef test_invalid_inputs():\n with pytest.raises(ValueError): sample_prior_observations(0,np.random.default_rng(1))\n with pytest.raises(ValueError): sample_prior_observations(3,np.random.default_rng(1),noise_sd=0)\n""",
"mutant":"""import numpy as np\ndef sample_prior_observations(n,rng,prior_sd=1.,noise_sd=.5):\n theta=rng.normal(0,prior_sd,n); return theta,theta.copy()\n""",
"hints":"1. Use the caller-owned generator for both independent draws.\n2. `y = theta + rng.normal(0, noise_sd, size=n)`.\n3. Outline: validate; draw theta; draw epsilon; return theta, theta + epsilon.\n"},
"m1_summary_npe_sbc": {
"title":"Fixed-summary posterior estimator and SBC", "hours":"2 hours", "section":"§20.2 M1; Chapter 18, posterior evaluation",
"sig":"posterior_samples(observation: float, n_samples: int, rng: np.random.Generator, prior_sd: float = 1.0, noise_sd: float = 0.5) -> np.ndarray; sbc_rank(truth: float, draws: np.ndarray) -> int",
"shape":"scalar observation and positive n; posterior samples `(n_samples,)`; rank is an integer in `[0, n_samples]`. This conjugate estimator is an analytic fixed-summary baseline, not a trained neural network.",
"steps":"1. Derive posterior precision as prior precision plus observation precision. 2. Derive its mean as posterior variance times precision-weighted prior and observation means. 3. Draw with the explicit RNG. 4. Compute tie-safe rank as the number of posterior draws below truth plus a seeded random tie break if exact equality occurs. 5. Run a prior-predictive SBC loop and inspect rank histogram rather than a single rank.",
"checks":"For prior N(0,1), likelihood y|theta ~ N(theta,0.25), and y=1, posterior mean is 0.8 and variance 0.2. Seeded samples have the expected mean within Monte Carlo error. Rank handles below/equal/above cases and validates finite nonempty draws.",
"pitfalls":"Calling the analytic conjugate baseline a neural estimator; adding variances when computing precision; using `<=` without tie handling; interpreting one rank histogram as farm validation.","link":"`farm_twin/halo/poc_baseline.py::run_poc_baseline` and `farm_twin/halo/diagnostics.py::compute_sbc_ranks`.",
"starter":"""import numpy as np\ndef posterior_samples(observation: float, n_samples: int, rng: np.random.Generator, prior_sd: float = 1.0, noise_sd: float = 0.5) -> np.ndarray:\n    \"\"\"Sample analytic N(theta | y) for prior mean zero and known Gaussian noise.\"\"\"\n    raise NotImplementedError\ndef sbc_rank(truth: float, draws: np.ndarray) -> int:\n    \"\"\"Return the number of posterior draws strictly below truth (ties documented).\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\ndef posterior_samples(observation,n_samples,rng,prior_sd=1.,noise_sd=.5):\n if n_samples<1 or prior_sd<=0 or noise_sd<=0 or not np.isfinite([observation,prior_sd,noise_sd]).all(): raise ValueError('invalid input')\n v=1/(1/prior_sd**2+1/noise_sd**2);m=v*observation/noise_sd**2;return rng.normal(m,np.sqrt(v),n_samples)\ndef sbc_rank(truth,draws):\n d=np.asarray(draws,float)\n if d.ndim!=1 or not len(d) or not np.isfinite(d).all() or not np.isfinite(truth): raise ValueError('invalid draws')\n return int(np.sum(d<truth))\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import posterior_samples,sbc_rank\ndef test_conjugate_values_and_seed():\n v=1/(1+4); m=v*4; x=posterior_samples(1,30000,np.random.default_rng(44)); assert abs(m-.8)<1e-12 and abs(v-.2)<1e-12 and abs(x.mean()-m)<.01 and abs(x.var()-v)<.01\ndef test_rank_and_invalid():\n assert sbc_rank(2,np.array([1.,2.,3.]))==1\n with pytest.raises(ValueError): sbc_rank(1,np.array([]))\n""",
"mutant":"""import numpy as np\ndef posterior_samples(observation,n_samples,rng,prior_sd=1.,noise_sd=.5): return rng.normal(observation,noise_sd,n_samples)\ndef sbc_rank(truth,draws): return 0\n""",
"hints":"1. The fixed summary here is a single observed scalar; solve its Gaussian posterior exactly.\n2. Posterior precision is `1/prior_sd**2 + 1/noise_sd**2`.\n3. Outline: compute precision; invert; weight observation; sample; count draws below truth.\n"},
"m2_set_encoder_flow": {
"title":"Set encoder feeding a conditional density", "hours":"2–3 hours", "section":"§20.2 M2; Chapter 19, mask-aware set pooling",
"sig":"masked_mean(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray; conditional_gaussian(summary: np.ndarray, weights: np.ndarray, base_variance: float) -> tuple[np.ndarray, np.ndarray]",
"shape":"tokens `(B,N,D)`, boolean mask `(B,N)`, returns summary `(B,D)`; weights `(D,)`; conditional mean `(B,)` and variance scalar or `(B,)` with all values positive.",
"steps":"1. Validate rank and matching batch/token axes. 2. Reject a row whose valid-token count is zero. 3. Compute the sum over valid tokens divided by their count. 4. Map the summary to a conditional mean by a dot product. 5. Return a declared positive base variance and test invariance under token permutation.",
"checks":"Masked pooling is permutation invariant and ignores arbitrarily large padded values; for the provided two-token hand case, pooled vector equals the arithmetic mean. Conditional means equal the stated dot product and variance stays positive.",
"pitfalls":"Multiplying padded values before applying the mask; dividing by N rather than valid count; using a learned conditional density label for a fixed-variance linear toy.","link":"`farm_twin/halo/tokenizer.py::tokenize_observation_set`, `farm_twin/halo/encoder.py::SetEncoder.forward`, and `farm_twin/halo/flows.py::SplineFlowHead.log_prob`.",
"starter":"""import numpy as np\ndef masked_mean(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray:\n    \"\"\"Pool valid tokens from (B,N,D) into a fixed summary (B,D).\"\"\"\n    raise NotImplementedError\ndef conditional_gaussian(summary: np.ndarray, weights: np.ndarray, base_variance: float) -> tuple[np.ndarray, np.ndarray]:\n    \"\"\"Return linear conditional mean and positive variance for each batch row.\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\ndef masked_mean(tokens,mask):\n x=np.asarray(tokens,float);m=np.asarray(mask,bool)\n if x.ndim!=3 or m.shape!=x.shape[:2] or not np.isfinite(x).all() or (m.sum(1)==0).any(): raise ValueError('invalid set')\n return (x*m[...,None]).sum(1)/m.sum(1,keepdims=True)\ndef conditional_gaussian(summary,weights,base_variance):\n x=np.asarray(summary,float);w=np.asarray(weights,float)\n if x.ndim!=2 or w.shape!=(x.shape[1],) or base_variance<=0 or not np.isfinite(x).all() or not np.isfinite(w).all(): raise ValueError('invalid density inputs')\n return x@w,np.full(x.shape[0],base_variance)\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import masked_mean,conditional_gaussian\ndef test_pool_and_density():\n x=np.array([[[1.,3.],[3.,5.],[100.,100.]]]);m=np.array([[1,1,0]],bool);z=masked_mean(x,m);assert np.allclose(z,[[2,4]]);mu,v=conditional_gaussian(z,np.array([2.,-1.]),.2);assert np.allclose(mu,[0]) and np.all(v>0)\ndef test_permutation_and_empty():\n x=np.arange(24.).reshape(2,4,3);m=np.array([[1,1,0,0],[1,1,1,0]],bool);p=[2,0,3,1];assert np.allclose(masked_mean(x,m),masked_mean(x[:,p],m[:,p]))\n with pytest.raises(ValueError): masked_mean(x,np.zeros((2,4),bool))\n""",
"mutant":"""import numpy as np\ndef masked_mean(tokens,mask): return np.asarray(tokens).mean(axis=1)\ndef conditional_gaussian(summary,weights,base_variance):\n x=np.asarray(summary);return x@np.asarray(weights),np.full(len(x),base_variance)\n""",
"hints":"1. Pool only what the mask marks as valid.\n2. Divide the masked sum by each row's valid count, not the padded width.\n3. Outline: validate; count; masked sum / count; matrix-vector product; positive variance.\n"},
"m3_hierarchy": {
"title":"Two-level hierarchical pooling", "hours":"2 hours", "section":"§20.2 M3; Chapter 19, hierarchical partial pooling",
"sig":"pool_group_means(values: np.ndarray, variances: np.ndarray, group_ids: np.ndarray, global_mean: float, global_variance: float) -> tuple[np.ndarray, np.ndarray]",
"shape":"values and variances `(n,)`, group IDs `(n,)`; returns sorted unique group labels, posterior means, and posterior variances per group.",
"steps":"1. Validate aligned finite one-dimensional arrays and positive variances. 2. For each group, compute the precision of the global normal prior. 3. Add observation precisions and precision-weighted values. 4. Return posterior mean and reciprocal total precision. 5. Compare each result to a hand calculation and verify that noisier evidence shrinks more strongly.",
"checks":"For prior mean 0 and variance 4, one observation 10 with variance 1 yields posterior mean 8 and variance 0.8; variance 100 yields mean 10/26 and variance 100/26. Group ordering is deterministic and groups remain separate.",
"pitfalls":"Pooling all groups together; using variance where precision is needed; treating equal group IDs as evidence of actual plot exchangeability.","link":"`farm_twin/halo/hierarchy.py::hierarchical_pooling` and `compute_partial_pooling_shrinkage`.",
"starter":"""import numpy as np\ndef pool_group_means(values: np.ndarray, variances: np.ndarray, group_ids: np.ndarray, global_mean: float, global_variance: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:\n    \"\"\"Return labels, normal-normal posterior means and variances per group.\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\ndef pool_group_means(values,variances,group_ids,global_mean,global_variance):\n y=np.asarray(values,float);v=np.asarray(variances,float);g=np.asarray(group_ids)\n if y.ndim!=1 or v.shape!=y.shape or g.shape!=y.shape or not len(y) or not np.isfinite(y).all() or not np.isfinite(v).all() or (v<=0).any() or global_variance<=0: raise ValueError('invalid groups')\n labels=np.unique(g);means=[];vars=[]\n for label in labels:\n  keep=g==label;p=1/global_variance+np.sum(1/v[keep]);vars.append(1/p);means.append(vars[-1]*(global_mean/global_variance+np.sum(y[keep]/v[keep])))\n return labels,np.array(means),np.array(vars)\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import pool_group_means\ndef test_closed_form_and_group_separation():\n labels,m,v=pool_group_means([10,10],[1,100],['a','b'],0,4);assert list(labels)==['a','b'];assert np.allclose(m,[8,10/26]);assert np.allclose(v,[.8,100/26])\ndef test_invalid_variance():\n with pytest.raises(ValueError): pool_group_means([1],[0],['a'],0,1)\n""",
"mutant":"""import numpy as np\ndef pool_group_means(values,variances,group_ids,global_mean,global_variance):\n y=np.asarray(values,float);return np.unique(group_ids),np.full(len(np.unique(group_ids)),y.mean()),np.full(len(np.unique(group_ids)),y.var())\n""",
"hints":"1. Each group gets a separate posterior update from the same normal prior.\n2. Add precisions: posterior variance is `1 / (1/global_variance + sum(1/observation_variance))`.\n3. Outline: for each sorted group, sum precision and precision-times-value, then normalize.\n"},
"m4_discrepancy": {
"title":"Discrepancy injection and typicality", "hours":"2 hours", "section":"§20.2 M4; Chapter 18, model misspecification",
"sig":"inject_discrepancy(time: np.ndarray, signal: np.ndarray, bias: float = 0.0, timing_shift: float = 0.0, multiplier: float = 1.0) -> np.ndarray; typicality_score(observation: np.ndarray, center: np.ndarray, covariance: np.ndarray) -> float",
"shape":"time and signal `(n,)`, output `(n,)`; typicality inputs vector `(d,)`, center `(d,)`, covariance `(d,d)`, output nonnegative Mahalanobis distance.",
"steps":"1. Validate strictly increasing time, aligned finite signals, and a finite multiplier. 2. Apply the shift by interpolation at `time - timing_shift`, with documented endpoint behavior. 3. Apply multiplier and additive bias. 4. For typicality, solve the covariance system rather than explicitly inverting covariance. 5. Compare injected cases and distinguish score magnitude from a calibrated rejection threshold.",
"checks":"With zero shift, signal `[1,2]`, bias 1, multiplier 2 returns `[3,5]`. A unit covariance gives squared Mahalanobis distance equal to the sum of squared residuals. Singular covariance is rejected.",
"pitfalls":"Circularly rolling a signal to represent time shift; using Euclidean distance when covariance is not identity; calling raw distance a p-value or a validated typicality gate.","link":"`farm_twin/halo/discrepancy.py::sample_discrepancy`, `apply_discrepancy`, and `TypicalityGate.evaluate`.",
"starter":"""import numpy as np\ndef inject_discrepancy(time: np.ndarray, signal: np.ndarray, bias: float = 0.0, timing_shift: float = 0.0, multiplier: float = 1.0) -> np.ndarray:\n    \"\"\"Apply a transparent shift, scale, and bias to a toy signal.\"\"\"\n    raise NotImplementedError\ndef typicality_score(observation: np.ndarray, center: np.ndarray, covariance: np.ndarray) -> float:\n    \"\"\"Return squared Mahalanobis distance; reject non-positive-definite covariance.\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\ndef inject_discrepancy(time,signal,bias=0.,timing_shift=0.,multiplier=1.):\n t=np.asarray(time,float);x=np.asarray(signal,float)\n if t.ndim!=1 or x.shape!=t.shape or len(t)<2 or np.any(np.diff(t)<=0) or not np.isfinite(t).all() or not np.isfinite(x).all(): raise ValueError('invalid signal')\n return multiplier*np.interp(t-timing_shift,t,x,left=x[0],right=x[-1])+bias\ndef typicality_score(observation,center,covariance):\n r=np.asarray(observation,float)-np.asarray(center,float);c=np.asarray(covariance,float)\n if r.ndim!=1 or c.shape!=(len(r),len(r)) or not np.isfinite(r).all() or not np.isfinite(c).all(): raise ValueError('invalid vectors')\n try: z=np.linalg.solve(c,r)\n except np.linalg.LinAlgError as e: raise ValueError('singular covariance') from e\n return float(r@z)\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import inject_discrepancy,typicality_score\ndef test_bias_scale_and_shift():\n t=np.array([0.,1.,2.]);x=np.array([1.,2.,3.]);assert np.allclose(inject_discrepancy(t,x,bias=1,multiplier=2),[3,5,7]);assert np.allclose(inject_discrepancy(t,x,timing_shift=1),[1,1,2])\ndef test_mahalanobis_and_singular():\n assert typicality_score(np.array([2.,3.]),np.zeros(2),np.eye(2))==13\n with pytest.raises(ValueError): typicality_score(np.array([1.]),np.zeros(1),np.zeros((1,1)))\n""",
"mutant":"""import numpy as np\ndef inject_discrepancy(time,signal,bias=0.,timing_shift=0.,multiplier=1.): return np.asarray(signal)+bias\ndef typicality_score(observation,center,covariance): return float(np.sum((np.asarray(observation)-center)**2))\n""",
"hints":"1. Keep bias, timing, and scale as separate injectable mechanisms.\n2. A timing shift evaluates the original signal at shifted times; a Gaussian typicality distance is `r.T @ solve(C, r)`.\n3. Outline: validate monotone time; interpolate; scale/add; solve covariance system; return quadratic form.\n"},
"m5_greedy_eig": {
"title":"Greedy expected information gain", "hours":"1–2 hours", "section":"§20.2 M5; Chapter 11, value of information",
"sig":"rank_linear_measurements(candidates: np.ndarray, parameter_covariance: np.ndarray, noise_variances: np.ndarray) -> np.ndarray",
"shape":"candidate rows `(K,D)` represent linear measurement vectors; covariance `(D,D)`; noise variances `(K,)`; returns candidate indices in descending Gaussian EIG.",
"steps":"1. Validate covariance symmetry/positive definiteness and positive observation noise. 2. For each candidate vector a, calculate projected parameter variance `a.T @ Cov @ a`. 3. Calculate scalar Gaussian mutual information `0.5*log(1 + projected_variance/noise_variance)`. 4. Sort descending with stable index tie breaking. 5. Test against hand-computed scalar candidates.",
"checks":"For unit parameter variance, candidate coefficient 1 and noise variance 1, EIG equals `0.5*log(2)`. Lower observation noise must not decrease EIG for the same candidate.",
"pitfalls":"Comparing information gain with expected utility; omitting measurement noise; ranking by variance alone when candidates have different costs (costs are intentionally outside this exercise).","link":"`farm_twin/halo/design.py::compute_eig_bound` and `rank_measurements_greedy`.",
"starter":"""import numpy as np\ndef rank_linear_measurements(candidates: np.ndarray, parameter_covariance: np.ndarray, noise_variances: np.ndarray) -> np.ndarray:\n    \"\"\"Return candidate indices in descending scalar Gaussian information gain.\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\ndef rank_linear_measurements(candidates,parameter_covariance,noise_variances):\n a=np.asarray(candidates,float);c=np.asarray(parameter_covariance,float);n=np.asarray(noise_variances,float)\n if a.ndim!=2 or c.shape!=(a.shape[1],a.shape[1]) or n.shape!=(len(a),) or (n<=0).any() or not np.isfinite(a).all() or not np.isfinite(c).all() or not np.allclose(c,c.T): raise ValueError('invalid design')\n try: np.linalg.cholesky(c)\n except np.linalg.LinAlgError as e: raise ValueError('covariance must be positive definite') from e\n eig=.5*np.log1p(np.einsum('ki,ij,kj->k',a,c,a)/n);return np.argsort(-eig,kind='stable')\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import rank_linear_measurements\ndef test_hand_information_and_order():\n a=np.array([[1.],[2.]]);order=rank_linear_measurements(a,np.array([[1.]]),np.array([1.,1.]));assert np.array_equal(order,[1,0]);assert np.isclose(.5*np.log1p(1),.5*np.log(2))\ndef test_reject_bad_noise():\n with pytest.raises(ValueError): rank_linear_measurements(np.ones((1,1)),np.eye(1),np.array([0.]))\n""",
"mutant":"""import numpy as np\ndef rank_linear_measurements(candidates,parameter_covariance,noise_variances): return np.arange(len(candidates))\n""",
"hints":"1. Information depends on the uncertainty seen through the candidate measurement direction.\n2. Scalar Gaussian EIG is `0.5*log1p(a.T @ C @ a / noise_variance)`.\n3. Outline: validate; project covariance; compute EIG; stable descending argsort.\n"},
"m6_nnls_unmixing": {
"title":"Non-negative mixed-pixel unmixing", "hours":"1–2 hours", "section":"§20.2 M6; Chapter 19, mixed-modality evidence",
"sig":"unmix_nonnegative(spectrum: np.ndarray, endmembers: np.ndarray) -> tuple[np.ndarray, float]",
"shape":"spectrum `(bands,)`; endmembers `(bands, components)`; returns nonnegative abundances `(components,)` and residual L2 norm. Abundances are not constrained to sum to one by this NNLS exercise.",
"steps":"1. Validate finite arrays with matching band dimension and at least one component. 2. Solve `min ||E a - x||₂` subject to `a >= 0` using SciPy's established NNLS routine. 3. Recompute residual from returned coefficients. 4. Check exact synthetic mixture and non-negativity. 5. State that this toy does not handle atmospheric correction, endmember uncertainty, or plot PSF geometry.",
"checks":"A synthetic mixture built as E@[0.25, 0.75] is recovered within numerical tolerance when endmembers are independent. Coefficients are nonnegative and reported residual equals direct reconstruction error.",
"pitfalls":"Unconstrained least squares can create negative cover; forcing abundances to sum to one changes the NNLS contract; treating a mixed 10 m pixel as a pure plot measurement.","link":"`farm_twin/halo/plotpure/unmixing.py::PlotPureUnmixingNetwork.forward` and `compute_unmixing_loss`.",
"starter":"""import numpy as np\ndef unmix_nonnegative(spectrum: np.ndarray, endmembers: np.ndarray) -> tuple[np.ndarray, float]:\n    \"\"\"Return nonnegative least-squares coefficients and reconstruction residual.\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import numpy as np\nfrom scipy.optimize import nnls\ndef unmix_nonnegative(spectrum,endmembers):\n x=np.asarray(spectrum,float);e=np.asarray(endmembers,float)\n if x.ndim!=1 or e.ndim!=2 or e.shape[0]!=len(x) or e.shape[1]<1 or not np.isfinite(x).all() or not np.isfinite(e).all(): raise ValueError('invalid spectra')\n a,res=nnls(e,x);return a,float(np.linalg.norm(e@a-x))\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import unmix_nonnegative\ndef test_exact_mixture_and_residual():\n e=np.array([[1.,0.],[0.,1.],[1.,1.]]);truth=np.array([.25,.75]);a,r=unmix_nonnegative(e@truth,e);assert np.allclose(a,truth,atol=1e-10) and r<1e-10 and np.all(a>=0);a,_=unmix_nonnegative(np.array([.1,1.]),np.array([[1.,1.],[0.,1.]]));assert np.all(a>=0)\ndef test_invalid_shapes():\n with pytest.raises(ValueError): unmix_nonnegative(np.ones(2),np.ones((3,1)))\n""",
"mutant":"""import numpy as np\ndef unmix_nonnegative(spectrum,endmembers):\n a=np.linalg.lstsq(endmembers,spectrum,rcond=None)[0];return a,float(np.linalg.norm(endmembers@a-spectrum))\n""",
"hints":"1. The lower bound on every coefficient is part of the optimization problem.\n2. `scipy.optimize.nnls(E, x)` solves the nonnegative least-squares objective.\n3. Outline: validate; solve; reconstruct E@a; return a and its L2 residual.\n"},
"m7_integration_harness": {
"title":"Integration harness and protocols", "hours":"1–2 hours", "section":"§20.2 M7; Chapter 16, reproducible verification",
"sig":"run_toy_protocols(prior_sampler: Callable, simulator: Callable, diagnostic: Callable, seed: int) -> dict[str, object]",
"shape":"returns a JSON-serializable report containing seed, prior draw hash, simulation count, diagnostic value, and status `TESTED_SYNTHETIC_ONLY`; this lab cannot return a promotion decision.",
"steps":"1. Create an explicit Generator from the supplied seed. 2. Call the prior sampler with that generator. 3. Pass its result to the simulator. 4. Pass truth and simulated evidence to the diagnostic. 5. Hash canonical serialized inputs and emit a structured report. 6. Propagate failures and never convert them into success status.",
"checks":"Repeated seed and deterministic callbacks give identical hashes/reports; a different seed changes the draw hash. Exceptions propagate. Status remains synthetic-only and contains no promotion field.",
"pitfalls":"Hashing repr strings with unstable addresses; swallowing callback errors; writing status `PROMOTED` from a test harness; confusing reproducibility with validity.","link":"`farm_twin/halo/infer.py::run_inference`, `registry.py::package_halo_artifact`, and `handoff_to_promotion_gate`.",
"starter":"""from collections.abc import Callable\ndef run_toy_protocols(prior_sampler: Callable, simulator: Callable, diagnostic: Callable, seed: int) -> dict[str, object]:\n    \"\"\"Run deterministic generic callbacks and return a synthetic-only report.\"\"\"\n    raise NotImplementedError\n""",
"reference":"""import hashlib,json\nimport numpy as np\ndef run_toy_protocols(prior_sampler,simulator,diagnostic,seed):\n if not isinstance(seed,int): raise ValueError('seed must be an integer')\n rng=np.random.default_rng(seed);theta=prior_sampler(rng);obs=simulator(theta,rng);score=diagnostic(theta,obs)\n payload=json.dumps(np.asarray(theta).tolist(),sort_keys=True,separators=(',',':'),allow_nan=False).encode()\n return {'seed':seed,'prior_sha256':hashlib.sha256(payload).hexdigest(),'simulation_count':1,'diagnostic':float(score),'status':'TESTED_SYNTHETIC_ONLY'}\n""",
"test":"""import numpy as np\nimport pytest\nfrom lab_solution import run_toy_protocols\ndef callbacks():\n return (lambda rng:rng.normal(size=2),lambda t,r:t+r.normal(size=2),lambda t,x:np.mean((x-t)**2))\ndef test_determinism_and_guardrail():\n c=callbacks();a=run_toy_protocols(*c,seed=4);b=run_toy_protocols(*callbacks(),seed=4);assert a==b and a['status']=='TESTED_SYNTHETIC_ONLY' and 'promotion' not in a;assert a['prior_sha256']!=run_toy_protocols(*callbacks(),seed=5)['prior_sha256']\ndef test_failure_propagates():\n c=callbacks();c=(c[0],lambda *args:(_ for _ in ()).throw(RuntimeError('stop')),c[2])\n with pytest.raises(RuntimeError): run_toy_protocols(*c,seed=1)\n""",
"mutant":"""def run_toy_protocols(prior_sampler,simulator,diagnostic,seed): return {'seed':seed,'prior_sha256':'0'*64,'simulation_count':0,'diagnostic':0.,'status':'PROMOTED'}\n""",
"hints":"1. Keep orchestration separate from each callback's scientific implementation.\n2. Canonical JSON plus SHA-256 gives a stable content hash for simple numeric fixtures.\n3. Outline: seeded RNG; prior; simulator; diagnostic; canonical hash; synthetic-only report.\n"},
}

def main() -> None:
    PRIVATE.mkdir(exist_ok=True)
    for slug, d in CASES.items():
        lab = LABS / f"lab20_{slug}"
        lab.mkdir(parents=True, exist_ok=True)
        name = f"lab20_{slug}"
        readme = f"""# Lab 20.{slug.split('_')[0].upper()} — {d['title']}

**Goal and learning:** build a generic, testable analogue of {d['title'].lower()}. Estimated time: {d['hours']}. Prerequisites: NumPy arrays, probability, and pytest. Re-read {d['section']}. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `{d['sig']}`. Contract and shapes: {d['shape']}

## Steps

{d['steps']}

## Graded hints

{d['hints']}

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/{name}/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. {d['checks']} The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

{d['pitfalls']} A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for {d['link']} It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
"""
        (lab / "README.md").write_text(readme, encoding="utf-8")
        (lab / "starter.py").write_text(d["starter"], encoding="utf-8")
        (lab / "test_lab.py").write_text(d["test"], encoding="utf-8")
        (lab / "hints.md").write_text(d["hints"], encoding="utf-8")
        (PRIVATE / f"{name}.py").write_text(d["reference"], encoding="utf-8")
        (PRIVATE / f"{name}_wrong.py").write_text(d["mutant"], encoding="utf-8")
    from upgrade_lab20_m1 import apply

    apply()
    from upgrade_lab20_m2 import apply as upgrade_m2

    upgrade_m2()
    # The publisher appends hints.md as a distinct callout; do not duplicate
    # the same graded hints inline in each learner README.
    for lab in LABS.glob("lab20_*"):
        readme = lab / "README.md"
        text = readme.read_text(encoding="utf-8")
        start = text.find("## Graded hints\n")
        if start >= 0:
            end = text.find("\n## ", start + 1)
            if end < 0:
                text = text[:start]
            else:
                text = text[:start] + text[end + 1 :]
            readme.write_text(text, encoding="utf-8")
    print(f"Created {len(CASES)} Chapter 20 labs with private references and mutants")

if __name__ == "__main__":
    main()
