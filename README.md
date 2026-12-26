# Document Classifier

Train a multinomial Naive Bayes text classifier from labeled documents with Laplace smoothing and log probabilities. Includes a small demonstration dataset.

## Run

```sh
python app.py training.json 'invoice payment amount'
```

## Test

```sh
python test_app.py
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
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Synthetic finance and technology classification examples.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add held-out datasets, precision/recall metrics, token normalization and model persistence.
