from sqlalchemy import Column, String

from ..database.session import Base


class Department(Base):
    __tablename__ = "departments"

    id = Column(String, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), default="")
    head_employee_id = Column(String, nullable=True)
