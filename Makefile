PYTHON ?= python3
CONFIG ?= config.txt
BIN := $(if $(wildcard .venv/bin/python),.venv/bin/)

.PHONY: install run debug clean lint lint-strict test package

install:
	$(PYTHON) -m venv .venv
	.venv/bin/python -m pip install flake8 mypy build "setuptools>=77.0.3" wheel

run:
	$(PYTHON) a_maze_ing.py "$(CONFIG)"

debug:
	$(PYTHON) -m pdb a_maze_ing.py "$(CONFIG)"

clean:
	rm -rf __pycache__ mazegen/__pycache__ tests/__pycache__ .mypy_cache .pytest_cache build mazegen.egg-info

lint:
	$(BIN)flake8 .
	$(BIN)mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(BIN)flake8 .
	$(BIN)mypy . --strict

test:
	$(PYTHON) -m unittest discover -s tests -v

package:
	SOURCE_DATE_EPOCH=1704067200 $(BIN)python3 -m build --wheel --no-isolation --outdir .
