"""Smoke-test the five estimator APIs on synthetic data, never real CSVs."""

import inspect
import json
from pathlib import Path
import sys
import tempfile

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from xgboost.callback import EarlyStopping

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.baseline.artifacts import environment_info, save_bundle, verify_reload
from src.baseline.metrics import evaluate_predictions


def main():
    print(json.dumps(environment_info(n_jobs=1), indent=2))
    print("XGBClassifier.fit:", inspect.signature(XGBClassifier.fit))
    print("EarlyStopping:", inspect.signature(EarlyStopping))
    X, y = make_classification(n_samples=150, n_features=6, n_informative=4,
                               n_redundant=0, n_classes=3, random_state=42)
    X = pd.DataFrame(X, columns=[f"f{i}" for i in range(6)])
    train_X, val_X, train_y, val_y = train_test_split(X, y, stratify=y, random_state=42)
    mapping = {"BENIGN": 0, "attack": 1, "rare": 2}
    models = {
        "dt": DecisionTreeClassifier(max_depth=3, random_state=42),
        "rf": RandomForestClassifier(n_estimators=5, n_jobs=1, random_state=42),
        "svm": make_pipeline(StandardScaler(), LinearSVC(dual="auto", max_iter=10000, random_state=42)),
        "knn": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5, n_jobs=1)),
    }
    # Fresh callback per fit. Save the actual best logloss booster, not patience rounds.
    xgb = XGBClassifier(n_estimators=20, max_depth=2, objective="multi:softprob", num_class=3,
                        tree_method="hist", n_jobs=1, random_state=42, eval_metric="mlogloss",
                        callbacks=[EarlyStopping(rounds=3, metric_name="mlogloss",
                                                 data_name="validation_0", maximize=False, save_best=True)])
    with tempfile.TemporaryDirectory() as temporary:
        for name, model in models.items():
            model.fit(train_X, train_y)
            predicted = model.predict(val_X)
            path = Path(temporary) / f"{name}.joblib"
            save_bundle(path, model, X.columns, mapping)
            verify_reload(path, val_X, predicted)
            result = evaluate_predictions(val_y, predicted, mapping)
            print(f"{name}: fit/predict/save/load OK; synthetic Macro-F1={result['summary']['macro_f1']:.4f}")
        xgb.fit(train_X, train_y, eval_set=[(val_X, val_y)], verbose=False)
        assert xgb.get_booster().num_boosted_rounds() == xgb.best_iteration + 1
        predicted = xgb.predict(val_X)
        probabilities = xgb.predict_proba(val_X, iteration_range=(0, xgb.best_iteration + 1))
        np.testing.assert_array_equal(predicted, probabilities.argmax(axis=1))
        path = Path(temporary) / "xgboost.joblib"
        save_bundle(path, xgb, X.columns, mapping, metadata_extra={"best_iteration": xgb.best_iteration})
        verify_reload(path, val_X, predicted)
        print(f"xgboost: early stopping/save_best/save/load OK; best_iteration={xgb.best_iteration}")
    print("PASS: synthetic API smoke only; no final benchmark scores and no dataset CSV access.")


if __name__ == "__main__":
    main()
