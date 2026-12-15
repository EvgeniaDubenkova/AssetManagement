from sqlalchemy import Column, Float, String

from ..database.session import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), default="")
    depreciation_rate = Column(Float, default=10.0, nullable=False)
