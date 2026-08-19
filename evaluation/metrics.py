"""
Comprehensive Evaluation Metrics for IDS Models
Calculates Accuracy, Precision, Recall, F1-score, False Positive Rate (FPR),
and multi-class Confusion Matrix for network intrusion detection analysis.
"""

from preprocessing.preprocessor import ID_TO_LABEL, LABEL_TO_ID

def calculate_comprehensive_metrics(y_true, y_pred, num_classes=6):
    """
    Computes standard academic intrusion detection metrics across all attack classes.
    """
    n = len(y_true)
    if n == 0:
        return {
            "accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1_score": 0.0,
            "fpr": 0.0, "confusion_matrix": [], "per_class": {}
        }

    # Initialize Confusion Matrix: shape [num_classes][num_classes]
    # Rows: True Label, Cols: Predicted Label
    matrix = [[0 for _ in range(num_classes)] for _ in range(num_classes)]
    correct = 0

    for yt, yp in zip(y_true, y_pred):
        matrix[yt][yp] += 1
        if yt == yp:
            correct += 1

    accuracy = correct / n

    per_class = {}
    precisions = []
    recalls = []
    f1s = []
    fprs = []

    for c in range(num_classes):
        tp = matrix[c][c]
        fp = sum(matrix[r][c] for r in range(num_classes) if r != c)
        fn = sum(matrix[c][col] for col in range(num_classes) if col != c)
        tn = n - (tp + fp + fn)

        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * p * r) / (p + r) if (p + r) > 0 else 0.0
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0

        label_name = ID_TO_LABEL.get(c, f"Class_{c}")
        per_class[label_name] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "support": sum(matrix[c]),
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1_score": round(f1, 4),
            "fpr": round(fpr, 4)
        }

        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)
        fprs.append(fpr)

    # Macro-averaged summary metrics
    macro_precision = sum(precisions) / num_classes
    macro_recall = sum(recalls) / num_classes
    macro_f1 = sum(f1s) / num_classes

    # Benign False Positive Rate (FPR on Class 0: BENIGN traffic falsely flagged as attack)
    benign_fpr = per_class.get("BENIGN", {}).get("fpr", sum(fprs) / num_classes)

    return {
        "accuracy": round(accuracy, 4),
        "precision": round(macro_precision, 4),
        "recall": round(macro_recall, 4),
        "f1_score": round(macro_f1, 4),
        "fpr": round(benign_fpr, 4),
        "macro_fpr": round(sum(fprs) / num_classes, 4),
        "confusion_matrix": matrix,
        "per_class": per_class,
        "class_labels": [ID_TO_LABEL[c] for c in range(num_classes)]
    }
