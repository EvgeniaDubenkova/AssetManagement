from pydantic import BaseModel


class CategoryCreate(BaseModel):
    name: str
    description: str = ""
    depreciation_rate: float = 10.0


class CategoryResponse(BaseModel):
    id: str
    name: str
    description: str
    depreciation_rate: float

    class Config:
        from_attributes = True
