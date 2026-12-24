"""Physics-first LightGBM residual correction with temporal holdout and bounds.

The returned object is a calibration candidate. This module never promotes it;
deployment must use the independent calibration promotion gate. Conformal
intervals describe held-out residual coverage only and do not imply model
validity outside the calibration population.
"""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import numpy as np

from farm_twin.ml.conformal import finite_sample_quantile


@dataclass
class ResidualModel:
    feature_min: NDArray[Any]
    feature_max: NDArray[Any]
    booster_text: str
    residual_quantile: float
    status: str
    reason: str | None = None
    training_data_hash: str | None = None
    n_train: int = 0
    n_calibration: int = 0
    training_seasons: tuple[str, ...] = ()
    calibration_seasons: tuple[str, ...] = ()

    def _booster(self) -> Any:
        import lightgbm as lgb
        return lgb.Booster(model_str=self.booster_text)


def train_residual(
    features: NDArray[Any], observed: NDArray[Any], physical: NDArray[Any], *,
    min_outcomes: int = 300, alpha: float = 0.1, calibration_fraction: float = 0.3,
    dates: NDArray[Any] | None = None, seasons: NDArray[Any] | None = None,
    plot_ids: NDArray[Any] | None = None, seed: int = 0,
) -> ResidualModel:
    x = np.asarray(features, float)
    y, base = np.asarray(observed, float).ravel(), np.asarray(physical, float).ravel()
    empty = ResidualModel(np.array([]), np.array([]), "", float("nan"), "DISABLED")
    if x.ndim != 2 or len(x) != len(y) or len(y) != len(base):
        raise ValueError("feature and target dimensions disagree")
    if seasons is None or plot_ids is None:
        empty.reason = "explicit plot and season identifiers are required"
        return empty
    season_array, plot_array = np.asarray(seasons), np.asarray(plot_ids)
    if season_array.shape != (len(y),) or plot_array.shape != (len(y),):
        raise ValueError("plot and season identifiers must align with outcomes")
    pairs = [(str(p), str(s)) for p, s in zip(plot_array, season_array)]
    if any(p in {"", "None", "nan"} or s in {"", "None", "nan"} for p, s in pairs) or len(set(pairs)) != len(pairs):
        raise ValueError("one identified outcome per plot-season is required")
    required = max(300, min_outcomes)
    if len(pairs) < required:
        empty.reason = f"requires >= {required} pooled plot-seasons; got {len(pairs)}"
        return empty
    if not np.isfinite(x).all() or not np.isfinite(y).all() or not np.isfinite(base).all():
        raise ValueError("training inputs must be finite")
    if not 0 < calibration_fraction < 0.5 or not 0 < alpha < 1:
        raise ValueError("invalid calibration_fraction or alpha")
    order: NDArray[Any] = np.arange(len(y))
    if dates is not None:
        d = np.asarray(dates)
        if len(d) != len(y):
            raise ValueError("dates length differs from outcomes")
        order = np.argsort(d, kind="stable")
    else:
        # Preserve input order: callers must supply chronological rows.
        order = np.arange(len(y))
    ordered_seasons = list(dict.fromkeys(str(season_array[i]) for i in order))
    if len(ordered_seasons) < 3:
        empty.reason = "at least three seasons are required for blocked fitting and calibration"
        return empty
    n_cal_seasons = max(1, int(np.ceil(len(ordered_seasons) * calibration_fraction)))
    cal_seasons = tuple(ordered_seasons[-n_cal_seasons:])
    train_seasons = tuple(ordered_seasons[:-n_cal_seasons])
    cal_idx = order[np.isin(season_array[order].astype(str), cal_seasons)]
    train_idx = order[np.isin(season_array[order].astype(str), train_seasons)]
    if len(train_idx) < 20 or len(cal_idx) < 5:
        empty.reason = "blocked split requires >=20 fit and >=5 calibration outcomes"
        return empty
    try:
        import lightgbm as lgb
    except ImportError as exc:
        raise RuntimeError("Install the learning extra to train residual models") from exc
    target = y - base
    train = lgb.Dataset(x[train_idx], label=target[train_idx], free_raw_data=False)
    model = lgb.train(
        {"objective": "regression", "metric": "l2", "verbosity": -1, "seed": seed,
         "feature_fraction_seed": seed, "bagging_seed": seed, "num_leaves": 7,
         "max_depth": 4, "learning_rate": 0.03, "lambda_l1": 1.0,
         "lambda_l2": 5.0, "feature_fraction": 0.9, "bagging_fraction": 0.9,
         "bagging_freq": 1, "deterministic": True, "force_col_wise": True},
        train, num_boost_round=100
    )
    cal_residual = target[cal_idx] - model.predict(x[cal_idx], num_threads=1)
    q = finite_sample_quantile(np.abs(cal_residual), alpha)
    training_hash = hashlib.sha256(
        np.ascontiguousarray(np.column_stack((x[train_idx], y[train_idx], base[train_idx]))).tobytes()
    ).hexdigest()
    return ResidualModel(np.quantile(x[train_idx], 0.01, axis=0),
                         np.quantile(x[train_idx], 0.99, axis=0), model.model_to_string(), q,
                         "CANDIDATE", training_data_hash=training_hash,
                         n_train=len(train_idx), n_calibration=len(cal_idx),
                         training_seasons=train_seasons, calibration_seasons=cal_seasons)


