# Mathematical formulations

## Phenology and heat

For discrete hazard h(t), onset mass is h(t) times the product of 1-h(j) over earlier days. An interval observation contributes the log of the sum of its onset masses. Right censoring contributes log survival. Group effects use a zero-centred Gaussian penalty. Weather-stage pairing retains each weather member when sampling its conditional stage distribution.

For exposure probability p, immediate risk is min(C_false(1-p), C_miss p). A query adds its cost to the timely posterior expected risk and the late fallback risk, weighted by response probability. Logistic and isotonic maps require separate-season assessment.

## Irrigation

The scenario MILP minimizes expected weighted unmet demand plus an optional CVaR term. Each scenario and slot has a binary plot assignment, volume and deficit. Shared capacity permits at most one assigned plot. Startup consumes capacity. The first slot is shared across scenarios. Later slots assume the scenario has been fully revealed, so this is a two-stage approximation to a multistage controller. The existing daily layered water balance remains the reference for future coupling.

## FPO

The MILP selects all-or-none member advances before scenarios. Scenario inventory equals new harvest plus surviving, grade-transformed prior inventory minus sales. Transport and storage are bounded. Sale proceeds recover advances and enter cash balances only after the payment delay. The objective combines expected revenue, shortage penalties, borrowing cost and optional CVaR of revenue shortfall. Advances are integer paise. The model uses continuous kilograms and assumes scenario harvest incorporates withdrawal.

## Circuit experiments

RY rotations and CNOT permutations generate a normalized statevector distribution. The local noise model mixes it with uniform mass. Shot experiments use deterministic common random numbers and a smoothed multinomial histogram. Finite-shot optimization is noisy and convergence is not assured. The circuit budget counts objective evaluations. Classical and quantum training costs must be matched before making advantage claims.
