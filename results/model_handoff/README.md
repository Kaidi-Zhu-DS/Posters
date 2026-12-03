# Complete model handoff for test evaluation

- all_models_for_test.pkl: 95 development-fitted models plus baseline prediction rules and the shared protocol.
- all_models_manifest.csv: one row per model/input/seed with exact predictor order, CV-selected parameters and CV scores.
- baseline_rules.json: persistence column rule and saved Historical Mean constant.

Six algorithms x three input sets x five seeds = 90 models; AR-only Ridge x five seeds = five more. No seed or algorithm winner has been filtered. Standardization is included in fitted pipelines where needed. No retraining is required. Test outcomes were not evaluated by the export.

Load pickle, iterate bundle["models"], select test_model[record["features"]] in that order, then call record["estimator"].predict(). Historical lags must be aligned by calendar year, not shifted only within test. Persistence uses mid_lag1; Historical Mean uses the saved development mean. Group test scores by model and input set to report mean/SD across seeds. Do not average all 95 together or choose seeds/tune parameters using test performance.

See the [workflow](../../docs/TRAINING_WORKFLOW.md) for full instructions.
