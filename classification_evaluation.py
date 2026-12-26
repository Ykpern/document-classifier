"""Train the document model, evaluate it on labeled holdout examples, calculate a confusion matrix and per-class precision/recall, and report predictions."""
from collections import Counter
from naive_bayes_model import NaiveBayes

def base_run(data):
    model = NaiveBayes().fit(data['training'])
    matrix = Counter()
    rows = []
    for actual, text in data['evaluation']:
        predicted, scores = model.predict(text)
        matrix[actual, predicted] += 1
        rows.append({'actual': actual, 'prediction': predicted, 'scores': scores})
    labels = sorted({x for pair in matrix for x in pair})
    metrics = {}
    for label in labels:
        tp = matrix[label, label]
        fp = sum((n for (a, p), n in matrix.items() if p == label and a != label))
        fn = sum((n for (a, p), n in matrix.items() if a == label and p != label))
        metrics[label] = {'precision': tp / (tp + fp) if tp + fp else 0, 'recall': tp / (tp + fn) if tp + fn else 0}
    return {'predictions': rows, 'accuracy': sum((r['actual'] == r['prediction'] for r in rows)) / max(1, len(rows)), 'confusion': {a: {b: matrix[a, b] for b in labels} for a in labels}, 'metrics': metrics}


from cross_validation import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
