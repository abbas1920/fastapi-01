@echo off
echo Starting FastAPI Microservices...
echo.

echo Starting User Service on port 8001...
start "User Service" cmd /k "cd user_service && python main.py"

timeout /t 2 /nobreak >nul

echo Starting Order Service on port 8002...
start "Order Service" cmd /k "cd order_service && python main.py"

timeout /t 2 /nobreak >nul

echo Starting API Gateway on port 8000...
start "API Gateway" cmd /k "cd api_gateway && python main.py"

echo.
echo All services started!
echo.
echo Service URLs:
echo   - API Gateway:    http://localhost:8000
echo   - User Service:   http://localhost:8001
echo   - Order Service:  http://localhost:8002
echo.
echo API Documentation:
echo   - API Gateway:    http://localhost:8000/docs
echo   - User Service:   http://localhost:8001/docs
echo   - Order Service:  http://localhost:8002/docs
echo.
echo Close the command windows to stop the services.
pause
