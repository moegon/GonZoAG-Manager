#!/bin/bash

# Verification script to check if all services are properly set up

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_section() {
    echo -e "\n${BLUE}=== $1 ===${NC}"
}

# Check prerequisites
print_section "Checking Prerequisites"

if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    print_status "Python: $PYTHON_VERSION"
else
    print_error "Python 3 is not installed"
    exit 1
fi

if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    print_status "Node.js: $NODE_VERSION"
else
    print_error "Node.js is not installed"
    exit 1
fi

if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    print_status "npm: $NPM_VERSION"
else
    print_error "npm is not installed"
    exit 1
fi

# Check project structure
print_section "Checking Project Structure"

for dir in backend dashboard-api admin-ui frontend; do
    if [ -d "$dir" ]; then
        print_status "Directory exists: $dir"
    else
        print_error "Missing directory: $dir"
        exit 1
    fi
done

# Check backend
print_section "Checking Backend"

cd backend
if [ -f "requirements.txt" ]; then
    print_status "requirements.txt exists"
else
    print_warning "requirements.txt missing (will be created on launch)"
fi

if [ -f "main.py" ]; then
    print_status "main.py exists"
else
    print_error "main.py missing"
    exit 1
fi

if [ -f "models.py" ]; then
    print_status "models.py exists"
else
    print_error "models.py missing"
    exit 1
fi

if [ -d "routers" ]; then
    print_status "routers directory exists"
else
    print_error "routers directory missing"
    exit 1
fi

# Check if venv exists
if [ -d "venv" ]; then
    print_status "Virtual environment exists"
    source venv/bin/activate
    if python3 -c "import fastapi" 2>/dev/null; then
        print_status "FastAPI is installed"
    else
        print_warning "FastAPI not installed (will install on launch)"
    fi
    deactivate
else
    print_warning "Virtual environment not found (will be created on launch)"
fi

cd ..

# Check dashboard-api
print_section "Checking Dashboard API"

cd dashboard-api
if [ -f "requirements.txt" ]; then
    print_status "requirements.txt exists"
else
    print_warning "requirements.txt missing (will be created on launch)"
fi

if [ -f "main.py" ]; then
    print_status "main.py exists"
else
    print_error "main.py missing"
    exit 1
fi

if [ -d "clients" ]; then
    print_status "clients directory exists"
else
    print_error "clients directory missing"
    exit 1
fi

cd ..

# Check admin-ui
print_section "Checking Admin UI"

cd admin-ui
if [ -f "package.json" ]; then
    print_status "package.json exists"
else
    print_error "package.json missing"
    exit 1
fi

if [ -d "src" ]; then
    print_status "src directory exists"
else
    print_error "src directory missing"
    exit 1
fi

if [ -d "node_modules" ]; then
    print_status "node_modules exists (dependencies installed)"
else
    print_warning "node_modules not found (will install on launch)"
fi

cd ..

# Check frontend
print_section "Checking Frontend"

cd frontend
if [ -f "package.json" ]; then
    print_status "package.json exists"
else
    print_error "package.json missing"
    exit 1
fi

if [ -d "src" ]; then
    print_status "src directory exists"
else
    print_error "src directory missing"
    exit 1
fi

if [ -d "node_modules" ]; then
    print_status "node_modules exists (dependencies installed)"
else
    print_warning "node_modules not found (will install on launch)"
fi

cd ..

# Check scripts
print_section "Checking Scripts"

if [ -f "launch.sh" ]; then
    if [ -x "launch.sh" ]; then
        print_status "launch.sh exists and is executable"
    else
        print_warning "launch.sh exists but not executable (fixing...)"
        chmod +x launch.sh
        print_status "launch.sh is now executable"
    fi
else
    print_error "launch.sh missing"
    exit 1
fi

if [ -f "test_sync.py" ]; then
    if [ -x "test_sync.py" ]; then
        print_status "test_sync.py exists and is executable"
    else
        print_warning "test_sync.py exists but not executable (fixing...)"
        chmod +x test_sync.py
        print_status "test_sync.py is now executable"
    fi
    
    # Check if requests is installed
    if python3 -c "import requests" 2>/dev/null; then
        print_status "requests library is installed"
    else
        print_warning "requests library not installed (will need: pip install requests)"
    fi
else
    print_error "test_sync.py missing"
    exit 1
fi

# Check ports
print_section "Checking Ports"

check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
        print_warning "Port $1 is in use"
        return 1
    else
        print_status "Port $1 is available"
        return 0
    fi
}

PORTS_AVAILABLE=true
check_port 8000 || PORTS_AVAILABLE=false
check_port 9000 || PORTS_AVAILABLE=false
check_port 5173 || PORTS_AVAILABLE=false
check_port 5174 || PORTS_AVAILABLE=false

if [ "$PORTS_AVAILABLE" = false ]; then
    print_warning "Some ports are in use. Launch script will attempt to free them."
fi

# Summary
print_section "Verification Complete"

echo ""
print_status "All checks passed! You're ready to launch services."
echo ""
print_status "To start all services, run:"
echo "  ./launch.sh"
echo ""
print_status "To test sync functionality, run (after starting services):"
echo "  python test_sync.py --list"
echo "  python test_sync.py --search 'query'"
echo "  python test_sync.py <model_id>"
echo ""

