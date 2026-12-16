run:
	python -m src.main -i $(INPUT)

test:
	python -m pytest tests/ -v
