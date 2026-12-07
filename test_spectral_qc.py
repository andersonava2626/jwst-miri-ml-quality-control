
"""
Synthetic tests for the JWST/MIRI spectral quality control tool.

These tests use artificial X1D-style FITS spectra with known
properties to verify the behavior of the spectral QC workflow.

The tests evaluate:
    - Absence of detections in a flat spectrum
    - Detection of positive spectral spikes
    - Detection of negative spectral spikes
    - Grouping of consecutive anomalous samples
    - Handling of invalid measurement uncertainties
    - Rejection of non-finite flux values

These tests verify implementation behavior under controlled
conditions rather than scientific accuracy on real JWST data.
"""

import unittest
import tempfile
from pathlib import Path

import numpy as np
from astropy.io import fits

from spectral_qc import run_spectral_qc


# ============================================================
# SYNTHETIC FITS GENERATOR
# ============================================================

def create_synthetic_x1d(
    file_path,
    anomalies=None,
    invalid_uncertainties=None,
    invalid_flux=None
):
    """
    Create a synthetic X1D-style FITS file for testing.

    The spectrum contains 301 wavelength samples between
    6 and 8 microns, with a constant baseline flux of 10 Jy
    and measurement uncertainties of 0.1 Jy.

    Parameters
    ----------
    file_path : str or Path
        Output FITS file path.

    anomalies : dict, optional
        Sample indices and corresponding flux deviations.

    invalid_uncertainties : dict, optional
        Sample indices and replacement uncertainty values.

    invalid_flux : dict, optional
        Sample indices and replacement flux values.
    """

    # Generate synthetic spectral data
    wavelength = np.linspace(6.0, 8.0, 301)
    flux = np.full(301, 10.0)
    flux_error = np.full(301, 0.1)
    dq = np.zeros(301, dtype=np.int32)

    # Inject spectral anomalies
    if anomalies is not None:
        for index, amplitude in anomalies.items():
            flux[index] += amplitude

    # Insert invalid measurement uncertainties
    if invalid_uncertainties is not None:
        for index, value in invalid_uncertainties.items():
            flux_error[index] = value

    # Insert invalid flux values
    if invalid_flux is not None:
        for index, value in invalid_flux.items():
            flux[index] = value

    # Create FITS table columns
    columns = [
        fits.Column(
            name="WAVELENGTH", format="D",
            unit="um", array=wavelength
        ),
        fits.Column(
            name="FLUX", format="D",
            unit="Jy", array=flux
        ),
        fits.Column(
            name="FLUX_ERROR", format="D",
            unit="Jy", array=flux_error
        ),
        fits.Column(
            name="DQ", format="J", array=dq
        )
    ]

    # Create the EXTRACT1D extension
    table_hdu = fits.BinTableHDU.from_columns(
        columns, name="EXTRACT1D"
    )

    # Write the synthetic FITS file
    with fits.HDUList([fits.PrimaryHDU(), table_hdu]) as hdul:
        hdul.writeto(file_path, overwrite=True)


# ============================================================
# SPECTRAL QUALITY CONTROL TESTS
# ============================================================

