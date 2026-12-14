"""Generate the shared glossary, notation, repo index and study appendices."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
APP=ROOT/"docs/book/appendices"
LABS=ROOT/"docs/book/labs"

GLOSSARY={
"Amortization":"Paying an upfront simulation and training cost to make repeated future inference cheaper. Valid only for contexts represented by the training distribution.",
"Assimilation":"An update that combines observations with a model state or parameter distribution. Its meaning depends on the observation operator and uncertainty model.",
"Calibration":"Agreement between stated uncertainty and empirical outcomes under a specified evaluation distribution. Algorithmic calibration under a simulator is not field validity.",
"Conformal prediction":"A procedure that calibrates prediction sets or intervals from held-out residual scores under exchangeability or an appropriate blocked variant.",
"Digital twin":"A maintained computational representation linked to an asset through data, model versions, and state updates. A simulation alone is not necessarily a digital twin.",
"ET0":"Reference evapotranspiration: atmospheric evaporative demand for a reference surface, commonly reported in mm/day.",
"FarmState":"A typed, provenance-aware representation of farm conditions at a time. It should distinguish observed, estimated and simulated quantities.",
"Flux":"A rate of transfer across a system boundary, such as water infiltration or carbon decomposition.",
"Golden fixture":"A named, versioned input and expected output used to detect numerical regression; it is not automatically a field validation dataset.",
"Identifiability":"Whether available observations and model structure can distinguish parameter values or combinations.",
"Intervention":"A management action or physical change that alters the farm state, such as irrigation or crop planting.",
"Likelihood":"The probability density of observed data conditional on parameters, treated as a function of those parameters.",
"Mass balance":"An accounting identity requiring initial stock plus inputs minus outputs to equal final stock within a declared tolerance.",
"Model discrepancy":"Systematic differences between simulator output and the real process or an independent reference.",
"Observation operator":"A mathematical mapping from latent model state to a measured quantity, including spatial, temporal and sensor response.",
"Provenance":"Recorded origin, method, time, source and uncertainty associated with a value.",
"Posterior predictive check":"A comparison between observed data and data simulated from posterior draws to assess model adequacy.",
"Sub-pixel":"A target whose area is smaller than the spatial support represented by a remote-sensing pixel.",
"Value of information":"Expected improvement in decision utility from obtaining an observation, net of costs when specified.",
"Water balance":"An accounting of precipitation, irrigation, evapotranspiration, runoff, drainage and storage change.",
}

def write(name:str,title:str,body:str)->None:
    (APP/f"appendix{name}.md").write_text(f"# Appendix {name} — {title}\n\n{body.strip()}\n",encoding="utf-8")

def write_glossary()->None:
    body="## Terms\n\n"
    for k,v in GLOSSARY.items(): body+=f"### {k}\n\n{v} The term should be interpreted with the units, model boundary, provenance and evidence level stated in the surrounding chapter.\n\n"
    body+="## Evidence vocabulary\n\nCoded means source exists. Tested means named tests actually ran and passed. Integrated means the component was exercised through its intended interfaces. Validated means external evidence supports the scientific claim in a stated domain. These levels are cumulative only where the project status record explicitly says so. A project may have one function coded and tested while its larger model remains unvalidated. The labels should be tied to a dated artifact or test report, not inferred from a product screen or a successful import. Missing, estimated and model-predicted data also have distinct provenance; none can be silently upgraded to measured status.\n"
    write("A","Glossary",body)

def write_notation()->None:
    body="## Shared symbols and units\n\n| Symbol | Meaning | Typical unit or note |\n|---|---|---|\n"
    rows=[("$t$","time","day or timestamp"),("$\theta$","model parameter vector","parameter-specific"),("$x$","latent state or simulator output","typed state units"),("$y$","observation","measurement-specific"),("$p(\theta)$","prior density","density in declared coordinates"),("$p(\theta|y)$","posterior density","conditional on model and evidence"),("$\sigma$","standard uncertainty","same unit as value"),("$\Sigma$","covariance matrix","products of variable units"),("$P$","precipitation","mm/day internally"),("ET_0","reference evapotranspiration","mm/day"),("$\theta_v$","volumetric soil-water content","m³/m³"),("$A$","area","m²"),("$Y$","yield","t/ha"),("$C$","carbon stock or cash flow","state explicitly"),("$EIG$","expected information gain","nats when natural log"),("$U$","utility","scenario-specific"),("$K$","kernel or Gram matrix","symmetric for standard kernels")]
    for r in rows: body+="| "+" | ".join(r)+" |\n"
    body+="\nSymbols can be reused with different meanings in different disciplines; the chapter-local definition takes precedence. Internal engineering units follow the project convention: water mm and mm/day, lengths m, area m², soil water m³/m³, temperature °C, daily radiation MJ/m²/day, yield t/ha, nutrient kg/ha, finance INR, and energy kWh. Convert only at input/output boundaries and retain original imported values with provenance. Variance uses squared units; standard deviation uses the variable's unit. Do not compare quantities with different support, depth, averaging period or crop calendar merely because their symbols match.\n"
    write("B","Notation and units",body)

def write_repo_index()->None:
    roots=[ROOT/"farm_twin",ROOT/"tools"]
    paths=sorted(p for base in roots for p in base.rglob("*.py") if "__pycache__" not in p.parts)
    body="## How to use this index\n\nThe index is generated from the current Python source tree. Each entry records actual module docstring and top-level definitions where available; it is a navigation aid, not a code review or claim that every function is implemented. To refresh, run `python docs/book/build_appendices.py`. HALO remains a stub skeleton. The source tree is grouped by file path so the reader can locate the owning module before tracing imports and tests.\n\n"
    for p in paths:
        rel=p.relative_to(ROOT).as_posix()
        try: src=p.read_text(encoding="utf-8"); tree=ast.parse(src); doc=ast.get_docstring(tree) or "No module docstring is recorded."; funcs=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
        except (UnicodeError,SyntaxError): doc="Source could not be parsed by this indexer.";funcs=[]
        purpose=" ".join(doc.split())
        if len(purpose)<30: purpose=f"The module contains {', '.join(funcs[:12]) if funcs else 'no top-level callable definitions'}; inspect its imports, types and callers for its precise role."
        names=", ".join(f"`{x}`" for x in funcs[:18]) or "no top-level class/function definitions"
        body+=f"### `{rel}`\n\n{purpose} Top-level definitions include {names}. Use `rg` for additional symbols and follow the corresponding tests; a filename alone is not evidence of behavior or maturity.\n\n"
    write("C","Repository file index",body)

def write_cheatsheet()->None:
    body="## Reproducible command patterns\n\nRun Python commands from the repository root and select the intended Python 3.11 environment explicitly when multiple interpreters are installed. `python -m pytest` uses the interpreter named by `python`; verify it with `python --version` and `python -c \"import sys; print(sys.executable)\"`. PowerShell commands below are examples; paths and service availability may differ by workstation.\n\n```powershell path=docs/book/appendices/appendixD.md illustrative\npython -m pytest -q tests/test_water_balance.py\npython -m pytest -q tests/test_crop_golden.py -k wheat\npython tools/book_lint.py docs/book/chapters/20_halo_file_by_file.md\npython tools/book_labs_check.py lab20_m0_prior_observation\npython tools/book_halo_sigs.py\npython tools/build_book.py --volume all\n```\n\n## Data and debugging workflow\n\nStart with a small named fixture, record its hash and expected units, then run the narrow test before a full suite. Use `git diff --check` for whitespace, `git status --short` before committing, and inspect generated reports before presenting a number. For PostGIS-backed tests, ensure the documented compose service is healthy; do not replace the database with a mock when the test's purpose is spatial or persistence integration. When an optional provider is unavailable, preserve an explicit unavailable status rather than fabricating a response.\n\n## Version-control commands\n\n`git log --oneline --decorate -20` shows recent summaries; `git show --stat <hash>` lists a commit's changed files; `git diff <base>..<head> -- path` compares a focused file; `git status --short` identifies uncommitted changes. Do not publish secrets from history or generated environment files. Reproducible builds should state the code commit, input hashes, random seeds and tool versions.\n\n## Model review checklist\n\nFor an equation, verify units and limiting cases. For a stochastic routine, supply a local Generator and test repeatability without asserting a guessed sample. For a spatial operation, state CRS and area support. For an optimizer, test feasibility and objective independently. For every scientific result, label whether it is unit tested, integrated, validated against a golden fixture, or externally/experimentally validated. These labels describe different evidence and should never be compressed into one generic PASS.\n"
    body+="""
