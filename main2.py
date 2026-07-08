from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/shop_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

class CustomerModel(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    address = Column(String(255), nullable=False)

class CustomerUpdate(BaseModel):
    full_name: str
    phone: str
    address: str

app = FastAPI()

# 5.1. Tạo hàm Dependency để quản lý Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# 5.2. Sửa API cập nhật khách hàng
@app.put("/customers/{customer_id}")
def update_customer(
    customer_id: int, 
    customer_update: CustomerUpdate, 
    db: Session = Depends(get_db)  # Nhận db thông qua Dependency Injection
):
    # Tìm khách hàng trong database theo id
    customer = db.query(CustomerModel).filter(
        CustomerModel.id == customer_id
    ).first()

    # Nếu không tìm thấy khách hàng, trả về lỗi lỗi 404 Not Found theo chuẩn HTTP
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Customer not found"
        )

    # Cập nhật dữ liệu mới vào bản ghi cũ
    customer.full_name = customer_update.full_name
    customer.phone = customer_update.phone
    customer.address = customer_update.address

    # Gọi db.commit() để lưu thay đổi thực sự vào MySQL
    db.commit()

    # Gọi db.refresh(customer) để đồng bộ và lấy dữ liệu mới nhất từ database
    db.refresh(customer)

    # Trả về thông tin khách hàng sau khi cập nhật thành công
    return {
        "message": "Customer updated successfully",
        "data": {
            "id": customer.id,
            "full_name": customer.full_name,
            "phone": customer.phone,
            "address": customer.address
        }
    }