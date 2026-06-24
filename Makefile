PYTHON ?= python3
EPISODE ?= videos/001_quantum_linear_algebra/scene.py
SCENE ?= QuantumLinearAlgebraIntro

.PHONY: setup test lint render-low render-high clean

setup:
	$(PYTHON) -m venv .venv
	. .venv/bin/activate && python -m pip install --upgrade pip
	. .venv/bin/activate && python -m pip install -e ".[render,dev]"

test:
	$(PYTHON) -m unittest discover -s tests

lint:
	ruff check src tests scripts videos

render-low:
	manim -pql $(EPISODE) $(SCENE)

render-high:
	manim -pqh $(EPISODE) $(SCENE)

clean:
	rm -rf media .ruff_cache .pytest_cache