## Release record template

Use this compact review before publishing a simulation result or changing a model release. Record the repository commit, working-tree state, Python version, dependency lock identity, operating system, and exact command. Identify each input bundle by a stable hash and describe its provenance category. Keep measured observations, imported records, estimates, missing values and model predictions distinguishable; include source timestamps and uncertainty where applicable. A reproducible run is one for which another maintainer can reconstruct the same inputs and configuration, not merely rerun a command against changing live data.

For a deterministic calculation, record parameter and model versions, unit conventions, boundary conditions, random seed derivation if any, and output artifact hashes. For a stochastic model, record the generator algorithm and state policy, not only one integer seed. Include attempted, completed, failed and excluded case counts. Explain exclusions before presenting a metric. If the calculation uses a golden fixture, name the fixture and state that agreement checks regression against that reference rather than field validity. If it uses external evidence, identify the validation population and whether the evaluation was independent of calibration.

Review the result by its claim type. A code claim needs a source location and tests. An integration claim needs evidence that the connected components exchanged the intended typed values. A scientific validation claim needs an external reference dataset, a defined target domain, an appropriate split and an uncertainty statement. An operational claim needs measured behavior under the described environment. Do not let one category stand in for another. A passing test suite can coexist with an unvalidated crop response or an unavailable provider.

