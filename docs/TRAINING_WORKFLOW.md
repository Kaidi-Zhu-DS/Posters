# Training and complete-model handoff

## Run order
1. src/notebooks/modeling_preparation_with_EDA.ipynb: start from data/processed/training_handoff/development.csv, select nine poster features, construct two lags, retain the common 49 years, check values, produce development EDA and save data/metadata/CV assignments.
2. src/notebooks/model_training.ipynb: read the saved protocol and modeling CSV, verify hashes and folds, train all models, save records and export all 95 fitted models. No winner filtering is performed.

Both notebooks contain their own code and have completed training outputs. Test evaluation/interpretation is the next teammate's task. There is no current model_evaluation.ipynb. Do not rerun training merely to load or inspect a saved model.

## Protocol
- Inputs: poster_only (9), ar_only (2), poster_ar (11).
- Common development years: poster years 1951–1999, target years 1952–2000.
- Four expanding folds; validation size=6, gap=1. Seeds=[0,42,123,2026,3407]. No shuffling or seed-dependent time splits.
- Select hyperparameters within each model/input/seed by mean four-fold RMSE. Save MAE and training error as diagnostics.
- StandardScaler is fitted inside CV pipelines for Ridge, Elastic Net, SVR and KNN. Trees are unscaled. No imputer is used.
- XGBoost early stopping uses the final four years of each training fold, separated by one year, to choose tree count. Refit that tree count on the whole training fold, then score the untouched outer validation fold. Development refit follows the same rule.
- The protocol and data hashes guard against mixing old results. Current source of truth: results/modeling_preparation/modeling_protocol.json.

## Files to inspect
- data/processed/modeling_preparation/development_modeling.csv: 49 rows x 14 columns.
- results/modeling_preparation/: protocol, CV assignments, feature diagnostics, baseline rules/scores and environment records.
- results/model_comparison/: all_runs.csv (95), cv_summary.csv (21 model/input or baseline rows), best_hyperparameters.csv and hyperparameter_search_spaces.csv.
- Per-algorithm directories contain fitted models, metadata, runs.csv, summary.csv, fold_scores.csv, cv_predictions.csv, grid_search.csv and training_config.json.
- results/model_handoff/: all_models_for_test.pkl, all_models_manifest.csv and baseline_rules.json. No selected-seed or selected-family package is needed.

## For the test teammate
The pickle has models (95 entries) and baseline_rules (2 rules). Each model entry has an estimator and its features in order. Call estimator.predict(test_model[features]); do not refit scalers/models. Exported XGBoost objects are ordinary fitted XGBRegressor instances, not notebook-defined wrappers. Use the saved Python/package environment.

Construct MID lags from a continuous calendar-year history, including the embargo and earlier test years as observed at each sequential forecast origin. Do not compute shift only inside the test subset. Use all 13 test years; do not delete incomplete years or invent imputation. Check retained input availability before prediction. Persistence predicts mid_lag1; Historical Mean uses its saved development mean, never a test mean.

Report test RMSE/MAE per model/input/seed and mean/SD across the five seeds for each model/input combination. Do not average all 95 scores together, select the best seed on test, or introduce prediction averaging/rounding/clipping without a development-validated protocol. Evaluating all methods is a predeclared benchmark comparison, not permission to repeatedly tune against test outcomes.

The input-feature revision followed inspection of test-input missingness; disclose this. The final export is marked test_evaluated=False. Deterministic seed repeats may coincide; fold SD is descriptive variation across periods, not a confidence interval.


## Portable text hashes
Preparation and training normalize text line endings to CRLF before hashing. This preserves existing Windows-generated protocol/data identifiers across Windows, Linux and macOS. It does not alter predictor values, fitted models or scores.
