# Machine Learning Methodology

## CTR Prediction

CTR training uses campaign, advertiser, platform, device, country, ad, hour, day-of-week, cost, revenue, historical CTR, and historical conversion rate features. Records are sorted in time and split chronologically. Historical campaign counters are computed before the current event to prevent target leakage.

The available implementation is logistic regression with balanced classes. XGBoost can be added as an optional alternate estimator when `xgboost` is installed. Evaluation uses ROC-AUC, precision, recall, and F1.

## Conversion Prediction

Conversion training predicts the probability that an interaction becomes a conversion. The implementation uses Random Forest with balanced classes. XGBoost can be enabled as an optional estimator. A time-based holdout is required for production reporting; the synthetic module uses a chronological split.

## Anomaly Detection

Two signals are supported: statistical z-scores and scikit-learn Isolation Forest. Scores indicate unusual values for investigation. They are not confirmed-fraud decisions.

## Target Leakage Controls

- Historical CTR and conversion rates exclude the current event.
- Training and validation use chronological splits.
- Event-type targets are not included as feature columns.
- Campaign identifiers are categorical, not proxy values for future performance.

## Persistence

Trained models are persisted as versioned joblib files in `ml/artifacts` and accompanied by JSON metadata containing model name, version, UTC creation time, and metrics.

## Runtime Requirements

Install `pandas`, `numpy`, `scikit-learn`, `joblib`, and optionally `xgboost` before training or prediction jobs.
