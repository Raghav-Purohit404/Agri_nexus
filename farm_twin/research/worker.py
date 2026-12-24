"""Checkpointed synthetic execution using the existing application job worker."""
from collections.abc import Callable
from hashlib import sha256
import json
from pathlib import Path
from uuid import UUID

import numpy as np
from sqlalchemy.orm import Session

from farm_twin.api.jobs import verify_current_job_claim
from farm_twin.db.research_models import ResearchArtifact, ResearchExecution
from farm_twin.research.contracts import digest
from farm_twin.research.persistence import ResearchRepository
from farm_twin.research.heat import Query, acquisition, heat_exposure


def synthetic_case(seed: int, index: int) -> dict[str, float]:
    """One reproducible toy heat decision. These are not field observations."""
    rng = np.random.default_rng(np.random.SeedSequence([seed, index]))
    risk = float(rng.uniform(.05, .9))
    weather = tuple(float(x) for x in rng.normal(37+4*risk, 2, 7))
    outcome = heat_exposure(weather, threshold=39, days=2, start=1, end=6)
    spread = min(risk, 1-risk)*.8
    action, _ = acquisition(risk, Query(.7, .04, ((.5, risk-spread), (.5, risk+spread))),
                            false_alarm=1, miss=4)
    query = action.value == "ASK_FARMER"
    if query:
        # Generate a timely report from the declared coherent posterior branches.
        high_probability = .5*(risk+spread)/risk if outcome else .5*(1-risk-spread)/(1-risk)
        high = rng.random() < high_probability
        timely = rng.random() < .7
        posterior = (risk+spread if high else risk-spread) if timely else risk
        warn = 1-posterior < 4*posterior
    else:
        warn = action.value == "WARN_NOW"
    loss = float(1 if warn and not outcome else 4 if outcome and not warn else 0)+.04*query
    return dict(risk=risk, outcome=float(outcome), immediate_loss=loss,
                query_selected=float(action.value == "ASK_FARMER"))


def run_chunks(payload: dict[str, object], sessions: Callable[[], Session]) -> dict[str, object]:
    execution = UUID(str(payload["execution_id"]))
    with sessions() as session:
        initial = session.get(ResearchExecution, execution)
        if initial is None:
            raise ValueError("execution not found")
        study = initial.study
    if study != "synthetic_heat":
        return run_study_chunks(execution, sessions)
    while True:
        with sessions() as session, session.begin():
            row = session.get(ResearchExecution, execution, with_for_update=True)
            if row is None:
                raise ValueError("execution not found")
            repo = ResearchRepository(session)
            if row.state == "CANCEL_REQUESTED":
                verify_current_job_claim(session)
                repo.transition(execution, "CANCELLED")
                return {"execution_id": str(execution), "state": "CANCELLED"}
            if row.state == "CANCELLED":
                return {"execution_id": str(execution), "state": row.state}
            if row.state == "COMPLETED":
                artifact = session.get(ResearchArtifact, (execution, "summary"))
                if artifact is None:
                    raise RuntimeError("completed execution lacks its summary")
                summary = json.loads(artifact.uri)
                if not isinstance(summary, dict) or digest(summary) != artifact.digest:
                    raise ValueError("invalid stored summary")
                return summary
            if row.state in {"QUEUED", "CHECKPOINTED"}:
                repo.transition(execution, "RUNNING")
            if row.state != "RUNNING":
                raise ValueError("execution cannot run")
            previous = [synthetic_case(row.seed, i) for i in range(row.completed)]
            if row.completed and (not row.checkpoint_hash or digest(previous) != row.checkpoint_hash):
                raise ValueError("checkpoint integrity mismatch")
            end = min(row.total, row.completed+100)
            # Reconstruct the verified prefix so the digest is independent of chunk size.
            values = previous + [synthetic_case(row.seed, i) for i in range(row.completed, end)]
            fingerprint = digest(values)
            verify_current_job_claim(session)
            if end == row.total:
                repo.transition(execution, "COMPLETED", completed=end, checkpoint_hash=fingerprint)
                from farm_twin.research.artifacts import git_identity

                sources = {name: sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                           for name in ("worker.py", "heat.py")}
                manifest = {"seed": row.seed, "protocol_hash": row.protocol_hash,
                            "data_hash": fingerprint, "simulator": "synthetic_case_v1",
                            "simulator_sha256": digest(sources), "source_hashes": sources,
                            "prior_hash": None, "prior_used": False, "git": git_identity()}
                summary = {"execution_id": str(execution), "state": "COMPLETED", "digest": fingerprint,
                           "mean_loss": float(np.mean([v["immediate_loss"] for v in values])),
                           "evidence": "SYNTHETIC_BENCHMARK", "manifest": manifest}
                session.add(ResearchArtifact(execution_id=execution, name="summary", digest=digest(summary),
                                             media_type="application/json", uri=json.dumps(summary, sort_keys=True)))
                return summary
            repo.transition(execution, "CHECKPOINTED", completed=end, checkpoint_hash=fingerprint)


