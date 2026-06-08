PYTHON = python3
PIP = pip3
MAIN = flyin.py

.PHONY: install run debug clean lint

install:
	$(PIP) install -r requirements.txt

run:
	$(PYTHON) $(MAIN) $(ARGS)

log:
	$(PYTHON) $(MAIN) $(ARGS) > log_output.txt
	@echo "Simulation output saved to log_output.txt"

debug:
	$(PYTHON) -m pdb $(MAIN) $(ARGS)

clean:
	rm -rf __pycache__
	rm -rf */__pycache__
	rm -rf .mypy_cache
	rm -rf */.mypy_cache
	rm -f log_output.txt

lint:
	flake8 .
	mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs .
