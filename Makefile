"""Makefile for development tasks."""

.PHONY: help install dev up down logs lint test migrate clean

help:
	@echo "Available commands:"
	@echo "  make install      - Install Python dependencies"
	@echo "  make dev          - Start development environment"
	@echo "  make up           - Start docker-compose services"
	@echo "  make down         - Stop docker-compose services"
	@echo "  make logs         - View logs from all services"
	@echo "  make logs-api     - View API logs"
	@echo "  make logs-worker  - View worker logs"
	@echo "  make lint         - Run code quality checks"
	@echo "  make test         - Run tests"
	@echo "  make migrate      - Run database migrations"
	@echo "  make clean        - Clean up containers and volumes"

install:
	pip install -r requirements.txt

dev: up
	@echo "Starting development environment..."
	docker-compose logs -f api

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

logs-api:
	docker-compose logs -f api

logs-worker:
	docker-compose logs -f worker

lint:
	@echo "Running Black..."
	black . --check
	@echo "Running isort..."
	isort . --check
	@echo "Running flake8..."
	flake8 .
	@echo "Running mypy..."
	mypy . || true

test:
	pytest tests/ -v --cov=. --cov-report=html

migrate:
	docker-compose exec api alembic upgrade head

clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .coverage htmlcov .mypy_cache .pytest_cache

.DEFAULT_GOAL := help
