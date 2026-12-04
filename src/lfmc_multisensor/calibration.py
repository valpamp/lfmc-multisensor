"""Frozen reflectance calibration for the publication's central-pixel models."""
from functools import lru_cache
from importlib.resources import files
import json

import numpy as np

BANDS = ("red", "nir", "swir1")
MODE = "srf_screened_foldwise_robust_linear"


def validate_preprocessing(preprocessing):
    """Fail closed on metadata incompatible with the audited publication method."""
    expected = {
        "mode": MODE, "reference_products": ["s2_l2a"],
        "bands": list(BANDS), "fit_stat": "mean",
        "apply_stats": ["core", "mean", "median"],
        "clip_min": -0.05, "clip_max": 1.5,
    }
    for key, value in expected.items():
        if preprocessing.get(key) != value:
            raise ValueError(f"Unsupported preprocessing setting: {key}")
    calibration = preprocessing.get("calibration")
    if not isinstance(calibration, dict) or not calibration:
        raise ValueError("Missing frozen calibration")
    for domain, bands in calibration.items():
        _validate_domain(domain, bands)


def _validate_domain(domain, bands):
    for band in BANDS:
        entry = bands.get(band, {})
        if entry.get("status") != "ok":
            raise ValueError(f"Unavailable calibration: {domain}/{band}")
        for coefficient in ("slope", "intercept"):
            if not np.isfinite(float(entry.get(coefficient, np.nan))):
                raise ValueError(f"Invalid calibration: {domain}/{band}/{coefficient}")


@lru_cache(maxsize=1)
def calibration_extensions():
    """Sensor domains added after publication (``publication_models.json``).

    They extend, never replace, the frozen domains of the published bundles:
    same method, reference domain (S2A/S2B L2A) and bands.
    """
    manifest = json.loads(files("lfmc_multisensor").joinpath("publication_models.json").read_text())
    extensions = manifest.get("calibration_extensions", {}).get("domains", {})
    for domain, spec in extensions.items():
        _validate_domain(domain, spec.get("bands", {}))
    return {domain: spec["bands"] for domain, spec in extensions.items()}


def domain_calibration(preprocessing, domain):
    """Frozen bundle domain first, then a released extension domain; never a fallback."""
    if domain in preprocessing["calibration"]:
        return preprocessing["calibration"][domain]
    extensions = calibration_extensions()
    if domain in extensions:
        return extensions[domain]
    raise ValueError(f"Unsupported calibration domain: {domain}")


def calibrate_reflectance(bundle, reflectance, *, product, sensor):
    """Return fresh float64 red/NIR/SWIR1 arrays in the S2 reference domain.

    Inputs are provider-scaled reflectances on the audited product support,
    with product QA already applied. Decode the training sampler's -999999
    marker before calibration/clipping. S2 is normalized but never clipped.
    Non-reference product/sensor names must match a frozen bundle domain or a
    released calibration extension domain; no fitting, aliases or fallback to
    uncalibrated reflectance is performed.
    """
    preprocessing = bundle["predictor_preprocessing"]
    validate_preprocessing(preprocessing)
    if not isinstance(product, str) or not isinstance(sensor, str):
        raise ValueError("product and sensor must be explicit strings")
    product, sensor = product.strip(), sensor.strip()
    if not product or not sensor:
        raise ValueError("product and sensor must be nonempty")
    domain = f"{product}::{sensor}"
    reference = product in preprocessing["reference_products"]
    params_by_band = None if reference else domain_calibration(preprocessing, domain)
    result = {}
    shape = None
    for band in BANDS:
        if band not in reflectance:
            raise ValueError(f"Missing reflectance band: {band}")
        values = np.asarray(reflectance[band], dtype=float).copy()
        if shape is None:
            shape = values.shape
        if values.shape != shape:
            raise ValueError(f"Reflectance shape mismatch: {band}")
        values[values == -999999.0] = np.nan
        if not reference:
            params = params_by_band[band]
            values = np.clip(values * float(params["slope"]) + float(params["intercept"]),
                             preprocessing["clip_min"], preprocessing["clip_max"])
        result[band] = values
    return result
