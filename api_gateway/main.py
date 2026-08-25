from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import httpx
import jwt
from datetime import datetime, timedelta
from typing import Optional

app = FastAPI(title="API Gateway")

# Secret key for JWT
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"

# Microservice URLs
USER_SERVICE_URL = "http://localhost:8001"
ORDER_SERVICE_URL = "http://localhost:8002"


class LoginRequest(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header format")


@app.get("/")
async def root():
    return {"message": "API Gateway is running", "services": {
        "user_service": USER_SERVICE_URL,
        "order_service": ORDER_SERVICE_URL
    }}


@app.post("/auth/login", response_model=Token)
async def login(request: LoginRequest):
    # Simple authentication (in production, verify against database)
    if request.username == "admin" and request.password == "password":
        access_token = create_access_token(
            data={"sub": request.username, "user_id": 1}
        )
        return {"access_token": access_token, "token_type": "bearer"}
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")


# Proxy requests to User Service
@app.api_route("/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_to_user_service(path: str, request: dict = None, token_data: dict = Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        try:
            url = f"{USER_SERVICE_URL}/users/{path}"
            headers = {"X-User-ID": str(token_data.get("user_id"))}
            
            if request:
                response = await client.post(url, json=request, headers=headers)
            else:
                response = await client.get(url, headers=headers)
            
            return JSONResponse(content=response.json(), status_code=response.status_code)
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"User service unavailable: {str(e)}")


@app.get("/users")
async def get_users(token_data: dict = Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        try:
            headers = {"X-User-ID": str(token_data.get("user_id"))}
            response = await client.get(f"{USER_SERVICE_URL}/users", headers=headers)
            return JSONResponse(content=response.json(), status_code=response.status_code)
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"User service unavailable: {str(e)}")


# Proxy requests to Order Service
@app.api_route("/orders/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_to_order_service(path: str, request: dict = None, token_data: dict = Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        try:
            url = f"{ORDER_SERVICE_URL}/orders/{path}"
            headers = {"X-User-ID": str(token_data.get("user_id"))}
            
            if request:
                response = await client.post(url, json=request, headers=headers)
            else:
                response = await client.get(url, headers=headers)
            
            return JSONResponse(content=response.json(), status_code=response.status_code)
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Order service unavailable: {str(e)}")


@app.get("/orders")
async def get_orders(token_data: dict = Depends(verify_token)):
    async with httpx.AsyncClient() as client:
        try:
            headers = {"X-User-ID": str(token_data.get("user_id"))}
            response = await client.get(f"{ORDER_SERVICE_URL}/orders", headers=headers)
            return JSONResponse(content=response.json(), status_code=response.status_code)
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Order service unavailable: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
