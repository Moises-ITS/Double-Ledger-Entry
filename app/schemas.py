#How data enters and leaves API
#Pydantic schemas allow user to control which fields clients receive(different from models)
from datetime import datetime
from pydantic import BaseModel, PositiveInt, SecretStr, EmailStr, Field, ConfigDict

class UserBase(BaseModel):
    name: str
    username: str = Field(max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(max_length=50)

class UserRead(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
#---------------------------------------------
class PostBase(BaseModel):
    title: str
    description: str
    likes: int

class PostRead(PostBase):
    id: int
    created_at: datetime

#-------------------------------------------------

class CommentBase(BaseModel):
    text: str
    likes: int

class CommentRead(CommentBase):
    id: int
    created_at: datetime