from pathlib import Path
import json
from collections import Counter

root = Path("docs/research")
old = json.loads((root/"requirements_v4.json").read_text(encoding="utf8"))
rows = []
for item in old:
    rows.append(dict(id=item["id"], subsystem=item["subsystem"], description=item["description"],
        acceptance_criteria=item["acceptance_criteria"], implementation_files=item["implementation_paths"],
        test_files=item["tests"], verification_command=item["reproduction_commands"],
        evidence_artifact=item["evidence_paths"], status="RESERVED_HALO" if item["subsystem"]=="HALO" else "IMPLEMENTED_UNVERIFIED" if item["current_status"]=="VERIFIED" else item["current_status"],
        remaining_dependencies=item["dependencies"], limitations=item["remaining_blockers"]))
rows.append(dict(id="V5-CLIMATE-01", subsystem="climate", description="Compare fixed histories on shared and eligible origins",
    acceptance_criteria="Origin counts and missing-history handling pass focused tests",
    implementation_files=["farm_twin/research/adaptive_climate.py","farm_twin/research/climate_benchmark.py"],
    test_files=["tests/test_climate_history_comparison.py","tests/test_regional_history_comparison.py"],
    verification_command="python -m pytest tests/test_climate_history_comparison.py tests/test_regional_history_comparison.py -q",
    evidence_artifact="docs/research/execution_progress_v5.md", status="VERIFIED",
    remaining_dependencies=["Independent historical evaluation"], limitations=["Unit tests use synthetic rainfall"]))
rows.extend([
    dict(id="V5-JOBS-01", subsystem="shared", description="Fence worker publication and renew leases",
         acceptance_criteria="PostGIS rejects stale attempts and honours retry delays",
         implementation_files=["farm_twin/api/jobs.py"], test_files=["tests/test_job_lease_fencing_postgis.py"],
         verification_command="python -m pytest tests/test_job_lease_fencing_postgis.py -q",
         evidence_artifact="docs/research/execution_progress_v5.md", status="VERIFIED",
         remaining_dependencies=[], limitations=["Verified on local PostGIS; wider distributed workloads remain unvalidated"]),
    dict(id="V5-UI-01", subsystem="frontend", description="Interactive plot and research console",
         acceptance_criteria="UI tests cover selection, run submission, charts and zone splits",
         implementation_files=["frontend/src/components/PropertyOverview.tsx","frontend/src/components/ResearchPanel.tsx",
                               "frontend/src/state/store.ts"],
         test_files=["frontend/tests/unit/research-studio.test.tsx","frontend/tests/unit/zone-split.test.ts"],
         verification_command="cd frontend; pnpm test",
         evidence_artifact="docs/research/execution_progress_v5.md", status="VERIFIED",
         remaining_dependencies=["Live browser integration"], limitations=["Unit-level UI verification only"]),
    dict(id="V5-UI-02", subsystem="data", description="CSV mapping and review",
         acceptance_criteria="CSV parsing and mapping tests pass",
         implementation_files=["frontend/src/researchCsv.ts","frontend/src/components/CsvReview.tsx"],
         test_files=["frontend/tests/unit/research-csv.test.ts"],
         verification_command="cd frontend; pnpm test",
         evidence_artifact="docs/research/execution_progress_v5.md", status="VERIFIED",
         remaining_dependencies=["Live API import verification"], limitations=["Backend remains authoritative for event validation"])
])
(root/"requirements_v5.json").write_text(json.dumps(rows,indent=2),encoding="utf8")
print(Counter(r["status"] for r in rows))
