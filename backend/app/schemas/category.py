from pydantic import BaseModel, Field


class CategoryIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class CategoryOut(BaseModel):
    id: int
    name: str
    is_active: bool
    products_count: int