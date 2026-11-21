# Run the analysis in order. Script numbers are the run order; folders are stages.
# Select a config with PSYCHEDELICS_RS_FC_CONFIG (default: config/config.yaml).
#
#   make all          preregistered pipeline: participants -> denoising -> FC -> QC -> H1-H4
#                     -> values the manuscript reports (Table 1, power, motion path,
#                        Cohen's d per H3 target, largest residual per test)
#   make robustness   H3-H4 with Schaefer 400 and Power 264 (§4.2)
#   make wholebrain   H3 seed-to-voxel maps (descriptive, §3 H3)
#   make exploratory  E1-E6 (exploratory, §4.5)
#   make sensitivity  variants in config/variants/: motion path (decisions 009, 011),
#                     no distortion correction (017), atlases in the data's space (019)
#   make qc-plots     optional visual QC (carpet plots, QC-FC, motion matching)
#   make notebooks    results notebooks 00-11 -> reports/figures, reports/tables
#   make kernel       register the Jupyter kernel the notebooks use (once)
#   make test         unit tests and lint
#   make manifest     record SHA-256 checksums of the input files (docs/input_manifest.tsv)
#   make check-inputs compare the local input files with docs/input_manifest.tsv
#   make deposit      pack the derived data for upload (deposit/; DEPOSIT_FLAGS=--with-participants
#                     adds group, age and sex of each participant)
#
# Order for the full set of results read by the notebooks:
#   make all robustness wholebrain exploratory sensitivity notebooks

PYTHON ?= python
S := scripts
# Adds the commit, package versions and config of each finished stage to
# provenance.json in the outputs folder of the active config.
PROV = PYTHONPATH=src $(PYTHON) -m psychedelics_rs_fc.provenance

.PHONY: all setup preprocessing fc qc hypotheses confirmatory robustness wholebrain exploratory \
	sensitivity sensitivity-fd05 sensitivity-n67 sensitivity-fd03 sensitivity-fd02 sensitivity-nosdc \
	sensitivity-tpl2009c sensitivity-nonsteady \
	qc-plots notebooks kernel test manifest check-inputs reporting deposit

all: setup preprocessing fc qc confirmatory reporting

setup:
	$(PYTHON) $(S)/00_setup/01_make_participants_tsv.py
	$(PROV) setup

manifest:
	$(PYTHON) $(S)/00_setup/04_input_manifest.py

check-inputs:
	$(PYTHON) $(S)/00_setup/04_input_manifest.py --check

preprocessing:
	$(PYTHON) $(S)/10_preprocessing/10_confound_regression.py
	$(PYTHON) $(S)/10_preprocessing/11_scrub_and_bandpass.py
	$(PROV) preprocessing

fc:
	$(PYTHON) $(S)/20_fc/20_parcel_timeseries.py
	$(PYTHON) $(S)/20_fc/21_fc_matrix.py
	$(PYTHON) $(S)/20_fc/22_seed_timeseries.py
	$(PROV) fc

qc:
	$(PYTHON) $(S)/30_qc/30_motion_summary.py
	$(PYTHON) $(S)/30_qc/31_qcfc_correlation.py
	$(PYTHON) $(S)/30_qc/32_motion_match_groups.py
	$(PYTHON) $(S)/30_qc/33_effective_dof.py
	$(PROV) qc

hypotheses:
	$(PYTHON) $(S)/40_confirmatory/40_h1_within_dmn.py
	$(PYTHON) $(S)/40_confirmatory/41_h2_dmn_between_network.py
	$(PYTHON) $(S)/40_confirmatory/42_h3_seed_emotional.py
	$(PYTHON) $(S)/40_confirmatory/43_h4_subcortical.py
	$(PROV) hypotheses

confirmatory: hypotheses
	$(PYTHON) $(S)/40_confirmatory/45_sensitivity_meditation.py
	$(PYTHON) $(S)/40_confirmatory/46_sensitivity_influential.py
	$(PROV) confirmatory

# Values the manuscript reports outside the hypothesis tests: Table 1, power,
# exclusions along the FD threshold path, Cohen's d per H3 target, the largest
# ANCOVA residual per test (read by manuscript/make_numbers.py, make_tables.py
# and the notebooks).
reporting:
	$(PYTHON) $(S)/60_reporting/60_sample_characteristics.py
	$(PYTHON) $(S)/60_reporting/61_power.py
	$(PYTHON) $(S)/60_reporting/62_motion_rule_path.py
	$(PYTHON) $(S)/60_reporting/63_h3_target_effects.py
	$(PYTHON) $(S)/60_reporting/64_influential_residuals.py
	$(PROV) reporting

# Derived data for a public deposit; nothing is uploaded.
deposit:
	$(PYTHON) $(S)/70_deposit/70_build_deposit.py $(DEPOSIT_FLAGS)

