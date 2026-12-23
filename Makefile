.PHONY: install install-ibm test lint demo

install:
	python -m pip install -e '.[dev]'

install-ibm:
	python -m pip install -e '.[dev,ibm]'

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

lint:
	ruff check src tests
	mypy src

demo:
	ohio-quantum-health demo

