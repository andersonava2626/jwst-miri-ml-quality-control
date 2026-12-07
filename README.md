# JWST/MIRI Spectral Quality Control

A lightweight, interpretable, and customizable quality control
workflow for James Webb Space Telescope (JWST) Mid-Infrared
Instrument (MIRI) Medium Resolution Spectrometer (MRS) data.

Developed as an undergraduate independent research project
at the University of Arizona, Fall 2026.

## Project Overview

Large astronomical datasets present challenges for efficient
quality control and manual inspection. This project investigates
methods for identifying unusual spectral features in JWST/MIRI
observations and develops an automated workflow to prioritize
features for further investigation.

The final tool operates directly on Stage 3 extracted spectral
products (X1D files), reducing the amount of data required for
initial quality control screening.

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
- **Target:** IRS 3
- **Data Source:** Mikulski Archive for Space Telescopes (MAST)

The original FITS files are not included in this repository.

### Original Research and Dataset Reference

The observations used in this project were obtained as part of the Mid-Infrared Characterisation of Nearby Iconic Galaxy Centres (MICONIC) program (JWST Program 1266).

The dataset was selected based on the following publication:

> Peißker, F., et al. (2026). *Dust production in the harsh environment of Sgr A*: MIRI/JWST observation of the O-rich asymptotic giant branch star IRS 3.* Astronomy & Astrophysics, 712, A79.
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

The standalone implementation reproduced the aggregate
results obtained during methodology development.

Processing all 12 spectra generated 38 CSV reports. All 
spectra were processed successfully, with no file-level 
processing failures.

Using X1D products for initial screening also reduced the
required input data volume by approximately 98.9% compared
with the locally downloaded multi-stage dataset.

## Example Outputs

### Spectral Quality Control

The finalized QC workflow identifies unusual spectral features and assigns review priorities based on agreement between the three statistical detectors. The following example demonstrates the workflow applied to the IRS 3 Channel 1 Long spectrum.

![Spectral Quality Control](examples/qc_spectrum.png)

### Spectral Residual Analysis

Residuals relative to the local median baseline highlight unusual spectral deviations and support the identification of candidate features for manual review.

![Spectral Residual Analysis](examples/qc_residuals.png)

### Methodology Development

Progressive refinements to the detection methodology reduced the number of candidate features requiring manual review from 350 to 217, representing an approximately 38% reduction in review workload.

![Methodology Comparison](examples/methodology_comparison.png)

### Example Reports

The workflow automatically generates structured CSV reports to support efficient spectral quality control and manual investigation.

- [Overall QC Summary](examples/qc_summary.csv) — Aggregate results across all 12 spectra.
- [Candidate Feature Report](examples/candidate_features.csv) — Detailed candidate features identified in the Channel 1 Long spectrum.

Flagged features represent candidates for further investigation rather than confirmed instrumental artifacts.

## Repository Structure

| File | Description |
|---|---|
| [01_irs3_data_exploration.ipynb](01_irs3_data_exploration.ipynb) | Initial data exploration and investigation of JWST/MIRI spectral products. |
| [02_miri_qc_pipeline.ipynb](02_miri_qc_pipeline.ipynb) | Development, testing, and refinement of the spectral QC methodology. |
| [03_spectral_qc.ipynb](03_spectral_qc.ipynb) | Final standalone, customizable spectral QC tool. |

Notebooks 01 and 02 document the research and development
process. Notebook 03 provides the finalized workflow for
application to additional spectra.

## Installation

Clone the repository:

```bash
git clone https://github.com/andersonava2626/jwst-miri-spectral-quality-control.git
cd jwst-miri-spectral-quality-control
```

### Option 1: Standalone Spectral QC Tool (Recommended)

For users who only want to run the finalized quality control workflow (`03_spectral_qc.ipynb`), install the lightweight core dependencies:

```bash
pip install -r requirements.txt
```

The standalone tool operates directly on Stage 3 X1D FITS products and does not require installation of the JWST calibration pipeline.

### Option 2: Full Research Environment

For users who want to reproduce the data exploration and methodology development documented in Notebooks 01 and 02, install the research dependencies:

```bash
pip install -r requirements-research.txt
```

This includes all core dependencies as well as the `jwst` package for accessing JWST data models and investigating earlier calibration-stage products.

### Launch Jupyter

```bash
jupyter notebook
```

## Using the Spectral QC Tool

1. Download JWST/MIRI MRS Stage 3 X1D FITS files from MAST.
2. Open `03_spectral_qc.ipynb`.
3. Specify the input path and output directory.
4. Adjust detection parameters if desired.
5. Run the notebook from top to bottom.
6. Inspect the generated visualizations and CSV reports.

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
- Further validation across additional targets and observing
  conditions is necessary.
- Spectra containing non-finite wavelength or flux values are
  excluded from analysis and recorded in the failed-file report.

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
