# Model data dictionary

Annual poster features are means of available poster-level observations. Binary poster indicators become proportions among known records. Original measurement units are retained in the CSV; scaling happens inside training folds.

| Feature | Type / unit | Description |
|---|---|---|
| red_ratio_mean | Continuous proportion, 0–1 | Annual mean proportion of pixels meeting the red-pixel threshold |
| saturation_mean_mean | Continuous, 0–1 | Annual mean of image-level mean HSV saturation |
| lightness_mean_mean | Continuous, CIELAB L*, 0–100 | Annual mean of image-level mean lightness |
| lightness_std_mean | Continuous, CIELAB L* units | Annual mean of within-image lightness standard deviation |
| size_area_cm2_mean | Continuous, cm² | Annual mean physical printed area |
| size_aspect_ratio_mean | Continuous ratio, at least 1 | Annual mean long-side/short-side ratio |
| title_han_count_mean | Continuous mean count, Han characters | Annual mean Chinese-title Han-character count |
| designer_has_identified_mean | Continuous proportion, 0–1 | Proportion of posters with an identified designer entity |
| publisher_military_name_marker_mean | Continuous proportion, 0–1 | Annual mean name-wording indicator; not verified military affiliation |
| mid_lag1 | Discrete numerical count | Active MID count in poster year t, observed before forecasting t+1 |
| mid_lag2 | Discrete numerical count | Active MID count in year t-1 |
| poster_year | Calendar-year identifier | Feature year t; not a predictor |
| target_year | Calendar-year identifier | Outcome year t+1; not a predictor |
| y_active_mid_count | Discrete nonnegative integer count; target | Distinct active parent disputes involving China in target_year |

## Input groups
- poster_only: the nine poster features above.
- ar_only: the two MID lags.
- poster_ar: all 11 predictors.

The modeling CSV has 49 rows (poster years 1951–1999) and 14 columns. Every input group uses the same years and CV folds. No dummy encoding is needed for these numeric predictors. Retrospective archive labels and the organizational designer-name marker remain in historical candidate preprocessing but are not current inputs.

The feature selection revision followed inspection of a missing test input; preserve this disclosure. The current models assume historical MID counts through year t are available at each sequential forecast origin. This is participation in active disputes, not conflict onset, initiation or severity.
