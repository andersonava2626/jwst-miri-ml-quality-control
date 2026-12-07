# Research and Methodology Development

This directory documents the research and development process
behind the JWST/MIRI Spectral Quality Control tool, completed
as an undergraduate independent study at the University of
Arizona in Fall 2026.

## Research Overview

The project initially explored machine learning approaches
for identifying unusual spectral features in JWST/MIRI MRS
observations of IRS 3.

Due to the size of the observational dataset and the importance
of interpretability, the project evolved toward a lightweight,
statistical quality control workflow that operates directly
on Stage 3 extracted spectral products (X1D files).

## Research Notebooks

The notebooks are intended to be explored in chronological order.

### 01 — Data Exploration

[Open Notebook](01_irs3_data_exploration.ipynb)

- Introduction to the observational dataset.
- Exploration of JWST/MIRI spectral products.
- Investigation of FITS file structures and spectral data.
- Identification of unusual spectral features.
- Exploration of detector-level data quality flags.

### 02 — Methodology Development

[Open Notebook](02_miri_qc_pipeline.ipynb)

- Investigation of spectral features across calibration stages.
- Development of statistical detection methods.
- Comparison of global, regional, and rolling MAD detectors.
- Incorporation of measurement uncertainty.
- Refinement of candidate feature detection and review priorities.

### 03 — Final Research Implementation

[Open Notebook](03_spectral_qc.ipynb)

- Consolidation of the finalized detection methodology.
- Customizable detection parameters.
- Batch processing of X1D spectra.
- Generation of visualizations and structured QC reports.
- Comparison with results obtained during methodology development.

## Reproducing the Research

Install the research dependencies from the repository root:

    pip install -r requirements-research.txt

The original observational FITS files are not included in
this repository and must be obtained from MAST.

The notebooks expect the observational data to be stored in
the `data/IRS3/` directory at the repository root.

The research notebooks require additional calibration-stage
products beyond the X1D files used by the user-facing tool.

## Research Implementation vs. User-Facing Tool

These notebooks preserve the original research and methodology
development process.

Notebook 03 retains the original standalone implementation
for reference and reproducibility. Future improvements to the
reusable tool should be made in the Python module and
user-facing notebook located at the repository root.

- [User-facing notebook](../spectral_qc.ipynb)
- [Reusable Python module](../spectral_qc.py)
- [Automated tests](../test_spectral_qc.py)

## Additional Information

See the [main project README](../README.md) for dataset
references, methodology summaries, quantitative results,
example outputs, limitations, and acknowledgments.
