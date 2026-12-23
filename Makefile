install:
	pip install -e ".[dev]"
download:
	python -m filings_rag.components.downloader
test:
	pytest -q
lint:
	ruff check src tests
