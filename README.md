# DC08 SEAS 8414 – Assignments Summary
## Analytics Tools for Cyber Analytics


This repository contains the deliverables for three key assignments from the SEAS 8414 course. Each assignment explores a specific security topic and includes both implementation and documentation components.

---

### 🧠 Homework 8 – Cognitive SOAR - From Prediction to Attribution

**Summary**:  
This project focuses on the deployment of a secure Identity and Access Management (IAM) solution using Keycloak, integrated with a protected Flask application. It encompasses the configuration of OpenID Connect (OIDC), the implementation of role-based access control, and the deployment of the environment through Docker to ensure scalability and reproducibility.

**Main Files**:
- [`homework8/docker-compose.yml`](./HW008/docker-compose.yml) — Docker orchestration for the mini SOAR app.
- [`homework8/README_Asssignment8.md`](./HW008/README_Asssignment8.md) — Step-by-step guide to the IAM integration with the protected app.

**Blog Link**

- [`A Two-Stage Cognitive SOAR Pipeline for Phishing-URL Defense`] (https://joshsuag-lbmhy.wordpress.com/) - Supervised Prediction, Unsupervised Attribution, and Prescriptive Response
---

### 🛰️ Homework 9 – The Prescriptive DGA Detector

**Summary**:  
This project integrates AutoML, Model Interpretability, and Generative AI into a single, end-to-end Python application. It classifies domains as legitimate or DGA, provides transparent explanations of the decision using SHAP-like contributions, and generates a prescriptive incident response playbook tailored to the result (XAI → GenAI bridge).

**Main Files**:

- **Scripts**
  - [`HW009/prescriptive-dga-detector1_train_and_export.py`](./HW009/prescriptive-dga-detector/1_train_and_export.py) — Trains **H2O AutoML**, exports **MOJO** (`model/DGA_Leader.zip`), and saves a **binary model** as fallback.
  - [`HW009/prescriptive-dga-detector2_analyze_domain.py`](./HW009/prescriptive-dga-detector/2_analyze_domain.py) — Analyzes a single domain: feature extraction, prediction, explanations, and **playbook** generation (Gemini or offline template).
  - [`HW009/prescriptive-dga-detector3_batch_analyze.py`](./HW009/prescriptive-dga-detector/3_batch_analyze.py) — **Batch** inference from CSV (`--csv_in`), writes CSV/JSONL and (optionally) a Markdown playbook per domain.

- **Source**
  - [`HW009/prescriptive-dga-detectorsrc/features.py`](./HW009/prescriptive-dga-detector/src/features.py) — Lexical features: `length`, Shannon `entropy`, `digit_ratio`, `vowel_ratio`, `has_hyphen`, `unique_chars`, `consonant_run_max`, `char_diversity`.
  - [`HW009/prescriptive-dga-detectorsrc/explain.py`](./HW009/prescriptive-dga-detector/src/explain.py) — Structured summary of contributions: **risk drivers** and **benign signals**.
  - [`HW009/prescriptive-dga-detectorsrc/genai_bridge.py`](./HW009/prescriptive-dga-detector/src/genai_bridge.py) — Prompting to Google Generative AI (reads `GOOGLE_API_KEY` from `.env`) with an offline fallback.
  - [`HW009/prescriptive-dga-detectorsrc/utils.py`](./HW009/prescriptive-dga-detector/src/utils.py) — Utilities (Shannon entropy, lightweight domain validation).

- **Data**
  - [`HW009/prescriptive-dga-detectordata/dga_demo.csv`](./HW009/prescriptive-dga-detector/data/dga_demo.csv) — Minimal demo dataset (`domain,label`).
  - [`HW009/prescriptive-dga-detectordata/domains_to_check.csv`](./HW009/prescriptive-dga-detector/data/domains_to_check.csv) — Example input for batch analysis (`domain`).

- **Tools**
  - [`HW009/prescriptive-dga-detectortools/make_synth_dataset.py`](./HW009/prescriptive-dga-detector/tools/make_synth_dataset.py) — Generates a synthetic dataset for training when needed:  
    `make synth N=1000 OUT=data/dga_synth.csv RATIO_DGA=0.5`.

- **Execution / DevOps**
  - [`HW009/prescriptive-dga-detectorMakefile`](./HW009/prescriptive-dga-detector/Makefile) — Shortcuts: `setup`, `train`, `analyze`, `batch-analyze`, `synth`, `docker-*`.
  - [`HW009/prescriptive-dga-detectorDockerfile`](./HW009/prescriptive-dga-detector/Dockerfile) and [`HW009/prescriptive-dga-detector.dockerignore`](./HW009/prescriptive-dga-detector/.dockerignore) — Container image with Python 3.11 + OpenJDK 17 (required by H2O).
  - [`HW009/prescriptive-dga-detector.env.example`](./HW009/prescriptive-dga-detector/.env.example) — Template for `GOOGLE_API_KEY` (and optional `GENAI_MODEL`).

- **CI & Testing**
  - [`.github/workflows/lint.yml`](./.github/workflows/lint.yml) — Linting with **Ruff** on each push/PR.
  - [`.github/workflows/tests.yml`](./.github/workflows/tests.yml) — **PyTest** for pure modules (no Java/H2O required).
  - [`HW009/prescriptive-dga-detectortests/test_features.py`](./HW009/prescriptive-dga-detector/tests/test_features.py), [`HW009/prescriptive-dga-detectortests/test_explain.py`](./HW009/prescriptive-dga-detector/tests/test_explain.py) — Unit tests.

- **Docs**
  - [`HW009/prescriptive-dga-detectorREADME.md`](./HW009/prescriptive-dga-detector/README.md) — Goals, architecture, **Quickstart**, **CSV batch** usage, **Docker**, troubleshooting for small datasets, and **testing** guide.

---

#### 🔗 Repository

All materials are available at:  
[https://github.com/J05H-GW/DC08-SEAS8414JGD](https://github.com/J05H-GW/DC08-SEAS8414JGD)


