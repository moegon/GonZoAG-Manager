#!/bin/bash

# Quick script to start Jaeger for local development

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_section() {
    echo -e "\n${BLUE}=== $1 ===${NC}\n"
}

print_section "Starting Jaeger"

# Check if Docker is running
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed or not in PATH"
    exit 1
fi

if ! docker info &> /dev/null; then
    print_error "Docker daemon is not running. Please start Docker Desktop."
    exit 1
fi

# Check if Jaeger container already exists
if docker ps -a --format '{{.Names}}' | grep -q '^jaeger$'; then
    print_status "Jaeger container exists"
    
    # Check if it's running
    if docker ps --format '{{.Names}}' | grep -q '^jaeger$'; then
        print_status "Jaeger is already running"
        print_status "UI: http://localhost:16686"
        print_status "OTLP: http://localhost:4317"
        exit 0
    else
        print_status "Starting existing Jaeger container..."
        docker start jaeger
        sleep 2
        print_status "✓ Jaeger started"
        print_status "UI: http://localhost:16686"
        print_status "OTLP: http://localhost:4317"
        exit 0
    fi
fi

# Create new Jaeger container
print_status "Creating new Jaeger container..."

docker run -d \
  --name jaeger \
  -e COLLECTOR_OTLP_ENABLED=true \
  -p 16686:16686 \
  -p 4317:4317 \
  -p 4318:4318 \
  jaegertracing/all-in-one:latest

if [ $? -eq 0 ]; then
    print_status "✓ Jaeger container created and started"
    print_status "UI: http://localhost:16686"
    print_status "OTLP: http://localhost:4317"
    print_status ""
    print_status "To stop Jaeger: docker stop jaeger"
    print_status "To remove Jaeger: docker rm -f jaeger"
else
    print_error "Failed to start Jaeger container"
    exit 1
fi

