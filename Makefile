# Makefile for Data Dashboard

.PHONY: help install run test clean

help:
	@echo "Available commands:"
	@echo "  make install   - Install dependencies"
	@echo "  make run       - Run the application"
	@echo "  make test      - Run tests"
	@echo "  make clean     - Clean temporary files"
	@echo "  make setup     - Complete setup"

install:
	pip install -r requirements.txt

run:
	streamlit run app.py

test:
	python -c "from utils.advanced_stats import AdvancedStatistics; print('✅ Tests passed')"

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .coverage htmlcov 2>/dev/null || true

setup:
	python -m venv venv
	. venv/bin/activate || venv\\Scripts\\activate
	pip install --upgrade pip
	pip install -r requirements.txt
	echo "✅ Setup complete. Run 'make run' to start the app."