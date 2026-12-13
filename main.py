from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(
    title="Factory ERP API",
    description="Hệ thống API mã nguồn mở quản lý sản xuất và kho bãi cho nhà máy.",
    version="1.0.0"
)

# --- CƠ SỞ DỮ LIỆU GIẢ LẬP (MOCK DATABASE) ---
products_db = []
orders_db = []

# --- KHUÔN MẪU DỮ LIỆU (MODELS) ---
class Product(BaseModel):
    id: int
    name: str
    sku: str
    quantity_in_stock: int
    unit_price: float

class ProductionOrder(BaseModel):
    id: int
    product_id: int
    quantity_to_produce: int
    status: str = "PENDING" # PENDING, IN_PROGRESS, COMPLETED

# --- CÁC API ENDPOINTS ---

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Chào mừng bạn đến với Factory ERP API!"}

# 1. Quản lý Sản phẩm (Inventory)
@app.post("/products/", response_model=Product, tags=["Products"])
def create_product(product: Product):
    if any(p.id == product.id for p in products_db):
        raise HTTPException(status_code=400, detail="Mã ID sản phẩm đã tồn tại")
    products_db.append(product)
    return product

@app.get("/products/", response_model=List[Product], tags=["Products"])
def get_all_products():
    return products_db

# 2. Quản lý Lệnh sản xuất (Production Orders)
@app.post("/orders/", response_model=ProductionOrder, tags=["Orders"])
def create_order(order: ProductionOrder):
    product_exists = any(p.id == order.product_id for p in products_db)
    if not product_exists:
        raise HTTPException(status_code=404, detail="Không tìm thấy sản phẩm trong hệ thống")
    
    orders_db.append(order)
    return order

@app.get("/orders/", response_model=List[ProductionOrder], tags=["Orders"])
def get_all_orders():
    return orders_db

@app.put("/orders/{order_id}/status", tags=["Orders"])
def update_order_status(order_id: int, new_status: str):
    for order in orders_db:
        if order.id == order_id:
            order.status = new_status
            return {"message": f"Đã cập nhật lệnh {order_id} sang trạng thái {new_status}", "order": order}
    raise HTTPException(status_code=404, detail="Không tìm thấy lệnh sản xuất")
