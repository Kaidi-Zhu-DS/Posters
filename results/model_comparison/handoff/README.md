# CV-selected models and benchmarks

Use manifest.json for paths relative to the repository root and exact feature ordering. Import src/training_pipeline.py before loading XGBoost wrappers. The selected poster models and AR-only Ridge models are already fitted on all 49 development observations. Persistence is the rule y_hat = mid_lag1; Historical Mean is the saved development mean. No fitting on test is allowed.

The primary selection uses without_archive (11 predictors), minimum mean four-fold chronological CV RMSE per seed. All five repeats are provided; deterministic repeated models need not differ. CV comparison is in cv_comparison.csv. This handoff is for the next teammate to evaluate test and interpret; no test outcomes have been scored in this revision. The excluded feature was identified after missing test input inspection, which must be disclosed.

To evaluate, open src/notebooks/missing_value+model_evaluation.ipynb and explicitly uncomment its final test evaluation call. It constructs correct yearly MID lags and scores all 13 test years. Do not use test results to tune or reselect models.
