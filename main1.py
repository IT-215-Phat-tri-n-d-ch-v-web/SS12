from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductUpdate(BaseModel):
    name: str
    price: float

app = FastAPI()

# 5.1. Tạo hàm Dependency để quản lý Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 5.2. Sửa API cập nhật sản phẩm
@app.put("/products/{product_id}")
def update_product(
    product_id: int, 
    product_update: ProductUpdate, 
    db: Session = Depends(get_db) # Sử dụng Dependency Injection
):
    # Tìm sản phẩm trong database theo id
    product = db.query(ProductModel).filter(
        ProductModel.id == product_id
    ).first()

    # Xử lý nếu sản phẩm không tồn tại (trả về lỗi 404 Not Found)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Product not found"
        )

    # Cập nhật dữ liệu mới vào bản ghi cũ
    product.name = product_update.name
    product.price = product_update.price

    # Lưu thay đổi vào MySQL
    db.commit()
    
    # Lấy dữ liệu mới nhất từ database (đảm bảo object product được đồng bộ)
    db.refresh(product)

    return {
        "message": "Product updated successfully",
        "data": {
            "id": product.id,
            "name": product.name,
            "price": product.price
        }
    }