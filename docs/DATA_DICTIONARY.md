# Final Model Feature Documentation — final

All features are annual averages calculated from available poster-level observations.

| Category | Feature | Data Type / Unit | Description | Selection Rationale |
|---|---|---|---|---|
| Visual | red_ratio_mean | Continuous proportion, 0–1 | Mean proportion of red pixels | Captures red-color prevalence |
| Visual | saturation_mean_mean | Continuous, 0–1 | Mean color saturation | Measures color vividness |
| Visual | lightness_mean_mean | Continuous, CIELAB L* (0–100) | Mean image lightness | Represents overall brightness |
| Visual | lightness_std_mean | Continuous, CIELAB L* units | Mean within-image lightness standard deviation | Captures brightness variation |
| Visual | size_area_cm2_mean | Continuous, cm² | Mean printed area | Represents physical poster size |
| Visual | size_aspect_ratio_mean | Continuous ratio, ≥1 | Mean ratio of the longer side to the shorter side | Captures poster shape |
| Metadata | title_han_count_mean | Continuous mean count, Han characters | Mean Chinese character count in titles | Measures title length |
| Metadata | designer_has_identified_mean | Continuous proportion, 0–1 | Proportion with identified designer entities | Captures designer attribution |
| Metadata | publisher_military_name_marker_mean | Continuous proportion, 0–1 | Proportion with military publisher-name markers | Captures military-related wording |
| Archive | archive_theme_military_mean | Continuous proportion, 0–1 | Proportion with military-theme labels | Captures military-themed content |
| Archive | archive_tag_military_personnel_mean | Continuous proportion, 0–1 | Proportion with military-personnel tags | Captures military personnel references |

Note: Proportions use nonmissing records as their denominator. Name markers indicate wording rather than verified affiliations. Archive labels are retrospective website annotations.

## Model inputs and targets

The table above has 11 poster features: nine contemporary features and two retrospective archive indicators. `full` uses all 11 plus the following two lags (13 X); `without_archive` excludes the archive pair (11 X). Archive indicators are not part of the primary historical forecasting experiment.

| Column | Type / unit | Meaning |
|---|---|---|
| mid_lag1 | Discrete numerical count | Active China MID count in poster year t, available at the sequential forecast origin |
| mid_lag2 | Discrete numerical count | Active China MID count in t-1 |
| poster_year | Calendar year identifier | Poster feature year t; excluded from X |
| target_year | Calendar year identifier | Outcome year t+1; excluded from X |
| y_active_mid_count | Discrete numerical count, target | Distinct active parent disputes involving China in target year; excluded from X |

StandardScaler is fitted inside CV training folds for Ridge, Elastic Net, SVR and KNN. Trees are not scaled. This version uses no imputation. The saved compact development table has 49 rows and 16 columns; all features are measured before scaling.

## Extracted but excluded from the final model

| Feature | Type / unit | Meaning / status |
|---|---|---|
| designer_org_name_marker_mean | Continuous proportion, 0–1 | Annual mean of automated organizational-name wording indicators among known records. Preserved in candidate preprocessing, excluded in final. |

Exclusion was decided after seeing one missing test input (poster year 2005). This timing is disclosed; absence of matches is not equivalent to unknown metadata. No claim is made that missingness alone satisfies the course feature-deletion rule. Earlier selected-feature tables and EDA described a provisional 12-poster-feature set.
