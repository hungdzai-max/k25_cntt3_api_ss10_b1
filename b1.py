from fastapi import FastAPI, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

app = FastAPI()

#  LỖI REST CODE: Thiếu cấu hình status_code=status.HTTP_201_CREATED.
# Hệ thống mặc định trả về 200 OK, sai quy tắc nghiệp vụ khi tạo mới dữ liệu.
@app.post("/products") 
def create_product(product: ProductCreate):
    
    #  LỖI 2: KHÔNG GIẢI PHÓNG / ĐÓNG SESSION
    # Khởi tạo `db` tại đây nhưng không có cơ chế đóng kết nối ở cuối hàm (thiếu db.close() hoặc yield).
    # HẬU QUẢ: Khi client gửi request liên tục, các kết nối cũ bị treo, làm cạn kiệt Connection Pool và gây sập Database.
    db = SessionLocal() 
    
    new_product = ProductModel(
        sku=product.sku,
        name=product.name,
        price=product.price
    )
    
    db.add(new_product) # Chỉ mới đưa đối tượng vào trạng thái chờ (Pending) trong bộ nhớ RAM của Python.

    #  LỖI 1: THIẾU LỆNH XÁC THỰC LƯU DỮ LIỆU (db.commit())
    # Không gọi lệnh commit để xác nhận transaction với MySQL Server.
    # HẬU QUẢ: Khi hàm kết thúc, kết nối bị đứt, MySQL tự động Rollback ngầm. Dữ liệu biến mất hoàn toàn, bảng trống rỗng.

    return {
        "message": "Product prepared successfully",
        "data": {"sku": product.sku, "name": product.name}
    }
