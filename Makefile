# Demetra AI Chat Bot Makefile

.PHONY: help setup start stop clean build run logs status test

# Default target
help:
	@echo "Demetra AI Chat Bot - Available Commands:"
	@echo ""
	@echo "Setup & Development:"
	@echo "  setup     - Run initial setup (install deps, create venv)"
	@echo "  start     - Start the bot locally"
	@echo "  stop      - Stop the bot"
	@echo "  clean     - Clean up temporary files"
	@echo ""
	@echo "Docker:"
	@echo "  build     - Build Docker image"
	@echo "  run       - Run with Docker Compose"
	@echo "  logs      - Show Docker logs"
	@echo "  status    - Show Docker status"
	@echo ""
	@echo "Utilities:"
	@echo "  test      - Run tests (if any)"
	@echo "  help      - Show this help message"

# Setup
setup:
	@echo "Setting up Demetra AI Chat Bot..."
	@./scripts/setup.sh

# Start locally
start:
	@echo "Starting Demetra AI Chat Bot..."
	@./scripts/start.sh

# Stop (for local development)
stop:
	@echo "Stopping bot..."
	@pkill -f "python main.py" || true

# Clean up
clean:
	@echo "Cleaning up..."
	@rm -rf __pycache__/
	@rm -rf src/__pycache__/
	@rm -rf *.pyc
	@rm -rf .pytest_cache/
	@rm -rf logs/*.log
	@rm -rf venv/
	@echo "Cleanup complete"

# Docker commands
build:
	@echo "Building Docker image..."
	@docker build -t demetra-bot .

run:
	@echo "Starting with Docker Compose..."
	@docker-compose up -d

logs:
	@echo "Showing Docker logs..."
	@docker-compose logs -f

status:
	@echo "Docker Compose status:"
	@docker-compose ps

# Stop Docker services
docker-stop:
	@echo "Stopping Docker services..."
	@docker-compose down

# Test (placeholder for future tests)
test:
	@echo "Running tests..."
	@echo "No tests implemented yet"

# Development helpers
dev-install:
	@echo "Installing development dependencies..."
	@pip install -r requirements.txt
	@pip install black flake8 mypy

format:
	@echo "Formatting code..."
	@black src/ main.py

lint:
	@echo "Linting code..."
	@flake8 src/ main.py

type-check:
	@echo "Type checking..."
	@mypy src/ main.py

# Full development setup
dev-setup: dev-install
	@echo "Development setup complete"
	@echo "Run 'make start' to start the bot"
