from sqlalchemy import Column, String

from ..database.session import Base


class AssetMovement(Base):
    __tablename__ = "asset_movements"

    id = Column(String, primary_key=True, index=True)
    asset_id = Column(String, nullable=False)
    from_location = Column(String(200), nullable=False)
    to_location = Column(String(200), nullable=False)
    from_department_id = Column(String, nullable=True)
    to_department_id = Column(String, nullable=True)
    responsible_employee_id = Column(String, nullable=True)
    movement_date = Column(String(10), nullable=False)
    reason = Column(String(500), default="")
