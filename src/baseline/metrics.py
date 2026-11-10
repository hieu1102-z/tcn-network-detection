"""One metric definition and class order shared by all baseline models."""

from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support


def evaluate_predictions(y_true, y_pred, label_mapping):
    """Evaluate encoded IDs over every mapped class, including absent classes."""
    if sorted(label_mapping.values()) != list(range(len(label_mapping))) or "BENIGN" not in label_mapping:
        raise ValueError("Mapping must contain contiguous IDs from zero and BENIGN.")
    names = sorted(label_mapping, key=label_mapping.get)
    ids = np.arange(len(names))
    actual, predicted = np.asarray(y_true), np.asarray(y_pred)
    if (actual.ndim != 1 or predicted.shape != actual.shape or actual.size == 0
            or not np.isin(actual, ids).all() or not np.isin(predicted, ids).all()):
        raise ValueError("Expected nonempty matching 1D arrays of known label IDs.")
    precision, recall, f1, support = precision_recall_fscore_support(
        actual, predicted, labels=ids, zero_division=0)
    counts = confusion_matrix(actual, predicted, labels=ids)
    normalized = np.divide(counts, support[:, None], out=np.zeros_like(counts, dtype=float),
                           where=support[:, None] != 0)
    benign = label_mapping["BENIGN"]
    summary = {
        "accuracy": float(accuracy_score(actual, predicted)),
        "macro_precision": float(precision.mean()), "macro_recall": float(recall.mean()),
        "macro_f1": float(f1.mean()), "weighted_f1": float(np.average(f1, weights=support)),
        # sklearn's balanced accuracy averages recalls only over supported classes.
        "balanced_accuracy": float(recall[support > 0].mean()),
        "fpr_benign": float((support[benign] - counts[benign, benign]) / support[benign])
        if support[benign] else None,
        "missing_support_labels": [name for name, size in zip(names, support) if size == 0],
        "n_rows": int(actual.size), "n_classes": len(names), "zero_division": 0,
    }
    per_class = pd.DataFrame({"label_id": ids, "label": names, "precision": precision,
                              "recall": recall, "f1": f1, "support": support})
    return {"summary": summary, "per_class": per_class,
            "confusion_counts": pd.DataFrame(counts, index=names, columns=names),
            "confusion_normalized": pd.DataFrame(normalized, index=names, columns=names)}


def predict_batches(estimator, X, batch_size=4096, *, show_progress=False, y_true=None):
    """Show processed samples and, with true labels, cumulative correct/accuracy.

    Labels are used only for the display, never passed to the estimator.
    Timing includes prediction, concatenation and any progress-display overhead.
    """
    if batch_size <= 0 or len(X) == 0:
        raise ValueError("batch_size and row count must be positive.")
    actual = None if y_true is None else np.asarray(y_true)
    if actual is not None and (actual.ndim != 1 or len(actual) != len(X)):
        raise ValueError("y_true must be a 1D array with one label per input row.")
    progress = None
    if show_progress:
        # Text progress avoids notebook widget/CDN dependencies in VS Code.
        from tqdm import tqdm
        progress = tqdm(total=len(X), desc="Predict", unit="sample")
    start = perf_counter()
    outputs = []
    correct = 0
    processed = 0
    try:
        for i in range(0, len(X), batch_size):
            batch = X.iloc[i:i + batch_size] if hasattr(X, "iloc") else X[i:i + batch_size]
            predicted = np.asarray(estimator.predict(batch))
            if predicted.ndim != 1 or len(predicted) != len(batch):
                raise ValueError("Expected one predicted label per input row.")
            outputs.append(predicted)
            processed += len(predicted)
            if progress is not None:
                if actual is not None:
                    correct += int(np.count_nonzero(predicted == actual[i:i + len(predicted)]))
                    progress.set_postfix(correct=f"{correct}/{processed}",
                                         accuracy=f"{correct / processed:.2%}", refresh=False)
                progress.update(len(predicted))
    finally:
        if progress is not None:
            progress.close()
    predictions = np.concatenate(outputs)
    elapsed = perf_counter() - start
    return predictions, {"predict_seconds": elapsed, "rows_per_second": len(X) / elapsed
                         if elapsed else None, "batch_size": batch_size}


def plot_confusion_matrix(matrix, *, normalized=False, ax=None):
    import matplotlib.pyplot as plt
    import seaborn as sns
    if ax is None:
        _, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(matrix, ax=ax, cmap="Blues", annot=True,
                fmt=".2f" if normalized else "d", vmin=0, vmax=1 if normalized else None)
    ax.set(xlabel="Predicted label", ylabel="True label",
           title="Confusion matrix (row normalized)" if normalized else "Confusion matrix (counts)")
    ax.figure.tight_layout()
    return ax
