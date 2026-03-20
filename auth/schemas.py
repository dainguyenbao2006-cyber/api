from pydantic import BaseModel , EmailStr

#schemas for user creation
class UserCreate(BaseModel):
    username: str
    password: str
    email: EmailStr
    role : str

#schemas for user login
class UserLogin(BaseModel):
    username: str
    password: str
