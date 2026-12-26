"""Binary classification metrics without hiding denominator behavior."""

from __future__ import annotations


def confusion_counts(y_true: list[int], y_probability: list[float], threshold: float = 0.5) -> dict:
    """Calculate confusion counts and bounded threshold metrics."""
    if not 0.0 < threshold < 1.0:
        raise ValueError("threshold must be between zero and one")
    if len(y_true) != len(y_probability):
        raise ValueError("target and probability lengths must match")

    true_positive = false_positive = true_negative = false_negative = 0
    for actual, probability in zip(y_true, y_probability, strict=True):
        predicted = int(probability >= threshold)
        if actual == 1 and predicted == 1:
            true_positive += 1
        elif actual == 0 and predicted == 1:
            false_positive += 1
        elif actual == 0 and predicted == 0:
            true_negative += 1
        else:
            false_negative += 1

    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "true_negative": true_negative,
        "false_negative": false_negative,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }
