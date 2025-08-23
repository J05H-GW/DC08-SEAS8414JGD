# DC08 SEAS 8414 – Assignments Summary
## Analytics Tools for Cyber Analytics


This repository contains the deliverables for three key assignments from the SEAS 8414 course. Each assignment explores a specific security topic and includes both implementation and documentation components.

---

### 🧠 Homework 8 – Cognitive SOAR - From Prediction to Attribution

**Summary**:  
This project focuses on the deployment of a secure Identity and Access Management (IAM) solution using Keycloak, integrated with a protected Flask application. It encompasses the configuration of OpenID Connect (OIDC), the implementation of role-based access control, and the deployment of the environment through Docker to ensure scalability and reproducibility.

**Main Files**:
- [`homework8/docker-compose.yml`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework8/docker-compose.yml) — Docker orchestration for the mini SOAR app.
- [`homework8/README_Asssignment8.md`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework8/README_Asssignment8.md) — Step-by-step guide to the IAM integration with the protected app.

**Blog Link**

- [`A Two-Stage Cognitive SOAR Pipeline for Phishing-URL Defense`] (https://joshsuag-lbmhy.wordpress.com/) - Supervised Prediction, Unsupervised Attribution, and Prescriptive Response
---

### 🛰️ Homework 9 – The Prescriptive DGA Detector

**Summary**:  
This project integrates AutoML, Model Interpretability, and Generative AI into a single, end-to-end Python application. It classifies domains as legitimate or DGA, provides transparent explanations of the decision using SHAP-like contributions, and generates a prescriptive incident response playbook tailored to the result (XAI → GenAI bridge).

**Main Files**:

- **Scripts**
  - [`homework9/1_train_and_export.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/1_train_and_export.py) — Trains **H2O AutoML**, exports **MOJO** (`model/DGA_Leader.zip`), and saves a **binary model** as fallback.
  - [`homework9/2_analyze_domain.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/2_analyze_domain.py) — Analyzes a single domain: feature extraction, prediction, explanations, and **playbook** generation (Gemini or offline template).
  - [`homework9/3_batch_analyze.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/3_batch_analyze.py) — **Batch** inference from CSV (`--csv_in`), writes CSV/JSONL and (optionally) a Markdown playbook per domain.

- **Source**
  - [`homework9/src/features.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/src/features.py) — Lexical features: `length`, Shannon `entropy`, `digit_ratio`, `vowel_ratio`, `has_hyphen`, `unique_chars`, `consonant_run_max`, `char_diversity`.
  - [`homework9/src/explain.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/src/explain.py) — Structured summary of contributions: **risk drivers** and **benign signals**.
  - [`homework9/src/genai_bridge.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/src/genai_bridge.py) — Prompting to Google Generative AI (reads `GOOGLE_API_KEY` from `.env`) with an offline fallback.
  - [`homework9/src/utils.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/src/utils.py) — Utilities (Shannon entropy, lightweight domain validation).

- **Data**
  - [`homework9/data/dga_demo.csv`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/data/dga_demo.csv) — Minimal demo dataset (`domain,label`).
  - [`homework9/data/domains_to_check.csv`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/data/domains_to_check.csv) — Example input for batch analysis (`domain`).

- **Tools**
  - [`homework9/tools/make_synth_dataset.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/tools/make_synth_dataset.py) — Generates a synthetic dataset for training when needed:  
    `make synth N=1000 OUT=data/dga_synth.csv RATIO_DGA=0.5`.

- **Execution / DevOps**
  - [`homework9/Makefile`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/Makefile) — Shortcuts: `setup`, `train`, `analyze`, `batch-analyze`, `synth`, `docker-*`.
  - [`homework9/Dockerfile`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/Dockerfile) and [`homework9/.dockerignore`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/.dockerignore) — Container image with Python 3.11 + OpenJDK 17 (required by H2O).
  - [`homework9/.env.example`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/.env.example) — Template for `GOOGLE_API_KEY` (and optional `GENAI_MODEL`).

- **CI & Testing**
  - [`.github/workflows/lint.yml`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/.github/workflows/lint.yml) — Linting with **Ruff** on each push/PR.
  - [`.github/workflows/tests.yml`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/.github/workflows/tests.yml) — **PyTest** for pure modules (no Java/H2O required).
  - [`homework9/tests/test_features.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/tests/test_features.py), [`homework9/tests/test_explain.py`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/tests/test_explain.py) — Unit tests.

- **Docs**
  - [`homework9/README.md`](https://github.com/J05H-GW/DC08-SEAS8414JGD/blob/main/homework9/README.md) — Goals, architecture, **Quickstart**, **CSV batch** usage, **Docker**, troubleshooting for small datasets, and **testing** guide.


---

#### 🔗 Repository

All materials are available at:  
[https://github.com/J05H-GW/DC08-SEAS8414JGD](https://github.com/J05H-GW/DC08-SEAS8414JGD)


