from pydantic import BaseModel, Field
from datetime import datetime

class CreateProductDTO(BaseModel):
    title: str 
    description : str = ""
    price : int = Field(..., gt=0)
    stock : int = 0
    is_active : bool = True


class ProductResponseDTO(BaseModel):
    title: str 
    description : str = ""
    price : int = Field(..., gt=0)
    stock : int = 0
    id : int
    is_active : bool = True
    createdAt:datetime

class UpdateProductDTO(BaseModel):
    id : int
    title: str | None = None
    description : str | None = None
    price : int | None = None
    stock : int | None = None
    is_active : bool | None = None





    