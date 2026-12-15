import enum

from sqlalchemy import Column, Enum, Float, String

from ..database.session import Base


class AssetStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    IN_REPAIR = "IN_REPAIR"
    TRANSFERRED = "TRANSFERRED"
    WRITTEN_OFF = "WRITTEN_OFF"
    LOST = "LOST"


class AssetCondition(str, enum.Enum):
    NEW = "NEW"
    GOOD = "GOOD"
    SATISFACTORY = "SATISFACTORY"
    POOR = "POOR"
    BAD = "BAD"


class Asset(Base):
    __tablename__ = "assets"

    id = Column(String, primary_key=True, index=True)
    inventory_number = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(String(500), default="")
    category_id = Column(String, nullable=False, index=True)
    purchase_date = Column(String(10), nullable=False)
    purchase_cost = Column(Float, nullable=False)
    current_value = Column(Float, nullable=True)
    condition = Column(Enum(AssetCondition), default=AssetCondition.GOOD, nullable=False, index=True)
    location = Column(String(200), default="")
    responsible_employee_id = Column(String, nullable=True)
    department_id = Column(String, nullable=True, index=True)
    status = Column(Enum(AssetStatus), default=AssetStatus.ACTIVE, nullable=False, index=True)
