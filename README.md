# Document Classifier

Train a multinomial Naive Bayes text classifier from labeled documents with Laplace smoothing and log probabilities. Includes a small demonstration dataset.

## Run

```sh
python naive_bayes_model.py training.json 'invoice payment amount'
```

## Test

```sh
python test_naive_bayes_model.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Statistical text classification

Tokenize text, learn class-frequency counts and compute smoothed multinomial Naive Bayes log scores.

## Data contract and behavior

Training JSON is a list of label/text pairs. Predictions include the winning label and log scores for every trained class.

## Repository structure

| File | Responsibility |
|---|---|
| naive_bayes_model.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_naive_bayes_model.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Synthetic finance and technology classification examples.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add held-out datasets, precision/recall metrics, token normalization and model persistence.

## Advanced workflow

Train the document model, evaluate it on labeled holdout examples, calculate a confusion matrix and per-class precision/recall, and report predictions.

The advanced workflow loads a structured scenario, executes the domain-specific pipeline, and returns a reproducible JSON report. It can be run independently of the original demonstration.

```sh
python report_cli.py --input examples/scenario.json --output report.json
python test_classification_evaluation.py
```

### Extended structure

| File | Responsibility |
|---|---|
| `classification_evaluation.py` | Domain-specific workflow and report logic |
| `report_cli.py` | JSON scenario validation, CLI and atomic report writing |
| `examples/scenario.json` | Reproducible input fixture |
| `test_classification_evaluation.py` | Functional behavior, direct execution, CLI integration and malformed input tests |

The scenario data is illustrative and can be changed locally. The original and extended test suites run independently in continuous integration.

## Interactive development workbench

Launch the local HTTP service to edit the scenario and view live execution results in a web interface.

    python server.py --port 8000

Open http://127.0.0.1:8000. The interface loads the sample scenario, validates JSON and invokes the domain-specific workflow through the local API. Results can be exported as JSON. The service binds to loopback and is intended for local development.

### Local API

| Method | Endpoint | Response |
|---|---|---|
| GET | /api/info | Project metadata |
| GET | /api/scenario | Example input |
| POST | /api/run | Workflow execution report |

Integration verification: python test_server.py. The test starts an isolated local HTTP server, loads the frontend and scenario, submits a real workflow request, and checks invalid request handling.

## Modular architecture and engineering analysis

**Leave-one-out classifier validation with accuracy per label.** The domain-specific `cross_validation.py` module operates on the scenario data independently of the original implementation. Its result is included under `engineering_analysis` in every CLI and HTTP report. The analysis is local and uses the synthetic demonstration inputs in `examples/scenario.json`.

| Module | Responsibility |
|---|---|
| `naive_bayes_model.py` | Core domain algorithms and models |
| `classification_evaluation.py` | Scenario orchestration and combined report |
| `cross_validation.py` | Leave-one-out classifier validation with accuracy per label |
| `report_cli.py` | Offline command-line execution |
| `server.py` | Local HTTP API and web workbench |
| `client.py` | HTTP client with structured errors and report output |
| `test_naive_bayes_model.py`, `test_classification_evaluation.py` | Core and scenario checks |
| `test_cross_validation.py` | New analysis, report integration and input immutability |
| `test_server.py`, `test_client.py` | Real local HTTP integration tests |

Run the complete scenario offline:

```sh
python report_cli.py --input examples/scenario.json
```

Alternatively, start `python server.py --port 8000` in one terminal and run the client in another:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

Run all tests with `python -m unittest discover` and the individual scripts listed in CI (the original assertion-based checks also run as standalone scripts).

## Concurrent scenario batches

`batch_runner.py` executes a bounded batch of up to 16 scenarios with up to four workers. Results retain input order, each successful scenario has a canonical SHA-256 input fingerprint, and an invalid entry does not abort unrelated entries. Example:

```sh
python batch_runner.py examples/batch.json --workers 2
```

The local HTTP API also accepts `POST /api/batch` with `{"items": [...], "workers": 2}`. Each item has an `id` and a `scenario` object. The client exposes `ScenarioClient.batch(items, workers)`; `test_batch_runner.py` verifies both local execution and live HTTP transport. Inputs and reports are not persisted unless an output is explicitly requested.