### Pre-release checklist

- [ ] The published result has a versioned input manifest and reproducible command.
- [ ] Every value has an explicit provenance and unit; unknown values remain missing.
- [ ] Prices, tariffs and subsidies come from configurable, cited assumptions.
- [ ] Actual and simulated financial records remain separate.
- [ ] Physical balances and domain constraints are tested at the declared boundary.
- [ ] Unvalidated modules expose a warning that cannot be hidden by presentation logic.
- [ ] Calibration and test data are separated by independent season or field as required.
- [ ] The result states failures, exclusions and uncertainty rather than only a point estimate.
- [ ] Any external provider status and licence obligations are current and recorded.
- [ ] Database-backed claims were exercised against the supported database service.
- [ ] The test, type, lint and build commands actually ran on the release candidate.
- [ ] A second reviewer can trace each key number to its source artifact.

This list is a prompt for evidence collection, not a certification scheme. A checked box means that the corresponding artifact was reviewed and linked in the release notes. It does not mean that the model is generally valid or appropriate for every farm. Preserve the completed record with the release so that later changes can be compared against a known baseline.
"""
    write("D","Command and review cheat sheet",body)

ANSWERS={
"E1": {1:"A digital twin couples a maintained state representation to evidence, models and interventions. It differs from a report because state transitions and provenance are explicit.",2:"Hierarchical calibration separates generic assumptions from regional, farm and plot evidence. A more specific level should not overwrite the generic prior without recording evidence and uncertainty.",3:"Domain entities define identity and relationships; validation rejects invalid values and missing units at boundaries.",4:"Water balance accounts for inputs, outputs and storage change. ET0 is reference atmospheric demand, while actual crop evapotranspiration depends on crop and stress.",5:"Provenance differentiates measured, imported, estimated, model-predicted and missing values. Predictions are stored separately from observations.",6:"Uncertainty should represent evidence and model variability. An interval's calibration depends on evaluation design and does not prove model correctness.",7:"Calibration updates parameters against evidence under a specified model; validation evaluates predictions against independent observations.",8:"An EnKF updates an ensemble using an approximate Kalman gain; it can fail under nonlinear/non-Gaussian assumptions or small ensembles.",9:"FastTwin is a surrogate for a simulator, not automatically a valid crop model. It needs support guards and independent promotion evidence.",10:"Season-blocked tests prevent shared seasonal conditions from leaking between training and evaluation; metrics include error, coverage and proper scores.",11:"Risk-sensitive decisions can use CVaR and value of information, but inputs, utilities and costs must be versioned and sourced.",12:"The API persists domain records through explicit repositories, validation and migrations. Integration tests exercise real database behavior.",13:"The client presents and edits data through contracts; scientific calculations stay in tested Python services.",14:"Agents may call allowlisted tools but must not compute science. Approval, audit, refusal and prompt-injection tests constrain actions.",15:"MLOps binds datasets, model artifacts, evaluation gates and provenance. Remote-sensing claims must respect pixel support and validation labels.",16:"Test results, type checks and coverage are engineering signals; they differ from integration and scientific validation.",17:"The commit catalogue records source changes and contemporaneous verification; it supports review, not scientific correctness."},
"E2": {18:"SBI learns inference from simulator-generated pairs. NPE models posterior, NLE likelihood, and NRE likelihood-to-evidence ratio; calibration under a simulator does not validate it against farms.",19:"A set encoder is permutation invariant after symmetric pooling and equivariant at per-token self-attention. Masks, provenance and time must remain explicit.",20:"Chapter 20 inventories exact AST signatures and stub status. A signature is an interface contract, not evidence of a working model; HALO remains unimplemented.",21:"Training is a reproducible tuple-generation experiment. The measured reference benchmark was 2.0026 seconds per repeated 243-day call; a 10,000-season reference job was not run.",22:"EIG measures expected parameter information; EVSI values a decision improvement. Plot-level remote sensing must model mixed pixel support and uncertainty.",23:"Largest risks include absent field validation, slow reference simulation, unpromoted emulator, native-engine mismatch, small plots and HALO stubs.",24:"Choose the simplest architecture that changes a measurable outcome. Farm records, process models, ML, and platforms have different roles and can be integrated behind contracts.",25:"Born machines and quantum kernels are model classes, not proof of advantage. Free-tier access supports small learning experiments; it cannot create validated agricultural observations."}}

def write_answers(key:str)->None:
    body="## Answers and reasoning\n\n"
    for n,a in ANSWERS[key].items():
        body+=f"### Chapter {n}\n\n{a} A strong response should also name assumptions and identify what evidence would change the conclusion. Where the chapter describes a proposed component, answer in terms of intended contract and current status rather than claiming it runs.\n\n"
    body+="## How to use these answers\n\nUse the answers to check the central reasoning, then compare them with the derivations and source evidence in the chapters. They are not exhaustive marking schemes. A technically correct answer can state a different implementation choice if it preserves the physical/statistical contract, provenance, reproducibility and validation requirement. Cite a source path or named reference for claims that go beyond these summaries. The questions are designed to test whether you can distinguish algorithms, evidence levels, assumptions and deployment decisions rather than recall terminology alone.\n"
    write(key,"Study-question answers",body)

def write_F()->None:
    body="## Verified methodological sources\n\nThe following publications were checked against primary publisher or author-hosted pages during preparation. They support general methods only; they are not evidence that the Farm Twin has been validated.\n\n"
    items=[("Papamakarios, D. and Murray, I. (2016). Fast ε-free Inference of Simulation Models with Bayesian Conditional Density Estimation. NeurIPS.","https://papers.neurips.cc/paper/2016/hash/6aca97005c68f1206823815f66102863-Abstract.html"),("Talts, S. et al. (2018). Validating Bayesian Inference Algorithms with Simulation-Based Calibration. arXiv:1804.06788.","https://arxiv.org/abs/1804.06788"),("Hermans, J. et al. (2023). A Trustworthiness Measure for Posterior Estimation. arXiv:2302.03026.","https://arxiv.org/abs/2302.03026"),("Lueckmann, J.-M. et al. (2021). Benchmarking Simulation-Based Inference. AISTATS / PMLR.","https://proceedings.mlr.press/v130/lueckmann21a.html"),("Zaheer, M. et al. (2017). Deep Sets. NeurIPS.","https://papers.nips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html"),("Lee, J. et al. (2019). Set Transformer: A Framework for Attention-based Permutation-Invariant Neural Networks. ICML / PMLR.","https://proceedings.mlr.press/v97/lee19d.html"),("FAO. Crop Evapotranspiration: Guidelines for Computing Crop Water Requirements, Irrigation and Drainage Paper 56.","https://www.fao.org/4/x0490e/x0490e00.htm"),("Rothamsted Research. RothC model documentation and publications.","https://www.rothamsted.ac.uk/rothamsted-carbon-model-rothc")]
    for title,url in items: body+=f"### {title}\n\nPrimary source: [{url}]({url}). Consult the original paper or official documentation for definitions and limitations; do not cite this bibliography as project-specific validation.\n\n"
    body+="## Sources requiring verification\n\nWhere a chapter contains `[verify]`, the underlying reference or precise edition has not been confirmed in this bibliography. Do not replace it with a fabricated citation. The quantitative constants in project specs marked unverified remain unverified until a traceable source, unit interpretation and applicability check are recorded in `docs/verification_log.md`.\n"
    write("F","Verified reading list",body)

def write_G()->None:
    body="## Questions students and reviewers often ask\n\n### Can I treat a model output as a measurement?\n\nNo. Preserve the model-predicted provenance category and uncertainty. Source imagery or a weather provider measurement may be measured/imported, while a plot cover estimate derived from them remains an estimate or model prediction according to its method.\n\n### Does passing the golden wheat fixture validate all crops?\n\nNo. It validates a named implementation path against a specific wheat fixture, initial condition, weather and tolerance. Other crop parameterizations need their own evidence. Placeholder crop parameters should remain visibly unvalidated.\n\n### Does a calibrated posterior prove the crop simulator is right?\n\nNo. SBC checks an inference procedure under its own prior and simulator. Independent field observations are needed to evaluate whether the model represents reality.\n\n### Can I use a free quantum cloud plan to generate realistic farm examples?\n\nIt can run small circuits and teach measurement behavior. It does not encode agricultural realism. Only a validated, documented data-generating process can support claims about synthetic farm data.\n\n### Why not replace slow simulation with an emulator immediately?\n\nAn emulator is an approximation and must pass a support-aware promotion gate against the reference engine on independent blocks. The current project status is NOT PROMOTED.\n\n### What does a project status of tested mean?\n\nIt means the named tests actually ran and passed. It does not imply database integration, external validation, experimental validation, or deployment readiness. Always read the evidence note and date.\n\n### Why are plots smaller than pixels a special case?\n\nA pixel may mix the plot with neighboring cover and sensor response. Plot geometry, georegistration and mixture uncertainty must be modeled; screen location is not a geographic coordinate.\n\n### When should the system abstain?\n\nWhen evidence is missing, support checks fail, a model is not validated for the intended use, or uncertainty makes the decision unsafe. An abstention is preferable to a fabricated point recommendation.\n\n### What is the safest way to compare architectures?\n\nUse the same frozen cohort, preprocessing, tuning budget, blocked splits, metrics and resource accounting. Include simple baselines and negative controls.\n\n### Which current limits should be checked before using a cloud service?\n\nRe-read the provider's official pricing and plan pages, check the account allowance and region, and set budget controls. Limits can change after this edition's date.\n\n## Reviewer prompt\n\nFor any proposed claim, ask: what evidence was measured, which unit is independent, what was held out, what assumptions remain, how is provenance recorded, and what result would falsify the claim? If these answers are missing, narrow the claim and document the gap.\n"
    write("G","FAQ and common misconceptions",body)

def write_H()->None:
    labdirs=sorted(p for p in LABS.glob("lab*_*" ) if p.is_dir() and p.name!="_reference")
    body="## Python environment and commands\n\nThe core project targets Python 3.11. Confirm the selected executable before testing. Most NumPy labs use the project interpreter. Torch labs should use a separate CPU-only environment so the optional dependency does not become a core runtime requirement. Example PowerShell setup (install only the dependencies required by the relevant lab):\n\n```powershell path=docs/book/appendices/appendixH.md illustrative\npy -3.11 -m venv .book-labs\\torch311\n.book-labs\\torch311\\Scripts\\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch\n.book-labs\\torch311\\Scripts\\python.exe -m pip install numpy pytest\n.book-labs\\torch311\\Scripts\\python.exe -m pytest -q docs/book/labs/lab20_m1_summary_npe_sbc/test_lab.py\n```\n\nThe commands above create an isolated environment; adapt versions using the dependency lock recorded for the edition. The private checker copies a lab into a temporary directory and injects its ignored local reference or mutant. Never publish files in `docs/book/labs/_reference/`.\n\n## Lab index\n\n| Lab | Chapter / topic | Estimated time | Dependency |\n|---|---|---:|---|\n"
    for p in labdirs:
        readme=p/"README.md"
        if not readme.exists(): continue
        try:
            readme_text=readme.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            readme_text=readme.read_text(encoding="cp1252")
        first=readme_text.splitlines()[0].lstrip("# ")
        body+=f"| `{p.name}` | {first} | See lab README | NumPy/pytest unless stated otherwise |\n"
    body+="\n## Reading failures\n\nA starter failure is expected and should contain an assertion failure or the stated `NotImplementedError`, not a collection/import error. The private reference passing confirms the test contract can be satisfied. The deliberate mutant must fail at least one assertion; the checker also rejects collection errors so they cannot masquerade as a meaningful mutation result. Read the first failing assertion, print small intermediate arrays, and check dimensions and units before changing equations. Do not weaken tolerances to silence a mismatch.\n\n## Reproducibility and safety\n\nUse a local `numpy.random.Generator`; do not seed global random state. Record Python and package versions for environment-sensitive numerical results. Labs use toy arrays and should not be connected to farm recommendations. Keep data consent, provider credentials and personal information out of exercise fixtures. If a result is not measured, label it NOT MEASURED rather than estimating from a guessed constant.\n"
    write("H","Lab setup and index",body)

def main()->None:
    APP.mkdir(exist_ok=True);write_glossary();write_notation();write_repo_index();write_cheatsheet();write_answers("E1");write_answers("E2");write_F();write_G();write_H();print("Generated appendices A–H and live Python file index")

if __name__=="__main__":main()