def run_study_chunks(execution: UUID, sessions: Callable[[], Session]) -> dict[str, object]:
    """Run one bounded study repetition per transaction, publishing only under the current lease."""
    from farm_twin.research.experiments.run import study_results

    while True:
        with sessions() as session, session.begin():
            row = session.get(ResearchExecution, execution, with_for_update=True)
            if row is None:
                raise ValueError("execution not found")
            repo = ResearchRepository(session)
            verify_current_job_claim(session)
            if row.state == "CANCEL_REQUESTED":
                repo.transition(execution, "CANCELLED")
                return {"execution_id": str(execution), "state": "CANCELLED", "study": row.study}
            if row.state == "CANCELLED":
                return {"execution_id": str(execution), "state": row.state, "study": row.study}
            if row.state == "COMPLETED":
                artifact = session.get(ResearchArtifact, (execution, "summary"))
                if artifact is None:
                    raise RuntimeError("completed execution lacks its summary")
                summary = json.loads(artifact.uri)
                if not isinstance(summary, dict) or digest(summary) != artifact.digest:
                    raise ValueError("invalid stored summary")
                return summary
            hashes = []
            for i in range(row.completed):
                artifact = session.get(ResearchArtifact, (execution, f"unit:{i:05d}"))
                if artifact is None or digest(json.loads(artifact.uri)) != artifact.digest:
                    raise ValueError("study checkpoint integrity mismatch")
                hashes.append(artifact.digest)
            if row.completed and digest(hashes) != row.checkpoint_hash:
                raise ValueError("study checkpoint integrity mismatch")
            if row.state in {"QUEUED", "CHECKPOINTED"}:
                repo.transition(execution, "RUNNING")
            if row.state != "RUNNING" or row.completed >= row.total:
                raise ValueError("execution cannot run")
            index, seed, study, total, protocol, mode = (
                row.completed, row.seed, row.study, row.total, row.protocol_hash, row.mode
            )
        # Expensive scientific computation occurs outside database locks.
        unit = {"study": study, "seed": seed + index, "index": index,
                "result": study_results(study, mode, seed + index)}
        unit_hash = digest(unit)
        manifest = None
        if index + 1 == total:
            from farm_twin.research.artifacts import git_identity

            sources = {p.relative_to(Path(__file__).parent).as_posix(): sha256(p.read_bytes()).hexdigest()
                       for p in sorted(Path(__file__).parent.rglob("*.py"))}
            manifest = {"seed": seed, "protocol_hash": protocol, "data_hash": digest([*hashes, unit_hash]),
                        "git": git_identity(), "simulator": "synthetic-v2", "prior_hash": None,
                        "prior_used": False, "simulator_sha256": digest(sources)}
        with sessions() as session, session.begin():
            row = session.get(ResearchExecution, execution, with_for_update=True)
            if row is None:
                raise ValueError("execution not found")
            verify_current_job_claim(session)
            if row.state != "RUNNING" or row.completed != index:
                continue
            repo = ResearchRepository(session)
            session.add(ResearchArtifact(execution_id=execution, name=f"unit:{index:05d}", digest=unit_hash,
                                         media_type="application/json", uri=json.dumps(unit, sort_keys=True, allow_nan=False)))
            checkpoint = digest([*hashes, unit_hash])
            if index + 1 == total:
                repo.transition(execution, "COMPLETED", completed=total, checkpoint_hash=checkpoint)
                first_result = unit["result"]
                if index:
                    first_artifact = session.get(ResearchArtifact, (execution, "unit:00000"))
                    if first_artifact is None:
                        raise ValueError("study checkpoint integrity mismatch")
                    first_result = json.loads(first_artifact.uri)["result"]
                if not isinstance(first_result, dict):
                    raise ValueError("invalid stored study result")
                summary = {**first_result, "execution_id": str(execution), "state": "COMPLETED", "study": study,
                           "mode": mode,
                           "digest": checkpoint, "manifest": manifest, "evidence": "SYNTHETIC_BENCHMARK",
                           "unit_hashes": [*hashes, unit_hash]}
                session.add(ResearchArtifact(execution_id=execution, name="summary", digest=digest(summary),
                                             media_type="application/json", uri=json.dumps(summary, sort_keys=True)))
                return summary
            repo.transition(execution, "CHECKPOINTED", completed=index + 1, checkpoint_hash=checkpoint)
