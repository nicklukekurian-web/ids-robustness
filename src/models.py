"""Model training and evaluation. Run this file for a self-check."""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_fscore_support
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

MAX_FPR = 0.01      # operating point, set on validation
DETECTION = 0.95    # FPR is also reported at this detection rate, read off the scored set's own curve

# name -> the configs tried; the one with the best validation PR-AUC is kept
MODELS = {
    "logreg": lambda seed: [make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=1000)) for c in (0.1, 1, 10)],
    "random_forest": lambda seed: [RandomForestClassifier(100, max_depth=d, n_jobs=-1, random_state=seed) for d in (20, None)],
    "xgboost": lambda seed: [XGBClassifier(n_estimators=300, max_depth=d, n_jobs=-1, random_state=seed) for d in (4, 8)],
}


def score(model, X):
    return model.predict_proba(X)[:, 1]


def fit(name, X_train, y_train, X_val, y_val, seed=0):
    fitted = [m.fit(X_train, y_train) for m in MODELS[name](seed)]
    return max(fitted, key=lambda m: average_precision_score(y_val, score(m, X_val)))


def threshold(y_val, s_val):
    """Alert if score > this. Set on validation only."""
    return np.quantile(s_val[y_val == 0], 1 - MAX_FPR, method="higher")


def metrics(y, s, t):
    pred = s > t
    t_det = np.quantile(s[y == 1], 1 - DETECTION, method="lower")
    p, r, f1, _ = precision_recall_fscore_support(y, pred, average="binary", zero_division=0)
    return {
        "precision": p,
        "recall": r,
        "f1": f1,
        "pr_auc": average_precision_score(y, s),
        "fpr": pred[y == 0].mean(),
        f"fpr_at_{DETECTION:.0%}_detection": (s[y == 0] >= t_det).mean(),
        "attack_share": y.mean(),
    }


if __name__ == "__main__":
    y = np.array([0] * 100 + [1] * 20)
    s = np.r_[np.linspace(0, 0.5, 100), np.linspace(0.6, 1, 20)]
    m = metrics(y, s, threshold(y, s))
    assert m["recall"] == 1 and m["pr_auc"] == 1 and m["fpr"] <= MAX_FPR, m
    assert m["fpr_at_95%_detection"] == 0, m
    print("models.py self-check passed")
