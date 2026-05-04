.PHONY: install test lint format typecheck check clean

install:
	pip install -r requirements.txt

test:
	python -m pytest

lint:
	ruff check .

format:
	black .

typecheck:
	mypy src

check:
	ruff check .
	black --check .
	mypy src
	python -m pytest

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	rm -f .coverage
