#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Starting FastAPI Microservices...${NC}"
echo ""

# Start User Service
echo -e "${GREEN}Starting User Service on port 8001...${NC}"
cd user_service
python3 main.py &
USER_PID=$!
cd ..

# Wait a moment before starting next service
sleep 2

# Start Order Service
echo -e "${GREEN}Starting Order Service on port 8002...${NC}"
cd order_service
python3 main.py &
ORDER_PID=$!
cd ..

# Wait a moment before starting next service
sleep 2

# Start API Gateway
echo -e "${GREEN}Starting API Gateway on port 8000...${NC}"
cd api_gateway
python3 main.py &
GATEWAY_PID=$!
cd ..

echo ""
echo -e "${BLUE}All services started!${NC}"
echo ""
echo "Service URLs:"
echo "  - API Gateway:    http://localhost:8000"
echo "  - User Service:   http://localhost:8001"
echo "  - Order Service:  http://localhost:8002"
echo ""
echo "API Documentation:"
echo "  - API Gateway:    http://localhost:8000/docs"
echo "  - User Service:   http://localhost:8001/docs"
echo "  - Order Service:  http://localhost:8002/docs"
echo ""
echo "Press Ctrl+C to stop all services..."

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${BLUE}Stopping all services...${NC}"
    kill $USER_PID $ORDER_PID $GATEWAY_PID 2>/dev/null
    echo -e "${GREEN}All services stopped.${NC}"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait indefinitely
wait
