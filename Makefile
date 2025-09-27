# Makefile for Social Media Backend

.PHONY: help build up down restart logs shell test lint migrate superuser collectstatic

# Default target
help:
	@echo "Available commands:"
	@echo "  build        - Build Docker images"
	@echo "  up           - Start all services"
	@echo "  down         - Stop all services"
	@echo "  restart      - Restart all services"
	@echo "  logs         - Show logs from all services"
	@echo "  shell        - Open Django shell"
	@echo "  test         - Run tests"
	@echo "  lint         - Run linting"
	@echo "  migrate      - Run database migrations"
	@echo "  superuser    - Create Django superuser"
	@echo "  collectstatic - Collect static files"
	@echo "  clean        - Clean up Docker resources"

# Docker commands
build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

# Development commands
shell:
	docker-compose exec web python manage.py shell

migrate:
	docker-compose exec web python manage.py migrate

makemigrations:
	docker-compose exec web python manage.py makemigrations

superuser:
	docker-compose exec web python manage.py createsuperuser

collectstatic:
	docker-compose exec web python manage.py collectstatic --noinput

# Testing and linting
test:
	docker-compose exec web pytest

test-coverage:
	docker-compose exec web pytest --cov=apps --cov-report=html

lint:
	docker-compose exec web flake8 .
	docker-compose exec web black --check .
	docker-compose exec web isort --check-only .

format:
	docker-compose exec web black .
	docker-compose exec web isort .

# Database commands
db-shell:
	docker-compose exec db psql -U postgres -d social_db

db-reset:
	docker-compose down -v
	docker-compose up -d db
	sleep 5
	docker-compose exec web python manage.py migrate
	docker-compose exec web python manage.py createsuperuser

# Cleanup
clean:
	docker-compose down -v
	docker system prune -f

# Production commands
deploy:
	docker-compose -f docker-compose.prod.yml up -d

# Development setup
setup:
	cp env.example .env
	docker-compose up -d
	sleep 10
	docker-compose exec web python manage.py migrate
	docker-compose exec web python manage.py createsuperuser
	@echo "Setup complete! Visit http://localhost:8000"