robustness:
	$(PYTHON) $(S)/20_fc/20_parcel_timeseries.py --n-parcels 400
	$(PYTHON) $(S)/20_fc/22_seed_timeseries.py --n-parcels 400
	$(PYTHON) $(S)/20_fc/22_seed_timeseries.py --power264
	$(PYTHON) $(S)/40_confirmatory/42_h3_seed_emotional.py --n-parcels 400
	$(PYTHON) $(S)/40_confirmatory/43_h4_subcortical.py --n-parcels 400
	$(PYTHON) $(S)/40_confirmatory/42_h3_seed_emotional.py --power264
	$(PYTHON) $(S)/40_confirmatory/43_h4_subcortical.py --power264
	$(PROV) robustness

wholebrain:
	$(PYTHON) $(S)/40_confirmatory/44_h3_wholebrain.py
	$(PROV) wholebrain

# E3-E4 read the E5 values (analysis-plan inputs, decision 016), so 54 runs first.
exploratory:
	$(PYTHON) $(S)/50_exploratory/50_e1_graph_theory.py
	$(PYTHON) $(S)/50_exploratory/51_e2_dmn_participation.py
	$(PYTHON) $(S)/50_exploratory/54_e5_transmodal_unimodal.py
	$(PYTHON) $(S)/50_exploratory/52_e3_bb_users.py
	$(PYTHON) $(S)/50_exploratory/53_e4_bb_full.py
	$(PYTHON) $(S)/50_exploratory/55_e6_thalamic_nuclei.py
	$(PROV) exploratory

# Sensitivity variants (config/variants/*.yaml inherit config/config.yaml).
# fd05 and fd02 denoise at their own FD threshold; n67 reuses fd05's denoising
# and FC, fd03 and nosdc reuse the primary run's (paths.upstream,
# 03_link_upstream.py); tpl2009c reuses the primary run's denoising only and
# recomputes the FC, after the overlap check of decision 019 (script 39);
# nonsteady recomputes denoising and FC with the non-steady-state regressors
# (decision 020).
V := config/variants

sensitivity: sensitivity-fd05 sensitivity-n67 sensitivity-fd03 sensitivity-fd02 sensitivity-nosdc \
	sensitivity-tpl2009c sensitivity-nonsteady

sensitivity-fd05:
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd05.yaml $(MAKE) preprocessing fc qc hypotheses

sensitivity-n67: sensitivity-fd05
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/n67.yaml $(PYTHON) $(S)/00_setup/03_link_upstream.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/n67.yaml $(MAKE) qc hypotheses

sensitivity-fd03:
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd03.yaml $(PYTHON) $(S)/00_setup/03_link_upstream.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd03.yaml $(MAKE) qc hypotheses

sensitivity-nosdc:
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/nosdc.yaml $(PYTHON) $(S)/00_setup/03_link_upstream.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/nosdc.yaml $(MAKE) qc hypotheses

sensitivity-tpl2009c:
	$(PYTHON) $(S)/30_qc/39_atlas_space_overlap.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/tpl2009c.yaml $(PYTHON) $(S)/00_setup/03_link_upstream.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/tpl2009c.yaml $(MAKE) fc qc hypotheses

sensitivity-nonsteady:
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/nonsteady.yaml $(MAKE) preprocessing fc qc hypotheses

sensitivity-fd02:
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd02.yaml $(MAKE) preprocessing
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd02.yaml $(PYTHON) $(S)/20_fc/20_parcel_timeseries.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd02.yaml $(PYTHON) $(S)/20_fc/21_fc_matrix.py
	PSYCHEDELICS_RS_FC_CONFIG=$(V)/fd02.yaml $(MAKE) qc

qc-plots:
	$(PYTHON) $(S)/30_qc/35_plot_denoising_diagnostics.py
	$(PYTHON) $(S)/30_qc/36_plot_qcfc_diagnostics.py
	$(PYTHON) $(S)/30_qc/37_plot_motion_match_diagnostics.py
	$(PYTHON) $(S)/30_qc/38_build_carpet_plot_viewer.py

# PYTHONHASHSEED=0: the TrueType subset matplotlib embeds in a PDF depends on
# Python's set order; with the seed fixed, every figure file reproduces byte for byte.
notebooks:
	PYTHONHASHSEED=0 $(PYTHON) -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.record_timing=False notebooks/[0-9][0-9]_*.ipynb

kernel:
	$(PYTHON) -m ipykernel install --user --name psychedelics-rs-fc --display-name "Python (psychedelics-rs-fc)"

test:
	ruff check src/ scripts/ tests/
	ruff format --check src/ scripts/ tests/
	pytest tests/
