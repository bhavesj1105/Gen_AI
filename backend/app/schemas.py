# Pydantic schemas for request/response validation
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ApplicationBase(BaseModel):
    visa_type: str


class ApplicationCreate(ApplicationBase):
    pass


class Application(ApplicationBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    document_type: str


class Document(DocumentBase):
    id: int
    application_id: int
    file_path: str
    verified: bool
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
