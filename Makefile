.PHONY: install test demo backend frontend benchmark init
install:
	python -m pip install -r requirements.lock.txt
	python -m pip install --no-deps -e .
init:
	python -m scripts.init_db
backend:
	python -m uvicorn backend.main:app --host 127.0.0.1 --port 8008
frontend:
	python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
test:
	python -m pytest
demo:
	python -m scripts.demo
benchmark:
	python -m benchmarks.experiment_runner --ablations
