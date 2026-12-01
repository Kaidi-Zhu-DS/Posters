# Posters
DATA 1030 Term Project: one-year-ahead regression of active parent militarized interstate dispute counts involving China using annual poster features and historical MID counts.

## Reproduce or inspect the completed models
Use [TRAINING_WORKFLOW](docs/TRAINING_WORKFLOW.md) for the full run order and limitations. Run notebooks inside the repository:
1. src/notebooks/modeling_preparation.ipynb
2. src/notebooks/model_training.ipynb — the single training notebook for all eight methods plus Historical Mean, with completed outputs
3. src/notebooks/model_evaluation.ipynb — CV selection and handoff; final test scoring is commented for the next teammate

The notebooks are already executed; retraining is unnecessary to inspect results. [Feature dictionary](docs/DATA_DICTIONARY.md). Shared code: src/training_pipeline.py. Keep src/revised_pipeline.py for saved-model compatibility. environment.yml pins the training Python/packages; environment-preprocessing.yml documents the upstream preprocessing environment.

## Data and results
The original collection has 5,619 poster records; 4,752 dated posters feed the annual school dataset. Poster X_t predicts the distinct active parent MID count in t+1. Two historical lags reduce the common development modeling period to 49 years (1951–1999). The compact input CSV has 16 columns: 13 full predictors, two year identifiers and the target. The primary without_archive experiment uses 11 predictors. Test has 13 years and is reserved for the next teammate's evaluation.

- Data: data/processed/modeling_preparation/development_modeling.csv
- Protocol: results/modeling_preparation/modeling_protocol.json
- Saved models: results/linear_models/, svm/, decision_tree/, random_forest/, knn/, xgboost/
- CV comparison and selected models: results/model_comparison/
- [Model handoff](results/model_comparison/handoff/README.md)
- Figures: figures/modeling/

CV RMSE: AR-only Ridge 1.5308; persistence 1.5796; best poster model Elastic Net (without archive) 1.6904. Lower is better. These are development CV, not test results. Standardization is training-fold-only. The organizational designer-name marker was excluded after a missing test input was observed; this timing must be disclosed. Raw/candidate preprocessing keeps the extracted feature. Test scores are not used to choose models.

## Upstream collection and preprocessing
See [preprocessing notebooks](docs/PREPROCESSING_AND_EDA_README.md) and [historical candidate handoff](docs/PREPROCESSING_HANDOFF.md). Raw images remain local; saved metadata and processed data are shared. To rebuild the original candidate handoff: python src/build_training_handoff.py. This does not define the final training feature set. report/ contains the midterm PDF; its editable source is not present locally. Code is under src/, figures under figures/, models/scores under results/. Local backup ZIPs are excluded from Git.
