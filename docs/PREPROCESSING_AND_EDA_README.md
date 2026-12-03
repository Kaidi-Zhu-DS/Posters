# Collection, preprocessing and preparation notebooks

| Notebook | Purpose |
|---|---|
| src/notebooks/poster_data.ipynb | Collect poster images and website metadata with validation and logging. |
| src/notebooks/military_data.ipynb | Prepare the annual China active parent MID count target. |
| src/notebooks/poster_preprocessing.ipynb | Parse dates and physical dimensions, extract visual/metadata/archive candidate features, and aggregate annual means with availability records. |
| src/notebooks/modeling_preparation_with_EDA.ipynb | Select the final nine poster inputs, construct two historical MID lags, establish 49 common development years, run development EDA and save three input sets plus time-CV assignments. |
| src/notebooks/model_training.ipynb | Tune six algorithms in three input groups, add AR Ridge and baseline references, and export all 95 fitted models. |

Original preprocessing outputs intentionally retain more candidate features than current model X. Raw/poster-level/annual candidate records are preserved, including unavailable values and denominators. Numerical model scaling is not written into preprocessing CSVs; training-fold pipelines handle it.

## Current training inputs
poster_only=9; ar_only=2; poster_ar=11. The compact CSV is data/processed/modeling_preparation/development_modeling.csv, 49 rows and 14 columns. Start preparation from the original 51-row development.csv, build lags before trimming the two initialization years, and use identical years/folds for all groups. Archive annotations are retrospective and are not inputs to this current comparison.

The original 12-poster-feature EDA was provisional. The final feature revision followed observation of test-input missingness; its timing is disclosed. No claim is made that all final feature decisions were independent of test-input inspection.

## Current EDA and documentation
Development EDA figures are in figures/modeling_preparation/; the candidate hyperparameter figure is figures/modeling/hyperparameter_search_spaces.png. Historical upstream X-only figures in figures/x_eda and figures/selected_x remain candidate-feature descriptions, not the final model feature list.

See [DATA_DICTIONARY.md](DATA_DICTIONARY.md) for final columns, [TRAINING_WORKFLOW.md](TRAINING_WORKFLOW.md) for training and test handoff, and [PREPROCESSING_HANDOFF.md](PREPROCESSING_HANDOFF.md) for upstream candidate-data construction. The current complete handoff is results/model_handoff/, not the earlier model_comparison/handoff/ directory.
