import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

# データベースURL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/tour_merch")

# SQLAlchemy設定
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# モデル定義
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    base_price = Column(Float, nullable=False)
    category = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    # リレーション
    variants = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    sku = Column(String(100), unique=True)
    attributes = Column(JSON)  # {"色": "黒", "サイズ": "M"}
    price = Column(Float)  # Noneの場合はbase_priceを使用
    image_url = Column(String(500))
    stock_quantity = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # リレーション
    product = relationship("Product", back_populates="variants")


class AttributeType(Base):
    __tablename__ = "attribute_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    is_predefined = Column(Boolean, default=False)
    values = Column(JSON)  # ["黒", "白", "グレー"]
    created_at = Column(DateTime, default=datetime.utcnow)


class ProductImage(Base):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    image_url = Column(String(500), nullable=False)
    image_type = Column(String(50))  # "main", "sub"
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # リレーション
    product = relationship("Product", back_populates="images")


class Proposal(Base):
    __tablename__ = "proposals"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    client_name = Column(String(255), nullable=False)
    items = Column(JSON)  # [{"product_name": "", "variant": "", "price": 0, "quantity": 1}]
    notes = Column(Text)
    pdf_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)


# データベース初期化
def init_db():
    """データベースとテーブルを作成し、初期データを投入"""
    Base.metadata.create_all(bind=engine)

    # 初期データ: 事前定義属性
    db = SessionLocal()
    try:
        # 既存の属性タイプをチェック
        existing = db.query(AttributeType).filter(AttributeType.is_predefined == True).count()

        if existing == 0:
            predefined_attrs = [
                AttributeType(
                    name="色",
                    is_predefined=True,
                    values=["黒", "白", "グレー", "ネイビー", "赤", "青", "緑", "黄色", "ピンク", "紫"]
                ),
                AttributeType(
                    name="サイズ",
                    is_predefined=True,
                    values=["XS", "S", "M", "L", "XL", "XXL", "XXXL", "フリー"]
                )
            ]
            db.add_all(predefined_attrs)
            db.commit()
            print("初期属性タイプを作成しました")
    except Exception as e:
        print(f"初期データ投入エラー: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("データベースを初期化しています...")
    init_db()
    print("完了しました！")
