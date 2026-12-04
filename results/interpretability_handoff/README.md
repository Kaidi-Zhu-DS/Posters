# Model Interpretability Handoff

## Overview

This directory contains the completed model evaluation
handoff for the Posters project.

All 95 development-fitted estimators and two deterministic
baseline rules have been evaluated on the 13 held-out
observations (target years 2002–2014).

No estimators were retrained or tuned using test data.

## Files

- `models_for_interpretability.pkl`: Complete fitted models,
  modeling datasets, predictions, metrics, and protocol.
- `interpretability_manifest.csv`: All 95 model records.
- `selected_models_manifest.csv`: 15 CV-selected estimators.
- `serialization_checks.csv`: Prediction consistency checks.

## Input configurations

| Feature set | Predictors |
|---|---:|
| ar_only | 2 |
| poster_only | 9 |
| poster_ar | 11 |

## Model selection

The CV-selected model families are:

- AR only: RidgeAR
- Poster only: DecisionTree
- Poster + AR: ElasticNet

All five random states are retained for each configuration.

The overall CV-selected model family is RidgeAR.
Test performance must not be used to revise model selection.

## Loading the bundle

Run from within the repository using the same environment
as model training and evaluation.

```python
from pathlib import Path
import pickle

ROOT = next(
    folder
    for folder in [
        Path.cwd().resolve(),
        *Path.cwd().resolve().parents
    ]
    if (
        folder
        / "results/interpretability_handoff"
        / "models_for_interpretability.pkl"
    ).is_file()
)

path = (
    ROOT
    / "results/interpretability_handoff"
    / "models_for_interpretability.pkl"
)

with path.open("rb") as file:
    bundle = pickle.load(file)

models = bundle["models"]
dev_model = bundle["development_data"]
test_model = bundle["test_data"]
```

## Retrieve a fitted model

The following example retrieves the combined ElasticNet
model using random state 42.

```python
record = next(
    model for model in models
    if model["model_name"] == "ElasticNet"
    and model["feature_set"] == "poster_ar"
    and model["seed"] == 42
)

estimator = record["estimator"]
features = record["features"]

X_dev = dev_model[features].astype(float)
X_test = test_model[features].astype(float)

y_dev = dev_model[bundle["target"]]
y_test = test_model[bundle["target"]]
```

## Important notes

- Use the exact feature order stored in each model record.
- Scaling is already included in fitted pipelines where
  applicable. Do not apply a second scaler externally.
- Do not refit estimators for interpretation.
- Use development observations as the reference/background
  dataset where appropriate.
- Seed 42 is the fixed representative seed used for
  evaluation diagnostic figures.
- Report interpretability findings as model behavior,
  not causal relationships.
- Only deserialize pickle files from trusted sources.

## Evaluation results

Complete evaluation tables are available under
`results/test_evaluation/`.

Evaluation figures are available under
`figures/evaluation/`.

The evaluation procedure is implemented in
`src/notebooks/model_evaluation.ipynb`.
