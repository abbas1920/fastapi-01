# FastAPI Microservices Project

A simple microservices architecture built with FastAPI featuring an API Gateway with authentication and two backend services (User and Order management).

## Project Structure

```
fastapi-01/
├── api_gateway/
│   └── main.py           # API Gateway with JWT authentication
├── user_service/
│   └── main.py           # User management service
├── order_service/
│   └── main.py           # Order management service
├── requirements.txt      # Python dependencies
├── start_services.sh     # Startup script for Linux/Mac
├── start_services.bat    # Startup script for Windows
└── README.md
```

## Services

### 1. API Gateway (Port 8000)
- Handles authentication using JWT tokens
- Routes requests to User and Order services
- Provides centralized access control

### 2. User Service (Port 8001)
- Manages user data (CRUD operations)
- Stores user information

### 3. Order Service (Port 8002)
- Manages orders (CRUD operations)
- Links orders to users
- Tracks order status

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Create a virtual environment (recommended):
```bash
python -m venv venv
```

2. Activate the virtual environment:

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Services

### Option 1: Using the startup script (Recommended)

**Linux/Mac:**
```bash
./start_services.sh
```

**Windows:**
```bash
start_services.bat
```

### Option 2: Manual startup

Open three separate terminal windows and run:

**Terminal 1 - User Service:**
```bash
cd user_service
python main.py
```

**Terminal 2 - Order Service:**
```bash
cd order_service
python main.py
```

**Terminal 3 - API Gateway:**
```bash
cd api_gateway
python main.py
```

## API Documentation

Once the services are running, you can access the interactive API documentation:

- API Gateway: http://localhost:8000/docs
- User Service: http://localhost:8001/docs
- Order Service: http://localhost:8002/docs

## Usage Examples

### 1. Get Authentication Token

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password"}'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### 2. Get All Users (Authenticated)

```bash
curl -X GET "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 3. Create a New User

```bash
curl -X POST "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "jane_smith",
    "email": "jane@example.com",
    "full_name": "Jane Smith"
  }'
```

### 4. Get All Orders

```bash
curl -X GET "http://localhost:8000/orders" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 5. Create a New Order

```bash
curl -X POST "http://localhost:8000/orders" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Keyboard",
    "quantity": 1,
    "price": 79.99
  }'
```

### 6. Update Order Status

```bash
curl -X PUT "http://localhost:8000/orders/1" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "shipped"
  }'
```

## Default Credentials

- Username: `admin`
- Password: `password`

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│   API Gateway (8000)    │
│   - Authentication      │
│   - Request Routing     │
└────────┬────────────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌─────────┐
│  User   │ │  Order  │
│ Service │ │ Service │
│ (8001)  │ │ (8002)  │
└─────────┘ └─────────┘
```

## Features

- **JWT Authentication**: Secure token-based authentication
- **Service Independence**: Each service runs independently
- **API Gateway Pattern**: Centralized entry point for all client requests
- **RESTful APIs**: Standard HTTP methods for CRUD operations
- **Interactive Documentation**: Swagger UI for easy API testing
- **In-Memory Storage**: Simple data storage (can be replaced with databases)

## Development Notes

- All services use in-memory storage (dictionaries) for simplicity
- In production, replace with proper databases (PostgreSQL, MongoDB, etc.)
- Update the SECRET_KEY in the API Gateway for production use
- Add proper error handling and logging
- Implement rate limiting and request validation
- Add CORS middleware if needed for frontend integration

## Stopping the Services

If using the startup script, press `Ctrl+C` to stop all services.

If running manually, press `Ctrl+C` in each terminal window.

## Next Steps

- Add database integration (SQLAlchemy + PostgreSQL)
- Implement user registration endpoint
- Add password hashing (bcrypt)
- Implement refresh tokens
- Add API rate limiting
- Implement service discovery
- Add logging and monitoring
- Create unit and integration tests
- Add Docker support (if needed later)
