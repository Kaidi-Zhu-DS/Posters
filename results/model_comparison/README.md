# Development CV results

- all_runs.csv: 95 per-seed CV-selected fitted-model records, not test scores.
- cv_summary.csv: 19 model/input combinations averaged across five seeds, plus Persistence and Historical Mean (21 rows).
- best_hyperparameters.csv: parameter values selected within each model/input/seed run.
- hyperparameter_search_spaces.csv: candidate values explored, not selected winners.

mean_cv_rmse is the mean fold RMSE, averaged across seeds in the summary. std_seed_rmse measures variation across algorithm repeats. mean_fold_sd_rmse is the mean of fold SDs across seeds, describing different historical validation periods; it is not a confidence interval. Model groups are compared on the same 49 development years and four time folds. Complete test-ready model objects are in ../model_handoff/, without model-family or seed filtering.
