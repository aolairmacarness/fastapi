from pydantic import BaseModel
from typing import Literal


class UserLoginDto(BaseModel):
    username:str
    password: str


class UserRegisterDto(BaseModel):
    name:str
    username: str
    password: str

class UserResponse(BaseModel):
    id:int
    name:str
    username: str
    role: Literal["user", "admin"] = "user"
    is_active: bool
