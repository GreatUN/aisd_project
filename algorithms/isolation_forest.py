from sklearn.ensemble import IsolationForest


def iqr_mask(values):
    q1, q3 = values.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)


def find_anomalies(X):
    model = IsolationForest(
        n_estimators=100,
        max_samples=256,
        contamination=0.01,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X)
    anomaly_score = -model.score_samples(X)
    label = model.predict(X)
    return model, anomaly_score, label
