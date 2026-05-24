#################################################################################
# GLOBALS                                                                       #
#################################################################################

PROJECT_NAME = evc1
PYTHON_VERSION = 3.11
PYTHON_INTERPRETER = python

RAW = data/raw/estudiantes.csv
VALIDATED = data/interim/validado.csv
REPORT_VAL	= data/interim/reporte_validacion.txt
IMPUTATED = data/interim/imputado.csv
TRANSFORMED = data/processed/transformado.csv
SUMMARY = data/processed/resumen.txt
FINAL_REPORT = reports/reporte_final.md

VAL_SCRIPT = src/validar.py
IMP_SCRIPT = src/imputar.py
TRANS_SCRIPT = src/transformar.py
SUMMARY_SCRIPT = src/resumir.py
REPORT_SCRIPT = src/reporte.py

#################################################################################
# COMMANDS                                                                      #
#################################################################################

## Install Python dependencies
.PHONY: requirements
requirements:
	conda env update --name $(PROJECT_NAME) --file environment.yml --prune
	
## Delete all compiled Python files
.PHONY: limpiar
limpiar:
	-del /Q /F data\interim\*.csv data\interim\*.txt
	-del /Q /F data\processed\*.csv data\processed\*.txt
	-del /Q /F reports\*.md

.PHONY: estado
estado:
	@$(PYTHON_INTERPRETER) -c "import os; archivos=['$(RAW)', '$(VALIDATED)', '$(REPORT_VAL)', '$(IMPUTATED)', '$(TRANSFORMED)', '$(SUMMARY)', '$(FINAL_REPORT)'];\
	print('\n--- ESTADO DEL PIPELINE ---');\
	print('\n'.join([f'[ {\"OK\" if os.path.exists(f) else \"FALTA\"} ] {f}' for f in archivos]));\
	print('---------------------------\n')"

## Lint using ruff
.PHONY: lint
lint:
	ruff format --check src/*.py
	ruff check src/*.py

## Format source code with ruff
.PHONY: format
format:
	ruff check --fix src/*.py
	ruff format src/*.py

## Set up Python interpreter environment
.PHONY: create_environment
create_environment:
	conda env create --name $(PROJECT_NAME) -f environment.yml
	
	@echo ">>> conda env created. Activate with:\nconda activate $(PROJECT_NAME)"
	
#################################################################################
# PROJECT RULES                                                                 #
#################################################################################

.PHONY: all
all: lint $(FINAL_REPORT)

$(VALIDATED) $(REPORT_VAL): $(RAW) $(VAL_SCRIPT)
	$(PYTHON_INTERPRETER) $(VAL_SCRIPT)

$(IMPUTATED): $(VALIDATED) $(IMP_SCRIPT)
	$(PYTHON_INTERPRETER) $(IMP_SCRIPT)

$(TRANSFORMED): $(IMPUTATED) $(TRANS_SCRIPT)
	$(PYTHON_INTERPRETER) $(TRANS_SCRIPT)

$(SUMMARY): $(TRANSFORMED) $(SUMMARY_SCRIPT)
	$(PYTHON_INTERPRETER) $(SUMMARY_SCRIPT)

$(FINAL_REPORT): $(TRANSFORMED) $(SUMMARY) $(REPORT_SCRIPT)
	$(PYTHON_INTERPRETER) $(REPORT_SCRIPT)

#################################################################################
# Self Documenting Commands                                                     #
#################################################################################

.DEFAULT_GOAL := all

define PRINT_HELP_PYSCRIPT
import re, sys; \
lines = '\n'.join([line for line in sys.stdin]); \
matches = re.findall(r'\n## (.*)\n[\s\S]+?\n([a-zA-Z_-]+):', lines); \
print('Available rules:\n'); \
print('\n'.join(['{:25}{}'.format(*reversed(match)) for match in matches]))
endef
export PRINT_HELP_PYSCRIPT

.PHONY: help
help:
	@$(PYTHON_INTERPRETER) -c "${PRINT_HELP_PYSCRIPT}" < $(MAKEFILE_LIST)
