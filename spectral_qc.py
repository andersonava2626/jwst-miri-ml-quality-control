"""
JWST/MIRI Spectral Quality Control

Reusable functions for spectral data loading, statistical
anomaly detection, candidate feature identification,
and quality control visualization.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from astropy.io import fits
from scipy.ndimage import median_filter
from pathlib import Path


def find_x1d_files(input_path):
    input_path = Path(input_path)

    if input_path.is_file():
        if input_path.name.endswith("_x1d.fits"):
            return [input_path]
        else:
            raise ValueError("Input file must be an X1D FITS file.")

    elif input_path.is_dir():
        files = sorted(input_path.rglob("*_x1d.fits"))

        if not files:
            raise FileNotFoundError("No X1D files found.")

        return files

    else:
        raise FileNotFoundError(f"Input path not found: {input_path}")


def load_x1d_data(x1d_file):

    with fits.open(x1d_file, memmap=True) as hdul:
        data = hdul["EXTRACT1D"].data

        wave = np.array(data["WAVELENGTH"], dtype=float)
        flux = np.array(data["FLUX"], dtype=float)
        error = np.array(data["FLUX_ERROR"], dtype=float)
        dq = np.array(data["DQ"], dtype=np.int64)

    # Validate wavelength and flux
    if not np.all(np.isfinite(wave)):
        raise ValueError("Non-finite wavelength values found.")

    if not np.all(np.isfinite(flux)):
        raise ValueError("Non-finite flux values found.")

    return wave, flux, error, dq


def calculate_residuals(flux, baseline_window=21):

    baseline = median_filter(
        flux,
        size=baseline_window,
        mode="reflect"
    )

    residual = flux - baseline

    return baseline, residual


def calculate_uncertainty_threshold(error, uncertainty_factor=5):

    # Identify valid uncertainties
    valid_error = np.isfinite(error) & (error > 0)

    # Identify invalid uncertainties
    invalid_error = ~valid_error

    # Calculate uncertainty threshold
    uncertainty_threshold = np.where(
        valid_error,
        uncertainty_factor * error,
        np.inf
    )

    return uncertainty_threshold, invalid_error


def global_mad_detection(
    residual,
    uncertainty_threshold,
    threshold_factor=5
):

    # Calculate median residual
    center = np.median(residual)

    # Calculate Median Absolute Deviation
    mad = np.median(np.abs(residual - center))

    # Calculate uncertainty-aware threshold
    global_threshold = np.maximum(
        threshold_factor * 1.4826 * mad,
        uncertainty_threshold
    )

    # Identify unusual residuals
    global_mask = (
        np.abs(residual - center) > global_threshold
    )

    return global_mask


def regional_mad_detection(
    wave,
    residual,
    uncertainty_threshold,
    n_regions=6,
    threshold_factor=5
):

    # Divide the wavelength range into regions
    edges = np.linspace(
        wave.min(), wave.max(), n_regions + 1
    )

    regional_mask = np.zeros(len(wave), dtype=bool)

    for i in range(n_regions):

        # Select samples within the current region
        if i == n_regions - 1:
            region = (
                (wave >= edges[i]) &
                (wave <= edges[i + 1])
            )
        else:
            region = (
                (wave >= edges[i]) &
                (wave < edges[i + 1])
            )

        if not np.any(region):
            continue

        # Calculate regional median and MAD
        center = np.median(residual[region])

        mad = np.median(
            np.abs(residual[region] - center)
        )

        # Calculate uncertainty-aware threshold
        regional_threshold = np.maximum(
            threshold_factor * 1.4826 * mad,
            uncertainty_threshold[region]
        )

        # Flag unusual residuals
        regional_mask[region] = (
            np.abs(residual[region] - center)
            > regional_threshold
        )

    return regional_mask


def rolling_mad_detection(
    residual,
    uncertainty_threshold,
    rolling_window=101,
    threshold_factor=5
):

    # Calculate rolling median
    rolling_center = median_filter(
        residual,
        size=rolling_window,
        mode="reflect"
    )

    # Calculate rolling MAD
    rolling_mad = median_filter(
        np.abs(residual - rolling_center),
        size=rolling_window,
        mode="reflect"
    )

    # Calculate uncertainty-aware threshold
    rolling_threshold = np.maximum(
        threshold_factor * 1.4826 * rolling_mad,
        uncertainty_threshold
    )

    # Flag unusual residuals
    rolling_mask = (
        np.abs(residual - rolling_center)
        > rolling_threshold
    )

    return rolling_mask


def combine_detections(
    global_mask,
    regional_mask,
    rolling_mask
):

    # Count how many detectors flag each sample
    agreement = (
        global_mask.astype(int) +
        regional_mask.astype(int) +
        rolling_mask.astype(int)
    )

    # Identify samples flagged by any detector
    combined_mask = agreement > 0

    # Assign review priority
    priority = np.array(
        ["None", "Low", "Medium", "High"]
    )[agreement]

    return agreement, combined_mask, priority


def group_candidate_features(
    wave, residual, dq, agreement, combined_mask
):

    # Find indices of flagged samples
    indices = np.where(combined_mask)[0]

    # Group consecutive flagged samples
    groups = np.split(
        indices,
        np.where(np.diff(indices) > 1)[0] + 1
    )

    feature_rows = []

    for group in groups:

        if len(group) == 0:
            continue

        # Identify the strongest residual
        peak_idx = group[
            np.argmax(np.abs(residual[group]))
        ]

        # Determine highest detector agreement
        max_agreement = int(np.max(agreement[group]))

        feature_rows.append({
            "Feature ID": len(feature_rows) + 1,
            "Start (µm)": wave[group[0]],
            "End (µm)": wave[group[-1]],
            "Representative Wavelength (µm)": wave[peak_idx],
            "Flagged Samples": len(group),
            "Max Agreement": max_agreement,
            "Review Priority": {
                1: "Low",
                2: "Medium",
                3: "High"
            }[max_agreement],
            "Peak Residual (Jy)": residual[peak_idx],
            "X1D DQ": int(dq[peak_idx]),
            "Review Status": "Not reviewed"
        })

    feature_report = pd.DataFrame(
        feature_rows,
        columns=[
            "Feature ID",
            "Start (µm)",
            "End (µm)",
            "Representative Wavelength (µm)",
            "Flagged Samples",
            "Max Agreement",
            "Review Priority",
            "Peak Residual (Jy)",
            "X1D DQ",
            "Review Status"
        ]
    )

    return feature_report


def run_spectral_qc(
    x1d_file,
    baseline_window=21,
    rolling_window=101,
    n_regions=6,
    threshold_factor=5,
    uncertainty_factor=5
):

    # Validate uncertainty factor
    if uncertainty_factor <= 0:
        raise ValueError("Uncertainty factor must be positive.")

    # 1. Load spectral data
    wave, flux, error, dq = load_x1d_data(x1d_file)

    # 2. Calculate baseline and residuals
    baseline, residual = calculate_residuals(
        flux, baseline_window
    )

    # 3. Calculate measurement uncertainty threshold
    uncertainty_threshold, invalid_error = (
        calculate_uncertainty_threshold(
            error, uncertainty_factor
        )
    )

    # 4. Run the three MAD detectors
    global_mask = global_mad_detection(
        residual,
        uncertainty_threshold,
        threshold_factor
    )

    regional_mask = regional_mad_detection(
        wave,
        residual,
        uncertainty_threshold,
        n_regions,
        threshold_factor
    )

    rolling_mask = rolling_mad_detection(
        residual,
        uncertainty_threshold,
        rolling_window,
        threshold_factor
    )

    # 5. Combine detections and assign priorities
    agreement, combined_mask, priority = combine_detections(
        global_mask,
        regional_mask,
        rolling_mask
    )

    # 6. Group candidate features
    feature_report = group_candidate_features(
        wave, residual, dq, agreement, combined_mask
    )

    # 7. Create sample-level report
    report = pd.DataFrame({
        "Wavelength (µm)": wave,
        "Flux (Jy)": flux,
        "Flux Error (Jy)": error,
        "Local Median (Jy)": baseline,
        "Residual (Jy)": residual,
        "Global MAD": global_mask,
        "Regional MAD": regional_mask,
        "Rolling MAD": rolling_mask,
        "Detector Agreement": agreement,
        "Review Priority": priority,
        "X1D DQ": dq,
        "Invalid Uncertainty": invalid_error,
        "Uncertainty Floor (Jy)": np.where(
            invalid_error, np.nan, uncertainty_threshold
        ),
        "Requires Review": combined_mask | invalid_error
    })

    # 8. Create flagged sample report
    flagged_report = report.loc[
        report["Requires Review"]
    ].reset_index(drop=True)

    # 9. Create summary
    summary = {
        "File": Path(x1d_file).name,
        "Uncertainty Factor": uncertainty_factor,
        "Total Samples": len(wave),
        "Global Detections": int(global_mask.sum()),
        "Regional Detections": int(regional_mask.sum()),
        "Rolling Detections": int(rolling_mask.sum()),
        "Flagged Samples": int(combined_mask.sum()),
        "Percent Flagged": 100 * combined_mask.mean(),
        "Candidate Features": len(feature_report),
        "High Priority Features": int(
            (feature_report["Review Priority"] == "High").sum()
        ),
        "Invalid Uncertainties": int(invalid_error.sum()),
        "Total Samples Requiring Review": int(
            report["Requires Review"].sum()
        )
    }

    return summary, report, flagged_report, feature_report


def plot_qc_spectrum(report, filename):

    plt.figure(figsize=(16, 5))

    # Plot original spectrum
    plt.plot(
        report["Wavelength (µm)"],
        report["Flux (Jy)"],
        color="black",
        linewidth=0.8,
        label="Original Spectrum"
    )

    # Plot local median baseline
    plt.plot(
        report["Wavelength (µm)"],
        report["Local Median (Jy)"],
        color="steelblue",
        linewidth=1,
        label="Local Median"
    )

    # Define priority colors
    colors = {
        "Low": "gold",
        "Medium": "darkorange",
        "High": "red"
    }

    # Plot flagged samples by priority
    for level, color in colors.items():

        mask = report["Review Priority"] == level

        plt.scatter(
            report.loc[mask, "Wavelength (µm)"],
            report.loc[mask, "Flux (Jy)"],
            color=color,
            s=20,
            label=f"{level} Priority",
            zorder=3
        )

    plt.xlabel("Wavelength (µm)")
    plt.ylabel("Flux (Jy)")
    plt.title(f"Spectral QC Results\n{filename}")
    plt.legend()
    plt.tight_layout()
    plt.show()


def plot_qc_residuals(report, filename):

    plt.figure(figsize=(16, 5))

    # Plot spectral residuals
    plt.plot(
        report["Wavelength (µm)"],
        report["Residual (Jy)"],
        color="black",
        linewidth=0.8,
        label="Spectral Residuals"
    )

    # Add zero residual reference line
    plt.axhline(
        0,
        color="gray",
        linestyle="--",
        linewidth=1,
        label="Zero Residual"
    )

    # Define priority colors
    colors = {
        "Low": "gold",
        "Medium": "darkorange",
        "High": "red"
    }

    # Plot flagged residuals by priority
    for level, color in colors.items():

        mask = report["Review Priority"] == level

        plt.scatter(
            report.loc[mask, "Wavelength (µm)"],
            report.loc[mask, "Residual (Jy)"],
            color=color,
            s=20,
            label=f"{level} Priority",
            zorder=3
        )

    plt.xlabel("Wavelength (µm)")
    plt.ylabel("Residual (Jy)")
    plt.title(f"Spectral QC Residuals\n{filename}")
    plt.legend()
    plt.tight_layout()
    plt.show()
