# Prescriptive DGA Detector
AutoML (H2O) + XAI (contribuciones tipo SHAP) + GenAI (playbook).
## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # opcional para GOOGLE_API_KEY
python 1_train_and_export.py --csv data/dga_demo.csv --target label --time 60
python 2_analyze_domain.py --domain wikipedia.org --save_json
```
## Batch CSV
```
make batch-analyze CSV_IN=data/domains_to_check.csv OUT_CSV=results/batch_results.csv JSONL=results/batch_results.jsonl PLAYBOOKS=1
```
## Docker
```
make docker-build IMAGE=prescriptive-dga:latest
make docker-train IMAGE=prescriptive-dga:latest CSV=data/dga_demo.csv TARGET=label TIME=60
make docker-analyze IMAGE=prescriptive-dga:latest DOMAIN=wikipedia.org SAVE_JSON=--save_json
```
### Dataset pequeño (errores de AutoML)
```
make synth N=1000 OUT=data/dga_synth.csv RATIO_DGA=0.5
make train CSV=data/dga_synth.csv TARGET=label TIME=120
```
## Tests
```
pytest -q
```
