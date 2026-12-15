import os

from sqlalchemy import create_engine, Column, Enum, Float, String
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///../backend/data.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class Asset(Base):
    __tablename__ = "assets"
    id = Column(String, primary_key=True)
    inventory_number = Column(String(50), unique=True)
    name = Column(String(200))
    description = Column(String(500), default="")
    category_id = Column(String)
    purchase_date = Column(String(10))
    purchase_cost = Column(Float)
    current_value = Column(Float, nullable=True)
    condition = Column(String(20))
    location = Column(String(200), default="")
    responsible_employee_id = Column(String, nullable=True)
    department_id = Column(String, nullable=True)
    status = Column(String(20))


class Employee(Base):
    __tablename__ = "employees"
    id = Column(String, primary_key=True)
    full_name = Column(String(150))
    position = Column(String(100))
    department_id = Column(String)
    phone = Column(String(30), default="")
    email = Column(String(100), default="")
    employment_status = Column(String(20), default="ACTIVE")


class Department(Base):
    __tablename__ = "departments"
    id = Column(String, primary_key=True)
    name = Column(String(100))
    description = Column(String(255), default="")
    head_employee_id = Column(String, nullable=True)


class Category(Base):
    __tablename__ = "categories"
    id = Column(String, primary_key=True)
    name = Column(String(100))
    description = Column(String(255), default="")
    depreciation_rate = Column(Float, nullable=True)


class AssetMovement(Base):
    __tablename__ = "asset_movements"
    id = Column(String, primary_key=True)
    asset_id = Column(String)
    from_location = Column(String(200))
    to_location = Column(String(200))
    from_department_id = Column(String, nullable=True)
    to_department_id = Column(String, nullable=True)
    responsible_employee_id = Column(String, nullable=True)
    movement_date = Column(String(10))
    reason = Column(String(500), default="")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
