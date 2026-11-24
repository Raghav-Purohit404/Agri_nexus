"""farm_twin/spacing/density.py

Yield-density response models: Holliday asymptotic model and Duncan parabolic model.
Economic optimum planting density calculator under seed/sapling cost and crop price.
"""

from __future__ import annotations

import math


def holliday_yield(density_plants_per_ha: float, alpha: float, beta: float) -> float:
    """Calculates crop yield Y using the Holliday (1960) asymptotic model.

    Formula:
        Y = rho / (alpha + beta * rho)

    Args:
        density_plants_per_ha: Plant population density rho in plants/ha.
        alpha: Parameter representing inverse of initial yield per single plant.
        beta: Parameter representing inverse of maximum asymptotic yield per unit area.

    Returns:
        Yield Y in t/ha (or quintals/ha depending on parameter units).
    """
    if density_plants_per_ha < 0.0:
        raise ValueError("Density must be non-negative")
    denom = alpha + beta * density_plants_per_ha
    if denom <= 0.0:
        raise ValueError(f"Invalid parameters: denominator is {denom}")
    return density_plants_per_ha / denom


def holliday_economic_optimum_density(alpha: float, beta: float, price: float, c_plant: float) -> float:
    """Calculates the economic optimum planting density rho* under the Holliday yield model.

    Maximizes Net Return:
        Net(rho) = P * Y(rho) - c_plant * rho
                 = P * [rho / (alpha + beta * rho)] - c_plant * rho

    First-order condition d(Net)/d(rho) = 0:
        P * alpha / (alpha + beta * rho)^2 = c_plant
        (alpha + beta * rho)^2 = P * alpha / c_plant
        alpha + beta * rho = sqrt(P * alpha / c_plant)
        rho* = (sqrt(P * alpha / c_plant) - alpha) / beta

    Args:
        alpha: Holliday alpha parameter.
        beta: Holliday beta parameter.
        price: Unit sale price of yield P (e.g. INR/kg or INR/quintal).
        c_plant: Unit cost per plant/seed c_plant (including seed cost and planting labour).

    Returns:
        Economic optimum density rho* in plants/ha.
    """
    if price <= 0.0 or c_plant <= 0.0:
        raise ValueError("Price and plant cost must be strictly positive")
    if alpha <= 0.0 or beta <= 0.0:
        raise ValueError("alpha and beta must be strictly positive")

    inner = (price * alpha) / c_plant
    if inner <= 0.0:
        raise ValueError(f"Non-positive term in square root: {inner}")

    sqrt_term = math.sqrt(inner)
    rho_opt = (sqrt_term - alpha) / beta
    return max(0.0, rho_opt)


def duncan_yield(density_plants_per_ha: float, a: float, b: float) -> float:
    """Calculates crop yield Y using the Duncan (1958) parabolic yield-density model.

    Formula:
        Y = rho * exp(a - b * rho)

    Captures yield depression at excessively high planting densities.
    """
    if density_plants_per_ha < 0.0:
        raise ValueError("Density must be non-negative")
    if density_plants_per_ha == 0.0:
        return 0.0
    return density_plants_per_ha * math.exp(a - b * density_plants_per_ha)
