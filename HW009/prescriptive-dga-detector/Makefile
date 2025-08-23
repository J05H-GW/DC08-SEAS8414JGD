PYTHON ?= python
PIP ?= pip
VENV ?= .venv
CSV ?= data/dga_demo.csv
TARGET ?= label
TIME ?= 60
DOMAIN ?= wikipedia.org
SAVE_JSON ?= --save_json
IMAGE ?= prescriptive-dga:latest
ACTIVATE = . $(VENV)/bin/activate
.PHONY: help setup install train analyze lint clean docker-build docker-train docker-analyze docker-shell synth batch-analyze docker-batch-analyze
help:
	@echo "setup/install, train, analyze, synth, batch-analyze, docker-*, lint, clean"
install: 
	$(PYTHON) -m venv $(VENV)
	$(ACTIVATE); $(PIP) install --upgrade pip
	$(ACTIVATE); $(PIP) install -r requirements.txt
setup: install
train:
	$(ACTIVATE); $(PYTHON) 1_train_and_export.py --csv $(CSV) --target $(TARGET) --time $(TIME)
analyze:
	$(ACTIVATE); $(PYTHON) 2_analyze_domain.py --domain $(DOMAIN) $(SAVE_JSON)
lint:
	$(ACTIVATE); ruff check .
clean:
	rm -rf $(VENV) __pycache__ */__pycache__ results/*.json h2ologs h2o_*.log
docker-build:
	docker build -t $(IMAGE) .
docker-train:
	docker run --rm -it -u $$(id -u):$$(id -g) -v $$(pwd):/app $(IMAGE) \
		python 1_train_and_export.py --csv $(CSV) --target $(TARGET) --time $(TIME)
docker-analyze:
	docker run --rm -it -u $$(id -u):$$(id -g) --env-file .env -v $$(pwd):/app $(IMAGE) \
		python 2_analyze_domain.py --domain $(DOMAIN) $(SAVE_JSON)
docker-shell:
	docker run --rm -it -u $$(id -u):$$(id -g) --env-file .env -v $$(pwd):/app $(IMAGE) bash
# synth dataset
N ?= 1000
OUT ?= data/dga_synth.csv
RATIO_DGA ?= 0.5
synth:
	$(ACTIVATE); $(PYTHON) tools/make_synth_dataset.py --n $(N) --out $(OUT) --ratio_dga $(RATIO_DGA)
# Batch
CSV_IN ?= data/domains_to_check.csv
OUT_CSV ?= results/batch_results.csv
JSONL ?= results/batch_results.jsonl
PLAYBOOKS ?= 0
batch-analyze:
	$(ACTIVATE); $(PYTHON) 3_batch_analyze.py --csv_in $(CSV_IN) --out_csv $(OUT_CSV) $(if $(filter 1,$(PLAYBOOKS)),--gen_playbooks,) $(if $(JSONL),--jsonl $(JSONL),)
docker-batch-analyze:
	docker run --rm -it -u $$(id -u):$$(id -g) --env-file .env -v $$(pwd):/app $(IMAGE) \
		python 3_batch_analyze.py --csv_in $(CSV_IN) --out_csv $(OUT_CSV) $(if $(filter 1,$(PLAYBOOKS)),--gen_playbooks,) $(if $(JSONL),--jsonl $(JSONL),)
