#!/bin/bash
# Quick start script for development environment

set -e

echo "Code Evaluation Platform - Quick Start"
echo "========================================"
echo ""

# Check prerequisites
echo "Checking prerequisites..."
command -v docker &> /dev/null || { echo "Docker is required but not installed."; exit 1; }
command -v docker-compose &> /dev/null || { echo "Docker Compose is required but not installed."; exit 1; }

# Setup environment file
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
else
    echo "✓ .env file already exists"
fi

# Build Docker images
echo ""
echo "Building Docker images..."
docker-compose build
echo "✓ Docker images built"

# Start services
echo ""
echo "Starting services..."
docker-compose up -d
echo "✓ Services started"

# Wait for database to be ready
echo ""
echo "Waiting for database to be ready..."
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U user > /dev/null 2>&1; then
        echo "✓ Database is ready"
        break
    fi
    echo "  Waiting... ($i/30)"
    sleep 1
    if [ $i -eq 30 ]; then
        echo "✗ Database failed to start"
        exit 1
    fi
done

# Initialize database
echo ""
echo "Initializing database..."
docker-compose exec -T api python -c "from core.db import engine, Base; Base.metadata.create_all(bind=engine)"
echo "✓ Database initialized"

# Show status
echo ""
echo "Services Status:"
docker-compose ps

echo ""
echo "========================================"
echo "✓ Development environment ready!"
echo ""
echo "API: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Redis: localhost:6379"
echo "PostgreSQL: localhost:5432"
echo "MinIO (S3): http://localhost:9000"
echo ""
echo "Next steps:"
echo "1. View logs: docker-compose logs -f api"
echo "2. Test API: curl http://localhost:8000/health"
echo "3. Create user: see README.md for curl examples"
echo ""
echo "To stop: docker-compose down"
echo "========================================"
