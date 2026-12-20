.PHONY: install test lint run docker
install:
	pip install -e ".[dev]"
test:
	pytest -q
lint:
	ruff check src tests
run:
	uvicorn mailtriage.api:app --reload
docker:
	docker build -t 03-email-triage-agent . && docker run -p 8000:8000 --env-file .env 03-email-triage-agent
