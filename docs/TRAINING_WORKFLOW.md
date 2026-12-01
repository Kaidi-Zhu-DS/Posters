# Training and model handoff

## Required notebook order
1. src/notebooks/modeling_preparation.ipynb: input availability audit; 49-row modeling data; shared feature protocol and four expanding time folds.
2. src/notebooks/model_training.ipynb: all eight methods plus Historical Mean, with completed outputs. No need to rerun to inspect or load saved models.
3. src/notebooks/model_evaluation.ipynb: merged CV comparison, frozen per-seed poster model selections and model handoff. Test evaluation is deliberately commented for the next teammate.

All model training, including the linear models and benchmarks, is consolidated in model_training.ipynb. The separate linear-model notebook has been removed; its prior contents are backed up locally. Candidate preprocessing and historical EDA remain available; the last EDA section uses the final feature set. Source of truth: src/training_pipeline.py and results/modeling_preparation/modeling_protocol.json. revised_pipeline.py is a compatibility shim required by existing XGBoost pickle files.

## Final inputs and preprocessing
The organizational designer-name marker is excluded. Full = 13 predictors; without_archive = 11. Compact development data: data/processed/modeling_preparation/development_modeling.csv, 49 rows and 16 columns. No imputation. StandardScaler is fitted in each CV training fold for Ridge, Elastic Net, SVR and KNN; trees are unscaled. XGBoost early stopping uses an inner chronological holdout, followed by full-fold refitting.

The exclusion decision followed observation of a missing test input. Disclose this revision; it is not pristine untouched-test feature selection, and missingness alone is not a rubric-approved reason to drop columns. No test outcomes have been scored by this final experiment. No automatic missing-column deletion is used.

## Results
- results/linear_models/elastic_net/ and results/linear_models/ridge_ar/
- results/svm/, decision_tree/, random_forest/, knn/, xgboost/
- results/modeling_preparation/: protocol and input availability audit
- results/model_comparison/: merged CV results, selected models and handoff/
- figures/modeling/: final-model comparison and feature-correlation figures

The handoff manifest lists five Elastic Net and five AR Ridge models, exact feature order, persistence rule and Historical Mean constant. Run the explicit commented test call only after selection is confirmed. No model refitting is needed. RMSE is minimized. AR and persistence remain stronger CV benchmarks than the selected poster model. Fold SD is descriptive time-period variability, not a confidence interval; deterministic seed repeats need not differ.

## Git and backups
Superseded corresponding model results were backed up before replacement. Local backup ZIP files under results/notebook_backups are ignored by Git. Original raw data and candidate-feature CSVs are not removed. Old model_evaluation experiments are local-only. Do not use git add . because unrelated untracked collection/research files may also exist.