def predict_residual(model: ResidualModel, features: NDArray[Any]) -> tuple[NDArray[Any], NDArray[Any]]:
    x = np.asarray(features, float)
    if x.ndim != 2:
        raise ValueError("features must be a matrix")
    if model.status != "CANDIDATE":
        return np.full(len(x), np.nan), np.full(len(x), np.inf)
    if x.shape[1] != len(model.feature_min) or not np.isfinite(x).all():
        raise ValueError("feature dimensions disagree or values are non-finite")
    inside = np.all((x >= model.feature_min) & (x <= model.feature_max), axis=1)
    correction = model._booster().predict(x, num_threads=1)
    return np.where(inside, correction, np.nan), np.where(inside, model.residual_quantile, np.inf)


def save_residual(model: ResidualModel, directory: str | Path, model_id: str) -> Path:
    """Persist only LightGBM text and a JSON manifest; never unpickle artifacts."""
    if model.status != "CANDIDATE" or not np.isfinite(model.residual_quantile):
        raise ValueError("only fitted finite residual candidates can be saved")
    if not model_id.replace("-", "").replace("_", "").isalnum():
        raise ValueError("model_id may contain only letters, digits, '-' and '_'")
    root = Path(directory).resolve()
    root.mkdir(parents=True, exist_ok=True)
    path = (root / f"{model_id}.txt").resolve()
    if path.parent != root:
        raise ValueError("artifact path escaped its directory")
    path.write_text(model.booster_text, encoding="utf-8")
    manifest = {"model_id": model_id, "format": "lightgbm-text", "status": model.status,
                "feature_min": model.feature_min.tolist(), "feature_max": model.feature_max.tolist(),
                "residual_quantile": model.residual_quantile, "training_data_hash": model.training_data_hash,
                "training_seasons": model.training_seasons, "calibration_seasons": model.calibration_seasons,
                "n_train": model.n_train, "n_calibration": model.n_calibration,
                "artifact_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    path.with_suffix(".json").write_text(json.dumps(manifest, sort_keys=True, allow_nan=False), encoding="utf-8")
    return path


def load_residual(path: str | Path) -> ResidualModel:
    model_path = Path(path).resolve()
    manifest = json.loads(model_path.with_suffix(".json").read_text(encoding="utf-8"))
    text = model_path.read_text(encoding="utf-8")
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != manifest["artifact_sha256"]:
        raise ValueError("residual artifact hash mismatch")
    return ResidualModel(np.asarray(manifest["feature_min"], float), np.asarray(manifest["feature_max"], float),
                         text, float(manifest["residual_quantile"]), manifest["status"],
                         training_data_hash=manifest.get("training_data_hash"),
                         n_train=int(manifest.get("n_train", 0)), n_calibration=int(manifest.get("n_calibration", 0)),
                         training_seasons=tuple(manifest.get("training_seasons", ())),
                         calibration_seasons=tuple(manifest.get("calibration_seasons", ())))
