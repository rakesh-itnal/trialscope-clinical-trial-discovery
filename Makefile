.PHONY: install test lint evaluate api web docker

install:
	python -m pip install -e 'backend[dev]'

test:
	cd backend && pytest

lint:
	cd backend && ruff check .
	cd frontend && npm run lint

evaluate:
	cd backend && python ../scripts/evaluate_retrieval.py

api:
	cd backend && uvicorn trialscope.main:app --reload --app-dir src

web:
	cd frontend && npm run dev

docker:
	docker compose -f infra/docker-compose.yml up --build
