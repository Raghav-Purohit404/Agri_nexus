# Appendix A — Glossary

## Terms

### Amortization

Paying an upfront simulation and training cost to make repeated future inference cheaper. Valid only for contexts represented by the training distribution. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Assimilation

An update that combines observations with a model state or parameter distribution. Its meaning depends on the observation operator and uncertainty model. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Calibration

Agreement between stated uncertainty and empirical outcomes under a specified evaluation distribution. Algorithmic calibration under a simulator is not field validity. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Conformal prediction

A procedure that calibrates prediction sets or intervals from held-out residual scores under exchangeability or an appropriate blocked variant. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Digital twin

A maintained computational representation linked to an asset through data, model versions, and state updates. A simulation alone is not necessarily a digital twin. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### ET0

Reference evapotranspiration: atmospheric evaporative demand for a reference surface, commonly reported in mm/day. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### FarmState

A typed, provenance-aware representation of farm conditions at a time. It should distinguish observed, estimated and simulated quantities. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Flux

A rate of transfer across a system boundary, such as water infiltration or carbon decomposition. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Golden fixture

A named, versioned input and expected output used to detect numerical regression; it is not automatically a field validation dataset. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Identifiability

Whether available observations and model structure can distinguish parameter values or combinations. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Intervention

A management action or physical change that alters the farm state, such as irrigation or crop planting. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Likelihood

The probability density of observed data conditional on parameters, treated as a function of those parameters. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Mass balance

An accounting identity requiring initial stock plus inputs minus outputs to equal final stock within a declared tolerance. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Model discrepancy

Systematic differences between simulator output and the real process or an independent reference. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Observation operator

A mathematical mapping from latent model state to a measured quantity, including spatial, temporal and sensor response. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Provenance

Recorded origin, method, time, source and uncertainty associated with a value. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Posterior predictive check

A comparison between observed data and data simulated from posterior draws to assess model adequacy. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Sub-pixel

A target whose area is smaller than the spatial support represented by a remote-sensing pixel. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Value of information

Expected improvement in decision utility from obtaining an observation, net of costs when specified. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

### Water balance

An accounting of precipitation, irrigation, evapotranspiration, runoff, drainage and storage change. The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.

## Evidence vocabulary

Coded means source exists. Tested means named tests actually ran and passed. Integrated means the component was exercised through its intended interfaces. Validated means external evidence supports the scientific claim in a stated domain. These levels are cumulative only where the project status record explicitly says so. A project may have one function coded and tested while its larger model remains unvalidated. The labels should be tied to a dated artifact or test report, not inferred from a product screen or a successful import. Missing, estimated and model-predicted data also have distinct provenance; none can be silently upgraded to measured status.