class TestSpectralQC(unittest.TestCase):

    # --------------------------------------------------------
    # TEST 1: Flat Spectrum
    # --------------------------------------------------------

    def test_flat_spectrum(self):
        """A flat spectrum should produce no detections."""

        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / "flat_x1d.fits"

            create_synthetic_x1d(file_path)

            summary, report, flagged_report, feature_report = (
                run_spectral_qc(file_path)
            )

            # Verify that all samples were processed
            self.assertEqual(summary["Total Samples"], 301)
            self.assertEqual(len(report), 301)

            # Verify individual detector results
            self.assertEqual(summary["Global Detections"], 0)
            self.assertEqual(summary["Regional Detections"], 0)
            self.assertEqual(summary["Rolling Detections"], 0)

            # Verify combined detection results
            self.assertEqual(summary["Flagged Samples"], 0)
            self.assertEqual(summary["Candidate Features"], 0)
            self.assertEqual(summary["High Priority Features"], 0)

            # Verify uncertainty handling
            self.assertEqual(summary["Invalid Uncertainties"], 0)
            self.assertEqual(
                summary["Total Samples Requiring Review"], 0
            )

            # Verify that candidate reports are empty
            self.assertTrue(flagged_report.empty)
            self.assertTrue(feature_report.empty)

    # --------------------------------------------------------
    # TEST 2: Positive Spike
    # --------------------------------------------------------

    def test_positive_spike(self):
        """An injected positive spike should be detected."""

        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / "positive_spike_x1d.fits"

            create_synthetic_x1d(
                file_path,
                anomalies={150: 5.0}
            )

            summary, report, flagged_report, feature_report = (
                run_spectral_qc(file_path)
            )

            # Verify individual detector results
            self.assertEqual(summary["Global Detections"], 1)
            self.assertEqual(summary["Regional Detections"], 1)
            self.assertEqual(summary["Rolling Detections"], 1)

            # Verify combined detection results
            self.assertEqual(summary["Flagged Samples"], 1)
            self.assertEqual(summary["Candidate Features"], 1)
            self.assertEqual(summary["High Priority Features"], 1)

            # Verify report lengths
            self.assertEqual(len(flagged_report), 1)
            self.assertEqual(len(feature_report), 1)

            # Verify detected wavelength
            self.assertAlmostEqual(
                flagged_report.iloc[0]["Wavelength (µm)"],
                7.0,
                places=6
            )

            # Verify detector agreement and priority
            self.assertEqual(
                flagged_report.iloc[0]["Detector Agreement"], 3
            )
            self.assertEqual(
                flagged_report.iloc[0]["Review Priority"], "High"
            )

            # Verify representative feature wavelength
            self.assertAlmostEqual(
                feature_report.iloc[0]["Representative Wavelength (µm)"],
                7.0,
                places=6
            )

            # Verify peak residual
            self.assertAlmostEqual(
                feature_report.iloc[0]["Peak Residual (Jy)"],
                5.0,
                places=6
            )

    # --------------------------------------------------------
    # TEST 3: Negative Spike
    # --------------------------------------------------------

    def test_negative_spike(self):
        """An injected negative spike should be detected."""

        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / "negative_spike_x1d.fits"

            create_synthetic_x1d(
                file_path,
                anomalies={150: -5.0}
            )

            summary, report, flagged_report, feature_report = (
                run_spectral_qc(file_path)
            )

            # Verify individual detector results
            self.assertEqual(summary["Global Detections"], 1)
            self.assertEqual(summary["Regional Detections"], 1)
            self.assertEqual(summary["Rolling Detections"], 1)

            # Verify combined detection results
            self.assertEqual(summary["Flagged Samples"], 1)
            self.assertEqual(summary["Candidate Features"], 1)
            self.assertEqual(summary["High Priority Features"], 1)

            self.assertEqual(len(flagged_report), 1)
            self.assertEqual(len(feature_report), 1)

            # Verify detected wavelength
            self.assertAlmostEqual(
                flagged_report.iloc[0]["Wavelength (µm)"],
                7.0,
                places=6
            )

            # Verify detector agreement and priority
            self.assertEqual(
                flagged_report.iloc[0]["Detector Agreement"], 3
            )
            self.assertEqual(
                flagged_report.iloc[0]["Review Priority"], "High"
            )

            # Verify negative spectral residual
            self.assertAlmostEqual(
                flagged_report.iloc[0]["Residual (Jy)"],
                -5.0,
                places=6
            )

    # --------------------------------------------------------
    # TEST 4: Consecutive Anomalous Samples
    # --------------------------------------------------------

    def test_consecutive_anomalies(self):
        """Consecutive flagged samples should form one feature."""

        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / "consecutive_x1d.fits"

            create_synthetic_x1d(
                file_path,
                anomalies={
                    149: 3.0,
                    150: 5.0,
                    151: 3.0
                }
            )

            summary, report, flagged_report, feature_report = (
                run_spectral_qc(file_path)
            )

            # Verify that all three samples are detected
            self.assertEqual(summary["Flagged Samples"], 3)
            self.assertEqual(len(flagged_report), 3)

            # Verify grouping into one candidate feature
            self.assertEqual(summary["Candidate Features"], 1)
            self.assertEqual(len(feature_report), 1)

            self.assertEqual(
                feature_report.iloc[0]["Flagged Samples"], 3
            )

            # Verify feature boundaries
            wavelength = np.linspace(6.0, 8.0, 301)

            self.assertAlmostEqual(
                feature_report.iloc[0]["Start (µm)"],
                wavelength[149],
                places=6
            )

            self.assertAlmostEqual(
                feature_report.iloc[0]["End (µm)"],
                wavelength[151],
                places=6
            )

            # Verify representative feature wavelength
            self.assertAlmostEqual(
                feature_report.iloc[0]["Representative Wavelength (µm)"],
                7.0,
                places=6
            )

            # Verify peak residual
            self.assertAlmostEqual(
                feature_report.iloc[0]["Peak Residual (Jy)"],
                5.0,
                places=6
            )

    # --------------------------------------------------------
    # TEST 5: Invalid Measurement Uncertainties
    # --------------------------------------------------------

    def test_invalid_uncertainties(self):
        """Invalid uncertainties should require separate review."""

        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / "invalid_error_x1d.fits"

            create_synthetic_x1d(
                file_path,
                anomalies={150: 5.0},
                invalid_uncertainties={
                    100: 0.0,
                    150: -0.1,
                    200: np.nan,
                    250: np.inf
                }
            )

            summary, report, flagged_report, feature_report = (
                run_spectral_qc(file_path)
            )

            # Verify identification of invalid uncertainties
            self.assertEqual(summary["Invalid Uncertainties"], 4)

            # Verify that invalid uncertainties do not
            # trigger statistical anomaly detections
            self.assertEqual(summary["Global Detections"], 0)
            self.assertEqual(summary["Regional Detections"], 0)
            self.assertEqual(summary["Rolling Detections"], 0)
            self.assertEqual(summary["Flagged Samples"], 0)
            self.assertEqual(summary["Candidate Features"], 0)

            # Verify that invalid uncertainties require review
            self.assertEqual(
                summary["Total Samples Requiring Review"], 4
            )

            self.assertEqual(len(flagged_report), 4)
            self.assertTrue(feature_report.empty)

            # Verify sample-level uncertainty flags
            self.assertTrue(
                flagged_report["Invalid Uncertainty"].all()
            )

            self.assertTrue(
                flagged_report["Requires Review"].all()
            )

            # Verify absence of detector agreement
            self.assertTrue(
                (flagged_report["Detector Agreement"] == 0).all()
            )

    # --------------------------------------------------------
    # TEST 6: Non-Finite Flux
    # --------------------------------------------------------

    def test_nonfinite_flux(self):
        """Spectra with non-finite flux should be rejected."""

        for invalid_value in [np.nan, np.inf, -np.inf]:

            with self.subTest(invalid_value=invalid_value):

                with tempfile.TemporaryDirectory() as temp_dir:

                    file_path = (
                        Path(temp_dir) / "invalid_flux_x1d.fits"
                    )

                    create_synthetic_x1d(
                        file_path,
                        invalid_flux={150: invalid_value}
                    )

                    # Verify that input validation raises an error
                    with self.assertRaises(ValueError):
                        run_spectral_qc(file_path)


# ============================================================
# TEST EXECUTION
# ============================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
