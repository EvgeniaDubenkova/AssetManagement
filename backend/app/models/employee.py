from sqlalchemy import Column, String

from ..database.session import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(String, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    position = Column(String(100), nullable=False)
    department_id = Column(String, nullable=False)
    phone = Column(String(30), default="")
    email = Column(String(100), default="")
    employment_status = Column(String(20), default="ACTIVE")
