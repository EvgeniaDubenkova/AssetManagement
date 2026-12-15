from sqlalchemy import Column, Float, String

from ..database.session import Base


class Disposal(Base):
    __tablename__ = "disposals"

    id = Column(String, primary_key=True, index=True)
    asset_id = Column(String, nullable=False)
    disposal_date = Column(String(10), nullable=False)
    reason = Column(String(500), nullable=False)
    responsible_employee_id = Column(String, nullable=True)
    asset_value_at_disposal = Column(Float, nullable=True)
    notes = Column(String(500), default="")
