# Document Classifier

The example turns labelled short documents into a statistical text classifier. Its focus is understanding how vocabulary, class counts and evaluation produce a prediction, rather than treating classification as an external service.

[![Tests](https://github.com/Ykpern/document-classifier/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/document-classifier/actions/workflows/tests.yml)

## Separate training from evaluation

Four labelled training documents describe technology or finance; three held-out texts are classified correctly in this tiny example. Leave-one-out produces four separate fits, not four predictions from the already-trained model.

| Measurement | Result | Report field |
| --- | --- | --- |
| Held-out accuracy on supplied examples | `1.0` | `accuracy` |
| Held-out confusion matrix | `{"finance": {"finance": 1, "tech": 0}, "tech": {"finance": 0, "tech": 2}}` | `confusion` |
| Number of leave-one-out folds | `4` | `engineering_analysis.folds` |

`training` and `evaluation` are arrays of label/text pairs. Keep the evaluation labels known to the training set for meaningful metrics.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `training`: array (4 items; array); `evaluation`: array (3 items; array).

## Why log probabilities and held-out data matter

The Naive Bayes model learns smoothed term frequencies and compares log scores by class. A held-out evaluation calculates accuracy and a confusion matrix; a second leave-one-out experiment retrains on all but one training row for each fold and checks predictions by label.

Smoothed token likelihoods avoid zero probability for unseen words. A confusion matrix separates class-specific errors, and repeated training folds reveal how sensitive these results are to individual examples.

### Classifier training and leave-one-out evaluation

Held-out evaluation and leave-one-out evaluation use different splits; the diagram distinguishes them rather than implying they are one training run.

```mermaid
flowchart TD
    A["Labelled training corpus"] --> B["Tokenize and count terms per class"]
    B --> C["Fit smoothed Naive Bayes model"]
    C --> D["Predict held-out evaluation documents"]
    D --> E["Accuracy and confusion matrix"]
    A --> F{"Next leave-one-out fold?"}
    F -->|Yes| G["Remove one training row"]
    G --> H["Refit model on remaining rows"]
    H --> I["Predict omitted row"]
    I --> J["Record expected and predicted labels"]
    J --> F
    F -->|No| K["Calculate per-label fold accuracy"]
    E --> L["Classification evaluation report"]
    K --> L
```

## Interpretation limits

The corpus is intentionally tiny; accuracy on these examples is not evidence of generalization or production NLP quality.

Further work: Add held-out datasets, precision/recall metrics, token normalization and model persistence.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/document-classifier.git
cd document-classifier
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`naive_bayes_model.py`](naive_bayes_model.py) | Fit and evaluate Naive Bayes | `tokens`, `NaiveBayes` |
| [`classification_evaluation.py`](classification_evaluation.py) | Classification metrics (scenario orchestration) | `base_run`, `run` |
| [`cross_validation.py`](cross_validation.py) | Run leave-one-out validation | `analyze` |

## Follow-up experiment

Add vocabulary to one class and evaluate a sentence mixing class terms. Compare the held-out result with the leave-one-out result.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_cross_validation.py`](test_cross_validation.py) checks the sample invariants, including:

```python
self.assertEqual(report['folds'], 4)
self.assertEqual(len(report['per_label_accuracy']), 2)
```

Core checks: Synthetic finance and technology classification examples.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_naive_bayes_model.py
python test_classification_evaluation.py
python test_server.py
python test_cross_validation.py
python test_client.py
python test_batch_runner.py
```
