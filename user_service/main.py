from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

app = FastAPI(title="User Service")

# In-memory database (replace with real database in production)
users_db = {
    1: {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User",
        "created_at": "2026-08-23T10:00:00"
    },
    2: {
        "id": 2,
        "username": "john_doe",
        "email": "john@example.com",
        "full_name": "John Doe",
        "created_at": "2026-08-23T11:00:00"
    }
}

user_counter = 3


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    full_name: str


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    created_at: str


@app.get("/")
async def root():
    return {"message": "User Service is running", "port": 8001}


@app.get("/users", response_model=List[UserResponse])
async def get_users(x_user_id: Optional[str] = Header(None)):
    return list(users_db.values())


@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, x_user_id: Optional[str] = Header(None)):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]


@app.post("/users", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate, x_user_id: Optional[str] = Header(None)):
    global user_counter
    
    # Check if username already exists
    for existing_user in users_db.values():
        if existing_user["username"] == user.username:
            raise HTTPException(status_code=400, detail="Username already exists")
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    new_user = {
        "id": user_counter,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "created_at": datetime.utcnow().isoformat()
    }
    
    users_db[user_counter] = new_user
    user_counter += 1
    
    return new_user


@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user: UserUpdate, x_user_id: Optional[str] = Header(None)):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    stored_user = users_db[user_id]
    
    if user.username is not None:
        # Check if new username already exists
        for uid, existing_user in users_db.items():
            if uid != user_id and existing_user["username"] == user.username:
                raise HTTPException(status_code=400, detail="Username already exists")
        stored_user["username"] = user.username
    
    if user.email is not None:
        # Check if new email already exists
        for uid, existing_user in users_db.items():
            if uid != user_id and existing_user["email"] == user.email:
                raise HTTPException(status_code=400, detail="Email already exists")
        stored_user["email"] = user.email
    
    if user.full_name is not None:
        stored_user["full_name"] = user.full_name
    
    users_db[user_id] = stored_user
    return stored_user


@app.delete("/users/{user_id}")
async def delete_user(user_id: int, x_user_id: Optional[str] = Header(None)):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    del users_db[user_id]
    return {"message": "User deleted successfully"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "user_service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
