setup:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.lock

lock:
	pip freeze > requirements.lock

lint:
	flake8 src tests

format:
	black src tests

typecheck:
	mypy src

test:
	pytest -q

build:
	docker build -t telemetry-pipeline .

run:
	docker run --rm telemetry-pipeline --help

bench:
	docker run --rm telemetry-pipeline telemetry bench
