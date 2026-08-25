from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

app = FastAPI(title="Order Service")


class OrderStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# In-memory database (replace with real database in production)
orders_db = {
    1: {
        "id": 1,
        "user_id": 1,
        "product_name": "Laptop",
        "quantity": 1,
        "price": 999.99,
        "status": "delivered",
        "created_at": "2026-08-20T10:00:00"
    },
    2: {
        "id": 2,
        "user_id": 2,
        "product_name": "Mouse",
        "quantity": 2,
        "price": 29.99,
        "status": "pending",
        "created_at": "2026-08-23T09:00:00"
    }
}

order_counter = 3


class OrderCreate(BaseModel):
    product_name: str
    quantity: int
    price: float


class OrderUpdate(BaseModel):
    product_name: Optional[str] = None
    quantity: Optional[int] = None
    price: Optional[float] = None
    status: Optional[OrderStatus] = None


class OrderResponse(BaseModel):
    id: int
    user_id: int
    product_name: str
    quantity: int
    price: float
    status: str
    created_at: str


@app.get("/")
async def root():
    return {"message": "Order Service is running", "port": 8002}


@app.get("/orders", response_model=List[OrderResponse])
async def get_orders(x_user_id: Optional[str] = Header(None)):
    # If user_id is provided, filter orders by user
    if x_user_id:
        user_id = int(x_user_id)
        user_orders = [order for order in orders_db.values() if order["user_id"] == user_id]
        return user_orders
    return list(orders_db.values())


@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, x_user_id: Optional[str] = Header(None)):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_db[order_id]
    
    # Optional: Check if user owns the order
    if x_user_id and order["user_id"] != int(x_user_id):
        raise HTTPException(status_code=403, detail="Not authorized to access this order")
    
    return order


@app.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate, x_user_id: Optional[str] = Header(None)):
    global order_counter
    
    if not x_user_id:
        raise HTTPException(status_code=400, detail="User ID required")
    
    if order.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")
    
    if order.price <= 0:
        raise HTTPException(status_code=400, detail="Price must be greater than 0")
    
    new_order = {
        "id": order_counter,
        "user_id": int(x_user_id),
        "product_name": order.product_name,
        "quantity": order.quantity,
        "price": order.price,
        "status": OrderStatus.PENDING.value,
        "created_at": datetime.utcnow().isoformat()
    }
    
    orders_db[order_counter] = new_order
    order_counter += 1
    
    return new_order


@app.put("/orders/{order_id}", response_model=OrderResponse)
async def update_order(order_id: int, order: OrderUpdate, x_user_id: Optional[str] = Header(None)):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    stored_order = orders_db[order_id]
    
    # Optional: Check if user owns the order
    if x_user_id and stored_order["user_id"] != int(x_user_id):
        raise HTTPException(status_code=403, detail="Not authorized to update this order")
    
    if order.product_name is not None:
        stored_order["product_name"] = order.product_name
    
    if order.quantity is not None:
        if order.quantity <= 0:
            raise HTTPException(status_code=400, detail="Quantity must be greater than 0")
        stored_order["quantity"] = order.quantity
    
    if order.price is not None:
        if order.price <= 0:
            raise HTTPException(status_code=400, detail="Price must be greater than 0")
        stored_order["price"] = order.price
    
    if order.status is not None:
        stored_order["status"] = order.status.value
    
    orders_db[order_id] = stored_order
    return stored_order


@app.delete("/orders/{order_id}")
async def delete_order(order_id: int, x_user_id: Optional[str] = Header(None)):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    stored_order = orders_db[order_id]
    
    # Optional: Check if user owns the order
    if x_user_id and stored_order["user_id"] != int(x_user_id):
        raise HTTPException(status_code=403, detail="Not authorized to delete this order")
    
    del orders_db[order_id]
    return {"message": "Order deleted successfully"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "order_service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
