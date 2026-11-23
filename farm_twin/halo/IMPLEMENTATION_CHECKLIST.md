# HALO Implementation Checklist

This checklist tracks the implementation progress of every function, class, and method in `farm_twin/halo/`.
Each item represents a stub in the codebase that currently raises `NotImplementedError`.

---

## M0: Foundation, Priors & Simulation
- [ ] `farm_twin.halo.prior.transform_to_unconstrained`
- [ ] `farm_twin.halo.prior.transform_to_constrained`
- [ ] `farm_twin.halo.prior.sample_hyperprior`
- [ ] `farm_twin.halo.prior.sample_hierarchy`
- [ ] `farm_twin.halo.prior.compute_prior_hash`
- [ ] `farm_twin.halo.context.sample_context`
- [ ] `farm_twin.halo.context.sample_weather_scenario`
- [ ] `farm_twin.halo.context.build_context_vector`
- [ ] `farm_twin.halo.obs_process.sample_observation_schedule`
- [ ] `farm_twin.halo.obs_process.simulate_observation_noise`
- [ ] `farm_twin.halo.obs_process.simulate_observation_set`
- [ ] `farm_twin.halo.sim.aquacrop_wrapper.run_aquacrop_season`
- [ ] `farm_twin.halo.sim.aquacrop_wrapper.run_aquacrop_batch`

---

## M1: PoC Baseline & Diagnostics
- [ ] `farm_twin.halo.poc_baseline.run_poc_baseline`
- [ ] `farm_twin.halo.poc_baseline.evaluate_observation_sets`
- [ ] `farm_twin.halo.poc_baseline.calibrate_cqr_poc`
- [ ] `farm_twin.halo.diagnostics.compute_sbc_ranks`
- [ ] `farm_twin.halo.diagnostics.compute_tarp_coverage`
- [ ] `farm_twin.halo.diagnostics.compute_c2st`
- [ ] `farm_twin.halo.diagnostics.compute_amortisation_gap`
- [ ] `farm_twin.halo.diagnostics.evaluate_diagnostics_suite`

---

## M2: Neural Architecture & Amortized Inference
- [ ] `farm_twin.halo.tokenizer.sinusoidal_positional_encoding`
- [ ] `farm_twin.halo.tokenizer.encode_single_token`
- [ ] `farm_twin.halo.tokenizer.tokenize_observation_set`
- [ ] `farm_twin.halo.tokenizer.mask_observations`
- [ ] `farm_twin.halo.encoder.MultiheadAttentionBlock.forward`
- [ ] `farm_twin.halo.encoder.InducedSetAttentionBlock.forward`
- [ ] `farm_twin.halo.encoder.PoolingByMultiheadAttention.forward`
- [ ] `farm_twin.halo.encoder.ContextEncoderFiLM.forward`
- [ ] `farm_twin.halo.encoder.WeatherEncoderPerceiver.forward`
- [ ] `farm_twin.halo.encoder.SetEncoder.forward`
- [ ] `farm_twin.halo.flows.SplineFlowHead.log_prob`
- [ ] `farm_twin.halo.flows.SplineFlowHead.sample`
- [ ] `farm_twin.halo.flows.SplineFlowHead.loss`
- [ ] `farm_twin.halo.flows.FlowMatchingHead.log_prob`
- [ ] `farm_twin.halo.flows.FlowMatchingHead.sample`
- [ ] `farm_twin.halo.flows.FlowMatchingHead.loss`
- [ ] `farm_twin.halo.train.train_phase`
- [ ] `farm_twin.halo.train.evaluate_sbc_early_stopping`
- [ ] `farm_twin.halo.train.run_training_pipeline`

---

## M3: Hierarchical Multi-Level Pooling
- [ ] `farm_twin.halo.hierarchy.GlobalHead.log_prob`
- [ ] `farm_twin.halo.hierarchy.GlobalHead.sample`
- [ ] `farm_twin.halo.hierarchy.hierarchical_pooling`
- [ ] `farm_twin.halo.hierarchy.compute_multilevel_loss`
- [ ] `farm_twin.halo.hierarchy.compute_partial_pooling_shrinkage`

---

## M4: Model Discrepancy & Robustness
- [ ] `farm_twin.halo.discrepancy.sample_discrepancy`
- [ ] `farm_twin.halo.discrepancy.apply_discrepancy`
- [ ] `farm_twin.halo.discrepancy.TypicalityGate.fit`
- [ ] `farm_twin.halo.discrepancy.TypicalityGate.evaluate`
- [ ] `farm_twin.halo.discrepancy.ConformalWrapper.calibrate`
- [ ] `farm_twin.halo.discrepancy.ConformalWrapper.predict_intervals`
- [ ] `farm_twin.halo.discrepancy.CrossSimulatorAudit.audit`
- [ ] `farm_twin.halo.sim.external_audit.run_wofost_subprocess`
- [ ] `farm_twin.halo.sim.external_audit.run_dssat_container`
- [ ] `farm_twin.halo.sim.external_audit.parse_external_simulation_output`

---

## M5: Sequential Experimental Design (HALO-D)
- [ ] `farm_twin.halo.design.compute_eig_bound`
- [ ] `farm_twin.halo.design.compute_evsi`
- [ ] `farm_twin.halo.design.rank_measurements_greedy`
- [ ] `farm_twin.halo.design.detect_identifiability_alerts`

---

## M6: PlotPure Sub-Pixel Operator
- [ ] `farm_twin.halo.plotpure.geometry.gaussian_psf_kernel`
- [ ] `farm_twin.halo.plotpure.geometry.rasterize_plot_mask`
- [ ] `farm_twin.halo.plotpure.geometry.compute_pixel_overlap_weights`
- [ ] `farm_twin.halo.plotpure.synth_mixtures.sample_random_plot_geometry`
- [ ] `farm_twin.halo.plotpure.synth_mixtures.mix_spectral_pixels`
- [ ] `farm_twin.halo.plotpure.temporal_prior.CropTrajectoryVAE.encode`
- [ ] `farm_twin.halo.plotpure.temporal_prior.CropTrajectoryVAE.decode`
- [ ] `farm_twin.halo.plotpure.temporal_prior.sample_prior_trajectory`
- [ ] `farm_twin.halo.plotpure.unmixing.PlotPureUnmixingNetwork.forward`
- [ ] `farm_twin.halo.plotpure.unmixing.compute_unmixing_loss`
- [ ] `farm_twin.halo.plotpure.operator.compute_vegetation_indices`
- [ ] `farm_twin.halo.plotpure.operator.estimate_pure_plot_cover`
- [ ] `farm_twin.halo.plotpure.baseline_naive.compute_naive_fcover`
- [ ] `farm_twin.halo.plotpure.baseline_naive.verify_figure_1_check`

---

## M7: Online Inference & Production Gate
- [ ] `farm_twin.halo.infer.run_inference`
- [ ] `farm_twin.halo.infer.assemble_posterior_result`
- [ ] `farm_twin.halo.registry.package_halo_artifact`
- [ ] `farm_twin.halo.registry.handoff_to_promotion_gate`
