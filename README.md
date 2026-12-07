# JWST/MIRI Spectral Quality Control

[![Spectral QC Tests](https://github.com/andersonava2626/jwst-miri-spectral-quality-control/actions/workflows/tests.yml/badge.svg)](https://github.com/andersonava2626/jwst-miri-spectral-quality-control/actions/workflows/tests.yml)

A lightweight, interpretable, and customizable quality control
workflow for James Webb Space Telescope (JWST) Mid-Infrared
Instrument (MIRI) Medium Resolution Spectrometer (MRS) data.

Developed as an undergraduate independent research project
at the University of Arizona, Fall 2026.

![Example spectral quality control output](examples/qc_spectrum.png)

*Example spectral QC output for the IRS 3 Channel 1 Long
spectrum, showing candidate features prioritized for manual
review.*

## Project Overview

Large astronomical datasets present challenges for efficient
quality control and manual inspection. This project investigates
methods for identifying unusual spectral features in JWST/MIRI
observations and develops an automated workflow to prioritize
features for further investigation.

The final tool operates directly on Stage 3 extracted spectral
products (X1D files), reducing the amount of data required for
initial quality control screening.

The repository is organized into two complementary components:

- **User-facing spectral QC tool:** A streamlined Jupyter notebook
  and reusable Python module for applying the finalized workflow
  to JWST/MIRI MRS spectra.
- **Research and development:** A collection of notebooks documenting
  the original IRS 3 investigation, methodology development,
  mathematical explanations, and validation process.

Users interested in applying the tool can begin with
[spectral_qc.ipynb](spectral_qc.ipynb), while those interested in
the underlying research can explore the [research directory](research/).

For the IRS 3 dataset, operating directly on X1D products
reduced the required input data volume by approximately 98.9%
compared with the locally downloaded multi-stage dataset.

This reduction demonstrates the practical storage advantage
of X1D-based screening rather than an improvement in
scientific detection performance.

## Project Objectives

- Understand JWST/MIRI spectral data and calibration products.
- Investigate unusual spectral features across pipeline stages.
- Develop an interpretable statistical detection methodology.
- Incorporate measurement uncertainty into detection thresholds.
- Prioritize candidate features for manual investigation.
- Deliver a reusable and customizable spectral QC tool.

## Dataset

The workflow was developed using publicly available JWST
observations of IRS 3.

- **Telescope:** James Webb Space Telescope (JWST)
- **Instrument:** Mid-Infrared Instrument (MIRI)
- **Observing Mode:** Medium Resolution Spectrometer (MRS)
- **Program ID:** 1266
- **Observation ID:** 009
- **Target:** IRS 3
- **Data Source:** Mikulski Archive for Space Telescopes (MAST)

The original FITS files are not included in this repository.

### Original Research and Dataset Reference

The observations used in this project were obtained as part of the Mid-Infrared Characterisation of Nearby Iconic Galaxy Centres (MICONIC) program (JWST Program 1266).

The dataset was selected based on the following publication:

> Peißker, F., et al. (2026). *Dust production in the harsh environment of Sgr A\*: MIRI/JWST observation of the O-rich asymptotic giant branch star IRS 3.* Astronomy & Astrophysics, 712, A79.
>
> [https://doi.org/10.1051/0004-6361/202660243](https://doi.org/10.1051/0004-6361/202660243)

The original study discusses instrumental saturation, spectral artifacts, and additional data reduction procedures, making these observations particularly relevant for investigating automated spectral quality control methods.

This independent study uses publicly available JWST data to develop and evaluate a complementary quality control workflow rather than reproduce the scientific analysis presented in the original publication.

## Methodology

The final workflow uses three complementary statistical
detectors based on the Median Absolute Deviation (MAD):

| Detector | Description |
|---|---|
| Global MAD | Estimates residual variability across the entire spectrum. |
| Regional MAD | Estimates variability within separate wavelength regions. |
| Rolling MAD | Estimates local variability using a moving window. |

The workflow incorporates reported measurement uncertainties
into the detection thresholds and assigns review priorities
based on detector agreement.

| Detector Agreement | Review Priority |
|---|---|
| One detector | Low |
| Two detectors | Medium |
| Three detectors | High |

Consecutive flagged wavelength samples are grouped into
candidate spectral features to support efficient manual review.

## Key Results

The finalized uncertainty-aware workflow was evaluated using
12 IRS 3 X1D spectra.

| Metric | Result |
|---|---:|
| Spectra processed | 12 |
| Flagged wavelength samples | 792 |
| Candidate spectral features | 217 |
| High-priority features | 51 |
| Medium-priority features | 47 |
| Low-priority features | 119 |
| Invalid measurement uncertainties | 12 |
| Total samples requiring review | 804 |

The 804 samples requiring review consist of 792 statistically
flagged wavelength samples and 12 additional samples with
invalid measurement uncertainties.

The standalone implementation reproduced the aggregate
results obtained during methodology development.

Processing all 12 spectra generated 38 CSV reports. All 
spectra were processed successfully, with no file-level 
processing failures.

## Example Outputs

### Spectral Quality Control

The finalized QC workflow identifies unusual spectral features and assigns review priorities based on agreement between the three statistical detectors. The following example demonstrates the workflow applied to the IRS 3 Channel 1 Long spectrum.

![Spectral Quality Control](examples/qc_spectrum.png)

### Spectral Residual Analysis

Residuals relative to the local median baseline highlight unusual spectral deviations and support the identification of candidate features for manual review.

![Spectral Residual Analysis](examples/qc_residuals.png)

### Methodology Development

Progressive refinements to the detection methodology reduced the
number of candidate features requiring manual review from 350 to
217, representing an approximately 38% reduction in the number
of candidate features identified.

This reduction reflects more restrictive detection criteria
rather than a demonstrated improvement in detection accuracy.
Without independently classified spectral features, it is not 
possible to determine whether the excluded candidates represent 
false positives or genuine spectral anomalies.

![Methodology Comparison](examples/methodology_comparison.png)

### Example Reports

The workflow automatically generates structured CSV reports to support efficient spectral quality control and manual investigation.

- [Overall QC Summary](examples/qc_summary.csv) — Aggregate results across all 12 spectra.
- [Candidate Feature Report](examples/candidate_features.csv) — Detailed candidate features identified in the Channel 1 Long spectrum.

Flagged features represent candidates for further investigation rather than confirmed instrumental artifacts.

## Installation

Clone the repository:

```bash
git clone https://github.com/andersonava2626/jwst-miri-spectral-quality-control.git
cd jwst-miri-spectral-quality-control
```

### Option 1: Standalone Spectral QC Tool (Recommended)

For users who only want to run the finalized quality control
workflow (`spectral_qc.ipynb`) or import functions from
`spectral_qc.py`, install the lightweight core dependencies:

```bash
pip install -r requirements.txt
```

The standalone tool operates directly on Stage 3 X1D FITS products and does not require installation of the JWST calibration pipeline.

### Option 2: Full Research Environment

For users who want to reproduce the original data exploration,
methodology development, and research implementation documented
in the `research/` directory, install the research dependencies:

```bash
pip install -r requirements-research.txt
```

This includes all core dependencies as well as the `jwst` package for accessing JWST data models and investigating earlier calibration-stage products.

### Launch Jupyter

```bash
jupyter notebook
```

### Tested Environment

The spectral quality control workflow was developed and tested
using Python 3.12.5 on macOS with the following package versions.

#### Core Environment

| Package | Version |
|---|---|
| Python | 3.12.5 |
| NumPy | 2.2.5 |
| Pandas | 2.2.3 |
| Matplotlib | 3.10.3 |
| Astropy | 7.2.0 |
| SciPy | 1.16.3 |
| IPython | 9.9.0 |
| Jupyter Notebook | 7.5.2 |
| JupyterLab | 4.5.2 |

#### Additional Research Environment

| Package | Version |
|---|---|
| JWST | 3.0.0 |
| GWCS | 1.0.3 |

The additional research packages are not required to run
the standalone spectral QC tool.

These versions document the local development and testing
environment for reproducibility. Dependencies are not strictly
pinned to allow installation flexibility. Compatibility with
other Python and package versions has not been formally validated.

## Using the Spectral QC Tool

1. Download JWST/MIRI MRS Stage 3 X1D FITS files from MAST.
2. Open [spectral_qc.ipynb](spectral_qc.ipynb).
3. Specify the input path and output directory.
4. Adjust detection parameters if desired.
5. Run the notebook from top to bottom.
6. Select a successfully processed spectrum for visualization.
7. Inspect the generated visualizations and CSV reports.

The workflow includes per-file error handling to prevent individual 
processing failures from interrupting an entire batch. Unsuccessful 
files are recorded in `failed_files.csv`, allowing users to investigate 
processing errors while retaining results from successfully processed 
spectra. This report is generated even when no failures occur.

### Customizable Parameters

| Parameter | Default |
|---|---:|
| Local median baseline window | 21 |
| Rolling MAD window | 101 |
| Number of wavelength regions | 6 |
| MAD threshold factor | 5 |
| Measurement uncertainty factor | 5 |

Detailed parameter explanations and example configurations
are provided within the standalone notebook.

### Generated Outputs

- Overall QC summary
- Full sample-level reports
- Flagged sample reports
- Candidate feature reports
- Spectrum and residual visualizations
- Failed-file report containing filenames, file paths, exception types, and error messages

## Using the Python Module

The spectral QC functions are available as a reusable Python
module, allowing users to incorporate the workflow into their
own scripts, notebooks, or data analysis workflows without
running the interactive notebook.

For example, from the repository root:

```python
from spectral_qc import run_spectral_qc

summary, report, flagged_report, feature_report = run_spectral_qc(
    "path/to/spectrum_x1d.fits",
    baseline_window=21,
    rolling_window=101,
    n_regions=6,
    threshold_factor=5,
    uncertainty_factor=5
)
```

The function returns four structured outputs:

| Output | Description |
|---|---|
| `summary` | Dictionary containing aggregate spectral QC metrics. |
| `report` | DataFrame containing sample-level results for the full spectrum. |
| `flagged_report` | DataFrame containing samples requiring further review. |
| `feature_report` | DataFrame containing grouped candidate spectral features. |

The module also provides functions for FITS file discovery,
residual calculation, statistical detection, feature grouping,
and visualization.

See [spectral_qc.py](spectral_qc.py) for the full implementation.

## Automated Testing

The spectral QC module is accompanied by six automated tests
using synthetically generated FITS spectra with controlled
spectral features and data quality edge cases.

| Test | Purpose |
|---|---|
| Flat spectrum | Verify that a constant spectrum produces no false detections under controlled conditions. |
| Injected positive spike | Verify detection of an isolated positive spectral deviation. |
| Injected negative dip | Verify detection of an isolated negative spectral deviation. |
| Consecutive anomalous samples | Verify that adjacent flagged samples are grouped into a single candidate feature. |
| Invalid measurement uncertainties | Verify that invalid uncertainties are identified for review and excluded from statistical detections at those samples. |
| Non-finite flux values | Verify that invalid flux values are rejected appropriately. |

Run the tests from the repository root:

```bash
python3 -m unittest -v test_spectral_qc
```

All six automated tests passed during development and following
repository reorganization.

These tests verify expected computational behavior under
controlled conditions. They do not establish scientific
classification accuracy or replace validation using additional
observational datasets.

The tests generate temporary synthetic FITS files and do not
require downloading the original IRS 3 dataset or installing
the full JWST calibration pipeline.

See [test_spectral_qc.py](test_spectral_qc.py) for the test
implementation.

## Repository Structure

### User-Facing Tool

| File | Description |
|---|---|
| [spectral_qc.ipynb](spectral_qc.ipynb) | Streamlined, customizable notebook for applying the spectral QC workflow. |
| [spectral_qc.py](spectral_qc.py) | Reusable Python module containing the spectral QC functions. |
| [test_spectral_qc.py](test_spectral_qc.py) | Automated tests using synthetic spectra and edge cases. |
| [requirements.txt](requirements.txt) | Core dependencies required to run the spectral QC tool. |

### Research and Development

| File | Description |
|---|---|
| [01_irs3_data_exploration.ipynb](research/01_irs3_data_exploration.ipynb) | Initial data exploration and investigation of JWST/MIRI spectral products. |
| [02_miri_qc_pipeline.ipynb](research/02_miri_qc_pipeline.ipynb) | Development, testing, and refinement of the spectral QC methodology. |
| [03_spectral_qc.ipynb](research/03_spectral_qc.ipynb) | Archived research implementation of the finalized spectral QC methodology. |
| [requirements-research.txt](requirements-research.txt) | Additional dependencies required to reproduce the research investigation. |

### Supporting Resources

| Directory or File | Description |
|---|---|
| [examples/](examples/) | Example visualizations and CSV reports generated using IRS 3 observations. |
| [LICENSE](LICENSE) | Project licensing information. |

The research notebooks document the original investigation and
development process, including the mathematical foundations,
pipeline-stage analysis, and methodology refinements.

The maintained user-facing implementation is provided through
`spectral_qc.py` and `spectral_qc.ipynb`. Research Notebook 03
preserves the original standalone implementation for reference
and reproducibility.

Research Notebook 03 is preserved as a historical snapshot of the 
original standalone implementation at the end of methodology development.
It is not intended to be maintained alongside the reusable Python module.

## Limitations

This workflow is intended for initial spectral quality
control screening rather than definitive artifact classification.

- Flagged features may represent genuine astrophysical
  emission or absorption, instrumental artifacts, or noise.
- Review priorities indicate detector agreement, not the
  probability that a feature is an artifact.
- Detection results depend on user-selected parameters.
- Existing JWST data quality flags are retained for reference.
- The workflow complements rather than replaces the official
  JWST calibration pipeline.
- The methodology was developed and evaluated using the same
  IRS 3 observational dataset. Independent validation across
  additional targets and observing conditions is necessary.
- Detection parameters were selected during exploratory
  methodology development and have not been independently
  optimized using injection-recovery experiments.
- Scientific detection sensitivity and false-positive rates
  have not yet been quantified against independently
  characterized spectral features.
- Spectra containing non-finite wavelength or flux values are
  excluded from analysis and recorded in the failed-file report.
- Samples with invalid measurement uncertainties are identified
  for review but cannot trigger statistical detections. Their
  flux values may still influence baseline and residual
  variability estimates.
- Input files with identical filenames in different directories
  may produce conflicting output filenames.
- A fresh output directory is recommended for each analysis
  to prevent previously generated reports from being confused
  with current results.

### Sensitivity to Oscillatory Spectral Structure

Flagged samples are not distributed uniformly across the evaluated spectra. Channel 2 Medium, Channel 2 Long, and Channel 3 Short collectively account for 603 of the 792 flagged wavelength samples (approximately 76.1%).

The workflow may be sensitive to oscillatory spectral structure, including potential residual instrumental fringing. Because the detection methodology measures deviations from a local median baseline, recurring oscillations may generate multiple candidate features requiring review.

The current implementation does not explicitly distinguish residual fringing from isolated instrumental artifacts or genuine astrophysical features. Incorporating fringe-aware detection and evaluating performance across additional observations would be valuable directions for future development.

## Future Work

- Validate the methodology across additional JWST/MIRI datasets.
- Investigate integration with existing JWST pipeline workflows.
- Develop methods for tracing flagged features across
  calibration stages.
- Explore machine learning approaches for candidate feature
  classification when suitable training data are available.
- Investigate fringe-aware baseline estimation and detection
  methods to distinguish recurring oscillatory structure from
  isolated spectral anomalies.
- Expand automated testing to include more complex synthetic
  spectra, varying noise levels, and realistic spectral structures.
- Evaluate detection sensitivity and false-positive rates using
  independently characterized spectral features and artifacts.
- Conduct injection-recovery experiments using synthetic spikes,
  dips, and line-like features injected into real spectra to
  quantify detection sensitivity, evaluate false-positive rates,
  and assess the choice of detection parameters.

## Acknowledgments

This project was completed as an independent undergraduate
research study at the University of Arizona under the
guidance of:

- Dr. Chi-Kwan Chan
- Dr. Salena Torres Ashton

## Resources

- [JWST Pipeline Documentation](https://jwst-pipeline.readthedocs.io/)
- [JWST User Documentation](https://jwst-docs.stsci.edu/)
- [MAST Data Archive](https://mast.stsci.edu/)

## Author

**Ava Anderson**

University of Arizona | B.S. Astronomy

Minors in Mathematics, Computer Science, and Physics

## License

See [LICENSE](LICENSE) for licensing information.
