# Document Classifier

[![Tests](https://github.com/Ykpern/document-classifier/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/document-classifier/actions/workflows/tests.yml)

The example turns labelled short documents into a statistical text classifier. Its focus is understanding how vocabulary, class counts and evaluation produce a prediction, rather than treating classification as an external service.

## How it works

The Naive Bayes model learns smoothed term frequencies and compares log scores by class. A held-out evaluation calculates accuracy and a confusion matrix; a second leave-one-out experiment retrains on all but one training row for each fold and checks predictions by label.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/document-classifier.git
cd document-classifier
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`training` and `evaluation` are arrays of label/text pairs. Keep the evaluation labels known to the training set for meaningful metrics.

| Field | Shape in the fixture |
| --- | --- |
| `training` | array (4 items; array) |
| `evaluation` | array (3 items; array) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "training": [
    [
      "tech",
      "python code server"
    ],
    [
      "tech",
      "software api code"
    ],
    [
      "finance",
      "bank money invoice"
    ],
    [
      "finance",
      "payment invoice tax"
    ]
  ],
  "evaluation": [
    [
      "tech",
      "python code"
    ],
    [
      "finance",
      "bank invoice"
    ],
    [
      "tech",
      "server api"
    ]
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `accuracy` | Held-out accuracy on supplied examples | `1.0` |
| `confusion` | Held-out confusion matrix | `{"finance": {"finance": 1, "tech": 0}, "tech": {"finance": 0, "tech": 2}}` |
| `engineering_analysis.folds` | Number of leave-one-out folds | `4` |

The `engineering_analysis` section comes from `cross_validation.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add vocabulary to one class and evaluate a sentence mixing class terms. Compare the held-out result with the leave-one-out result.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`naive_bayes_model.py`](naive_bayes_model.py) | Fit and evaluate Naive Bayes. |
| [`classification_evaluation.py`](classification_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`cross_validation.py`](cross_validation.py) | Run leave-one-out validation. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Synthetic finance and technology classification examples.

The scenario and `cross_validation.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_cross_validation.py`](test_cross_validation.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['folds'], 4)
self.assertEqual(len(report['per_label_accuracy']), 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_naive_bayes_model.py
python test_classification_evaluation.py
python test_server.py
python test_cross_validation.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The corpus is intentionally tiny; accuracy on these examples is not evidence of generalization or production NLP quality.

A natural next step would be to add held-out datasets, precision/recall metrics, token normalization and model persistence.
