from pydantic import BaseModel
from typing import Optional, Literal


class DoctorCreate(BaseModel):
    name: str
    email: str
    password: str


class PatientCreate(BaseModel):
    name: str
    mobile: str
    password: str
    age: Optional[int] = None
    gender: Optional[str] = None


class LoginRequest(BaseModel):
    role: Literal["doctor", "patient"]
    password: str
    email: Optional[str] = None
    mobile: Optional[str] = None
