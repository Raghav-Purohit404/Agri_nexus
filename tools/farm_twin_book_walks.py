SYSTEM_WALKS = [
("farm_twin/api/jobs.py","PostgresJobQueue","Follow claim, heartbeat and completion. The excerpt begins at the queue class. Each operation requires a caller-owned transaction."),
("farm_twin/research/snapshots.py","snapshot","Inspect the selection of eligible revisions. The as-of cutoff protects temporal evaluation."),
("farm_twin/research/adaptive_climate.py","compare_histories","Compare window-specific and common origins. Track missing years and the units of RMSE."),
("farm_twin/research/evaluation.py","paired_interval","Inspect block-level means and the seeded resampling procedure."),
("farm_twin/research/study_batch.py","run_batch","Follow checkpoint loading, execution and saved units. Check the distinction between repeated seeds and independent farms."),
("farm_twin/research/multistage.py","plan_tree","Trace input validation and the construction of shared history nodes. The excerpt shows the beginning of the solver."),
]
RESEARCH_WALKS = [
("farm_twin/research/heat.py","onset_distribution","The survival probability is multiplied by each conditional hazard. The final category preserves the right-censored tail."),
("farm_twin/research/heat.py","acquisition","Review coherent posterior branches and expected loss. The excerpt begins at the decision function."),
("farm_twin/research/multistage.py","plan_tree","The tree key is the observed history prefix. Shared keys imply a shared action variable."),
("farm_twin/research/fpo_milp.py","optimize_fpo","Trace the construction of scenario constraints and financial decisions. Inspect units before interpreting the solution."),
("farm_twin/research/quantum_models.py","mps_table","The tensor train uses sequential singular value decompositions. Squared amplitudes are normalized after reconstruction."),
("farm_twin/research/evaluation.py","holm","The step-down adjustment controls a family of comparisons under the stated testing procedure."),
("farm_twin/research/study_batch.py","load_checkpoint","Verify the configuration, unit order and result digest before reusing completed work."),
]
