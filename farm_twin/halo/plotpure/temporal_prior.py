"""farm_twin.halo.plotpure.temporal_prior

PURPOSE:
    Learns temporal priors over pure crop phenology trajectories using a
    1D Transformer / Variational Autoencoder (VAE) trained on pure-pixel crop datasets
    (e.g. CropHarvest). Constrains the sub-pixel unmixing network to produce
    temporally smooth, agronomically plausible reflectance curves.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.6 (Temporal prior over crop trajectories).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.plotpure.geometry
    - Downstream: farm_twin.halo.plotpure.unmixing (R_phys loss)

MILESTONE: M6 (PlotPure Temporal Modeling)

WHAT TO CODE:
    1. CropTrajectoryVAE:
       1D temporal convolutional / transformer VAE encoding multi-spectral trajectories.
    2. sample_prior_trajectory(crop_type: str, season_length_days: int = 150) -> NDArray[Any]
       Samples plausible temporal reflectance profile (T_season, Bands) from generative prior.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from numpy.typing import NDArray

if TYPE_CHECKING:
    pass


class CropTrajectoryVAE:
    """Variational Autoencoder learning smooth crop reflectance profiles."""

    def __init__(self, n_bands: int = 6, latent_dim: int = 16) -> None:
        # TODO(you): initialize 1D temporal encoder and decoder
        pass

    def encode(self, trajectory: Any) -> tuple[Any, Any]:
        """PURPOSE: Map multi-spectral trajectory (B, T, Bands) to latent Gaussian parameters (mu, log_var)."""
        # TODO(you): encode trajectory
        raise NotImplementedError("HALO:plotpure.temporal_prior.CropTrajectoryVAE.encode: see docstring")

    def decode(self, z: Any) -> Any:
        """PURPOSE: Decode latent vector z to reconstructed smooth reflectance profile."""
        # TODO(you): decode to trajectory
        raise NotImplementedError("HALO:plotpure.temporal_prior.CropTrajectoryVAE.decode: see docstring")


def sample_prior_trajectory(
    crop_type: str,
    season_length_days: int = 150,
) -> NDArray[Any]:
    """PURPOSE: Sample clean synthetic NDVI / reflectance profile from phenological prior.
    ARGS:
        crop_type: crop identifier (e.g. 'wheat', 'mustard', 'pearl_millet').
        season_length_days: number of days in cycle.
    RETURNS:
        profile: (season_length_days, Bands) array.
    SPEC:
        HALO Section 5.6.
    """
    # TODO(you): sample smooth bell-shaped canopy curve
    raise NotImplementedError("HALO:plotpure.temporal_prior.sample_prior_trajectory: see docstring")
