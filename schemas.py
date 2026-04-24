from pydantic import BaseModel, EmailStr
from datetime import datetime, date
from typing import Optional

class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    face_image_path: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class AttendanceRecordBase(BaseModel):
    status: str = "present"
    notes: Optional[str] = None

class AttendanceRecordCreate(AttendanceRecordBase):
    user_id: int

class AttendanceResponse(BaseModel):
    id: int
    user_id: int
    date: date
    check_in: datetime
    check_out: Optional[datetime] = None
    status: str
    notes: Optional[str] = None
    created_at: datetime
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    username: Optional[str] = None
