# Posters

DATA 1030 project: predict the number of distinct active parent militarized interstate disputes involving China in year t+1 using annual poster features from year t and/or observed MID history.

## Current notebooks

1. [modeling_preparation_with_EDA.ipynb](src/notebooks/modeling_preparation_with_EDA.ipynb): select features, construct two MID lags, check inputs, describe development data, and save identical chronological CV folds.
2. [model_training.ipynb](src/notebooks/model_training.ipynb): tune models, save development CV scores/predictions and fitted models, and export the complete model handoff.

Training has completed. The next teammate performs test evaluation and interpretation; there is no completed evaluation notebook in this local handoff. Saved models can be loaded without repeating training. New preparation/training notebooks are self-contained and do not require a separate training_pipeline.py helper.

## Data and matched input comparisons

The collection contains 5,619 unique poster records, of which 4,752 dated 1949–2013 enter the annual school dataset. The original split has 51 development years, one embargo year and 13 test years. Constructing two historical lags establishes a common modeling period of 1951–1999: 49 observations.

| Input group | Predictors | Count |
|---|---|---:|
| poster_only | Nine selected poster features | 9 |
| ar_only | mid_lag1 and mid_lag2 | 2 |
| poster_ar | Poster features plus both MID lags | 11 |

All three input groups use the same observations and four time folds (six validation years per fold; gap=1). Seeds: 0, 42, 123, 2026, 3407. The compact modeling CSV has 49 rows and 14 columns: 11 possible predictors, two year identifiers and the target. Archive annotations are not predictors in these three current experiments.

- [Model input CSV](data/processed/modeling_preparation/development_modeling.csv)
- [Protocol](results/modeling_preparation/modeling_protocol.json)
- [Feature dictionary](docs/DATA_DICTIONARY.md)
- [Workflow and test handoff instructions](docs/TRAINING_WORKFLOW.md)

## Results and complete model handoff

Elastic Net, SVR, Decision Tree, Random Forest, XGBoost and KNN are trained in each of the three input groups, using five seeds: 90 models. AR-only Ridge contributes five more. Persistence and Historical Mean are additional prediction rules, not fitted model objects.

- Individual fitted models, search results, fold scores and CV predictions: results/linear_models/elastic_net/, results/linear_models/ridge_ar/, results/svm/, results/decision_tree/, results/random_forest/, results/knn/, results/xgboost/.
- [All 95 runs](results/model_comparison/all_runs.csv), [CV summary](results/model_comparison/cv_summary.csv), [best parameters](results/model_comparison/best_hyperparameters.csv).
- [Handoff instructions](results/model_handoff/README.md): all_models_for_test.pkl, all_models_manifest.csv, baseline_rules.json. All seeds are retained, without filtering model-family winners.
- Development EDA: figures/modeling_preparation/. Candidate hyperparameter figure: figures/modeling/hyperparameter_search_spaces.png.

RMSE is the primary tuning metric; MAE is secondary. Scaling is fitted inside CV training folds for Ridge, Elastic Net, SVR and KNN; trees are not scaled. XGBoost early stopping uses an internal chronological holdout, followed by full training-fold refitting. No imputation is used. Seed SD and variation across historical folds measure different sources of variability; identical deterministic repeats are expected.

## Reproducibility and limitations

Use environment.yml for pinned training dependencies and results/modeling_preparation/training_environment.json for the recorded runtime. Use environment-preprocessing.yml for the upstream preprocessing environment. The feature revision occurred after test-input missingness was inspected; disclose that timing. This export does not evaluate test outcomes. Test results must not be used to tune parameters or choose seeds.

Original candidate preprocessing and raw metadata are preserved; raw images remain local. See [preprocessing overview](docs/PREPROCESSING_AND_EDA_README.md). report/ contains the existing midterm PDF, whose editable source is not available here. Code is licensed under LICENSE. Local backup ZIPs and notebook checkpoints should not be committed.
