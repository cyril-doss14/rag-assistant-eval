.PHONY: setup data eval serve test
setup:
	python -m pip install -r requirements.txt
data:
	python scripts/fetch_corpus.py
eval:
	python -m src.evaluate
serve:
	uvicorn app:app --reload
test:
	python -m pytest -q
