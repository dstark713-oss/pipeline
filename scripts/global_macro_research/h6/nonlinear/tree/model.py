from __future__ import annotations

import numpy as np
from sklearn.tree import DecisionTreeClassifier

SEED = 29


def fit_predict(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray, n_classes: int):
    model = DecisionTreeClassifier(
        criterion="log_loss",
        max_depth=3,
        min_samples_leaf=50,
        class_weight=None,
        random_state=SEED,
    )
    model.fit(x_train, y_train)
    raw = model.predict_proba(x_test)
    aligned = np.zeros((len(x_test), n_classes), dtype=float)
    for j, cls in enumerate(model.classes_):
        aligned[:, int(cls)] = raw[:, j]
    return aligned, model
