# COMM034 – Cloud Computing Coursework

## Project Overview

A cloud-based text analysis application developed using Google Cloud Platform (GCP) for the COMM034 Cloud Computing module at the University of Surrey.

## Planned Technologies

- Python
- Flask
- Google Cloud Run functions
- Google Cloud Run
- Google Cloud Storage
- Firestore
- BigQuery
- Cloud Scheduler
- Terraform
- Git and GitHub

## Development Status

The project is currently under development.

## NLTK Tokenizer Data

This project uses the pretrained English Punkt sentence tokenizer provided by NLTK, with additional rule-based dialogue boundary corrections.

To download the required tokenizer data into the project directory, run:

```bash
python -m nltk.downloader -d nltk_data punkt_tab
```

The English Punkt model was contributed by Jan Strunk and Tibor Kiss and trained using approximately 469,000 tokens from the Wall Street Journal section of the Penn Treebank.

Reference: Kiss, T. and Strunk, J. (2006). Unsupervised Multilingual Sentence Boundary Detection. Computational Linguistics, 32(4), pp. 485–525.

Original model attribution is available in `docs/punkt_model_attribution.txt`.


## A2 - HTTP Cloud Function

- Platform: Google Cloud Functions (2nd Gen)
- Runtime: Python 3.13
- Region: europe-west2
- Memory: 512 MiB
- CPU: 1 vCPU
- Scaling: 0-5 instances
- Concurrency: 1 request per instance
- Authentication: IAM-protected HTTP endpoints

### Endpoints

- GET /health
- POST /analyze
- POST /word-frequency
- POST /sentence-start
- POST /sentence-statistics

### Validation

- All seven analysis combinations supported.
- All 14 sample novels successfully processed.
- Cloud analytical results matched local A1 results.
- All ten invalid request tests passed.
- Local automated validation: 59/59 passed.
- Cloud automated validation: 59/59 passed.