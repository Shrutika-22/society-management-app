from pydantic import BaseModel

class UserCreate(BaseModel):
    full_name:str
    email:str
    mobile:str
    password:str
    role:str

class UserLogin(BaseModel):
    email:str
    password:str
